# ClinicalIQ telemetry

Implements `langgraph_agent_performance_spec.md` (schema version `1.0`). Code: `backend/app/observability/telemetry.py`.

## How it works
Each execution of the LangGraph pipeline writes one JSON line per event to stdout (logger `clinicaliq.telemetry`).
On Lambda, stdout goes to CloudWatch Logs unchanged, so JSON metric filters and Logs Insights work directly.
Writing telemetry never raises: a failure inside the emitter is swallowed and cannot break a request.
Set `TELEMETRY_ENABLED=false` to turn it off. Langfuse stays as the trace viewer; this is the structured, queryable layer.

## Event types
| Event | When | Notable fields |
|---|---|---|
| `execution.started` | pipeline begins | `task_id`, `thread_id`, `execution_id`, `trace_id` |
| `execution.completed` / `.failed` / `.cancelled` | exactly one per execution | `status`, `failure_category`, `error`, `duration_ms`, `active_duration_ms`, `input_tokens`, `output_tokens`, `estimated_cost_usd`, `price_table_version`, `model_calls`, `model_call_retries`, `usage_unknown_calls`, `unpriced_calls`, `tool_calls`, `node_attempts`, `node_retries`, `degraded`, `degraded_components` |
| `node.attempt.started` / `.completed` / `.failed` | each graph node attempt | `node_name`, `node_attempt_id`, `duration_ms`, `error_type` |
| `routing.selected` | after the router node | `routing_decision` |
| `model_call.completed` / `.failed` | each LLM invocation | `purpose`, `model`, `attempt`, `duration_ms`, `usage_known`, token counts, `estimated_cost_usd`, `price_known` |
| `tool_call.completed` / `.failed` | each ChromaDB search | `tool_name`, `duration_ms`, `attributes` (e.g. `category`, `result_count`) |
| `budget.exceeded` | request or daily limit hit | `budget_scope` (`request` or `day`), `spent_usd`, `limit_usd` |

Every event carries `schema_version`, `event_id`, `event_type`, `timestamp` (UTC ISO-8601), `environment`, `agent_name`, `graph_version`.
`execution.*` `status` values: `success`, `failed`, `timeout`, `budget_exceeded`, `cancelled`. A cancellation is never counted as a failure.

## Semantics worth knowing
- **Cost is an estimate.** It comes from the versioned table `PRICE_PER_1K` (`PRICE_TABLE_VERSION`), not from billing. Bump the version whenever a price changes.
- **Unknown is not zero.** If a provider returns no token usage, the call is counted in `usage_unknown_calls` and excluded from token/cost totals. A model missing from the price table is counted in `unpriced_calls` and costed with a conservative fallback.
- **Degraded runs.** If NER, an agent, or response formatting fails and the pipeline falls back, the execution still completes but has `degraded=true` and `degraded_components` set. Alert on this: it is a quality problem that a success-rate metric hides.
- **`active_duration_ms`** equals `duration_ms` today. It will differ only once human-in-the-loop interrupts exist.
- **Parallel agents** share one execution context, so their model/tool counts and costs are summed without double counting.

## Budgets
| Setting | Default | Behaviour |
|---|---|---|
| `MAX_COST_PER_REQUEST_USD` | 0.10 | exceeded -> `budget_exceeded`, API returns HTTP 429 |
| `MAX_COST_PER_DAY_USD` | 5.0 | same; counter is **in-process** |
| `EXECUTION_TIMEOUT_SECONDS` | 60 | exceeded -> `timeout`, API returns HTTP 504 |

**Daily budget limitation:** the counter lives in memory per process. On Lambda every container has its own counter and resets on a cold start,
so the daily cap is a rough guard, not a hard limit. For a hard limit, keep the running total in DynamoDB or similar. Until then use the CloudWatch cost alarm below as the real backstop.

## CloudWatch setup
Create these as **metric filters** on the Lambda log group (filter pattern -> metric). All JSON patterns; the log lines are one JSON object each.

| Metric | Filter pattern | Value | Statistic |
|---|---|---|---|
| `ExecutionsCompleted` | `{ $.event_type = "execution.completed" }` | 1 | Sum |
| `ExecutionsFailed` | `{ $.event_type = "execution.failed" }` | 1 | Sum |
| `ExecutionsTimedOut` | `{ $.event_type = "execution.failed" && $.status = "timeout" }` | 1 | Sum |
| `BudgetExceeded` | `{ $.event_type = "budget.exceeded" }` | 1 | Sum |
| `ExecutionsDegraded` | `{ $.event_type = "execution.completed" && $.degraded IS TRUE }` | 1 | Sum |
| `ExecutionLatencyMs` | `{ $.event_type = "execution.completed" }` | `$.active_duration_ms` | p50 / p95 |
| `ExecutionCostUsd` | `{ $.event_type = "execution.completed" || $.event_type = "execution.failed" }` | `$.estimated_cost_usd` | Sum |
| `UsageUnknown` | `{ $.event_type = "execution.completed" && $.usage_unknown_calls > 0 }` | 1 | Sum |
| `ModelCallLatencyMs` | `{ $.event_type = "model_call.completed" }` | `$.duration_ms` | p95 |
| `ToolCallFailures` | `{ $.event_type = "tool_call.failed" }` | 1 | Sum |

Do not use `trace_id`, `task_id`, `thread_id` or `execution_id` as metric dimensions (unbounded cardinality). Keep those in the logs and search them with Logs Insights.

### Dashboard (one page)
1. Success rate: `ExecutionsCompleted / (ExecutionsCompleted + ExecutionsFailed)` (metric math), plus failed/timeout/budget counts.
2. Latency: `ExecutionLatencyMs` p50 and p95.
3. Spend: `ExecutionCostUsd` Sum per hour and per day.
4. Quality signals: `ExecutionsDegraded`, `ToolCallFailures`, `UsageUnknown`.

### Alarms
| Alarm | Condition | Why |
|---|---|---|
| Failure rate | failed / (failed + completed) > 5% for 2 of 3 periods of 5 min | agent broken |
| p95 latency | `ExecutionLatencyMs` p95 > 30000 for 3 periods | slow responses. **Initial guess; tune after a week of real data** |
| Daily spend | `ExecutionCostUsd` Sum over 24 h > $4 | real budget backstop (see limitation above) |
| Budget hits | `BudgetExceeded` >= 1 in 5 min | runaway or abuse |
| Degraded | `ExecutionsDegraded` > 10% of completions | silent quality loss |
| Unknown usage | `UsageUnknown` >= 1 | cost numbers are understated |

Thresholds above are starting points, not measured values.

### Useful Logs Insights queries
```
# slowest executions
fields @timestamp, trace_id, active_duration_ms, estimated_cost_usd, status
| filter event_type like /execution\./ | sort active_duration_ms desc | limit 20

# everything for one request
fields @timestamp, event_type, node_name, tool_name, status, duration_ms
| filter trace_id = "<trace-id>" | sort @timestamp asc

# which agents/tools fail
stats count(*) by event_type, tool_name, error_type
| filter event_type in ["tool_call.failed","model_call.failed","node.attempt.failed"]
```

## Not implemented (yet)
- Human-wait vs active time split, interrupt/resume events, and `loop_flag` (repeated non-progressing actions): no HITL interrupts exist.
- Semantic quality scoring in production (groundedness, tool-argument correctness): offline only, via `backend/evals`.
- Durable daily budget across Lambda containers.
