#!/bin/bash
# examples/curl_examples.sh — S/1 API usage examples with curl
# Requires: S1_API_KEY environment variable
# Get a free key at: https://s1.salientone.eu/signup

: "${S1_API_KEY:?Set S1_API_KEY environment variable}"
BASE="https://s1.salientone.eu"

echo "=== 1. List all countries with scorecards ==="
curl -s -H "x-api-key: $S1_API_KEY" "$BASE/scorecard/api/countries" | python3 -m json.tool | head -30

echo ""
echo "=== 2. Get Ukraine country risk scorecard ==="
curl -s -H "x-api-key: $S1_API_KEY" "$BASE/scorecard/api/country/ukr" | python3 -m json.tool | head -40

echo ""
echo "=== 3. Screen a name (sanctions only) ==="
curl -s -X POST "$BASE/api/screen" \
  -H "x-api-key: $S1_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name":"Viktor Bout","mode":"sanctions","type":"person","minScore":0.35}' \
  | python3 -m json.tool | head -30

echo ""
echo "=== 4. Screen a name with nationality filter ==="
curl -s -X POST "$BASE/api/screen" \
  -H "x-api-key: $S1_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name":"Mohammed","mode":"all","country":"SA","minScore":0.5}' \
  | python3 -m json.tool | head -20
