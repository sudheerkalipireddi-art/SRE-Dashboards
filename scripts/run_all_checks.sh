#!/usr/bin/env bash
# Runs the ops checks and returns non-zero if any fail. Good for cron or CI.
# Usage: run_all_checks.sh [domain ...]
set -uo pipefail
cd "$(dirname "$0")/.."

failures=0
step() {
  echo "=== $1 ==="; shift
  if ! "$@"; then failures=$((failures + 1)); fi
  echo
}

step "Disk usage"  bash scripts/disk_alert.sh 85
if command -v docker >/dev/null 2>&1; then
  step "Docker containers" python3 tools/docker_status.py
fi
if [[ $# -gt 0 ]]; then
  step "SSL certificates" python3 tools/ssl_expiry.py "$@"
fi

if (( failures > 0 )); then
  echo "RESULT: ${failures} check(s) failed" >&2
  exit 1
fi
echo "RESULT: all checks passed"
