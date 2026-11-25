#!/usr/bin/env bash
# Writes short-lived AWS credentials (from your SSO login) to .env.aws for docker compose.
# Usage: ./scripts/aws-creds.sh [profile] && docker compose up -d backend
set -euo pipefail
cd "$(dirname "$0")/.."
PROFILE="${1:-${AWS_PROFILE:-default}}"
aws sts get-caller-identity --profile "$PROFILE" >/dev/null 2>&1 || aws sso login --profile "$PROFILE"
aws configure export-credentials --profile "$PROFILE" --format env-no-export > .env.aws
chmod 600 .env.aws
echo "Wrote .env.aws (expires with your SSO session credentials, ~1h). Restart backend to apply."
