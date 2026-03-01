#!/usr/bin/env bash
# Health Check Script for AWS SRE Infrastructure
# Validates endpoint availability and reports status.

set -euo pipefail

ENDPOINTS=(
  "http://localhost:80/health"
)

TIMEOUT=5
RETRIES=3
EXIT_CODE=0

check_endpoint() {
  local url="$1"
  local attempt=1

  while [ "$attempt" -le "$RETRIES" ]; do
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout "$TIMEOUT" "$url" 2>/dev/null || echo "000")

    if [ "$HTTP_CODE" = "200" ]; then
      echo "[OK]    $url (HTTP $HTTP_CODE)"
      return 0
    fi

    echo "[RETRY] $url (HTTP $HTTP_CODE) - attempt $attempt/$RETRIES"
    attempt=$((attempt + 1))
    sleep 2
  done

  echo "[FAIL]  $url (HTTP $HTTP_CODE after $RETRIES attempts)"
  return 1
}

echo "=== SRE Health Check ==="
echo "Timestamp: $(date -u '+%Y-%m-%dT%H:%M:%SZ')"
echo ""

for endpoint in "${ENDPOINTS[@]}"; do
  if ! check_endpoint "$endpoint"; then
    EXIT_CODE=1
  fi
done

echo ""
if [ "$EXIT_CODE" -eq 0 ]; then
  echo "All endpoints healthy."
else
  echo "One or more endpoints failed health check."
fi

exit "$EXIT_CODE"
