import ReactMarkdown from 'react-markdown'
import SafetyAlerts from './SafetyAlerts'

const Panel = ({ title, children }) => (
  <details className="bg-white border rounded p-3">
    <summary className="cursor-pointer font-medium text-sm">{title}</summary>
    <div className="mt-2 text-sm space-y-1">{children}</div>
  </details>
)
const List = ({ items }) => (items?.length ? <ul className="list-disc ml-5">{items.map((x, i) => <li key={i}>{typeof x === 'string' ? x : JSON.stringify(x)}</li>)}</ul> : null)

export default function ResponseDisplay({ result }) {
  if (!result) return null
  const { lab_analysis: lab, radiology_analysis: rad, allergy_analysis: al } = result
  const pct = Math.round((result.overall_confidence ?? 0) * 100)
  return (
    <div className="space-y-3">
      {result.requires_human_review && (
        <div className="bg-amber-100 border border-amber-400 text-amber-900 rounded p-3 text-sm font-medium">
          ⚠ Requires clinical review — verify with a qualified clinician before acting on this response.
        </div>
      )}
      <SafetyAlerts alerts={result.safety_alerts} />
      <div className="bg-white border rounded p-4 prose prose-sm max-w-none [&_ul]:list-disc [&_ul]:ml-5 [&_ol]:list-decimal [&_ol]:ml-5 [&_h1]:font-bold [&_h2]:font-bold [&_h3]:font-semibold">
        <ReactMarkdown>{result.response}</ReactMarkdown>
      </div>
      <div className="text-xs text-slate-500 flex gap-4 flex-wrap">
        <span>Type: {result.query_type}</span>
        <span>Confidence: {pct}%</span>
        {result.trace_id && <span>Trace: {result.trace_id}</span>}
      </div>
      {lab && <Panel title="Lab analysis"><p>{lab.summary}</p><p>{lab.clinical_significance}</p><List items={lab.abnormal_values} /><List items={lab.recommendations} /></Panel>}
      {rad && <Panel title="Radiology analysis"><p><b>Findings:</b> {rad.findings}</p><p><b>Impression:</b> {rad.impression}</p><List items={rad.differential_diagnoses} /><List items={rad.follow_up_recommendations} /></Panel>}
      {al && <Panel title="Allergy analysis"><pre className="whitespace-pre-wrap text-xs">{JSON.stringify(al, null, 2)}</pre></Panel>}
      {result.extracted_entities?.length > 0 && (
        <Panel title="Extracted entities">
          <div className="flex flex-wrap gap-1">{result.extracted_entities.map((e, i) => <span key={i} className="bg-slate-100 rounded px-2 py-0.5 text-xs">{e.text} · {e.entity_type}</span>)}</div>
        </Panel>
      )}
      {result.sources_used?.length > 0 && <Panel title="Sources"><List items={result.sources_used} /></Panel>}
    </div>
  )
}
