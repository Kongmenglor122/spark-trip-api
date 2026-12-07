#!/usr/bin/env bash
set -euo pipefail

for attempt in {1..20}; do
    if curl --fail --silent --max-time 2 http://127.0.0.1:8000/openapi.json >/dev/null; then
        exit 0
    fi
    sleep 1
done

echo "Spark Trip did not serve OpenAPI after deployment." >&2
docker logs --tail 50 spark-trip-api >&2 || true
exit 1
