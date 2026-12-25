#!/bin/sh
# usage: rpc.sh <method> <params-json>
set -e
ENVF="C:/Users/keita/OneDrive/Desktop/celeste-social-scheduler-live/.env"
K=$(awk -F= '/^getHookd=/{sub(/^getHookd=/,"");print;exit}' "$ENVF" | tr -d '\r\n')
URL="https://app.gethookd.ai/api/mcp/v1"
METHOD="$1"; PARAMS="${2:-{\}}"
BODY=$(printf '{"jsonrpc":"2.0","id":1,"method":"%s","params":%s}' "$METHOD" "$PARAMS")
curl -s --max-time 120 -X POST "$URL" \
  -H "Authorization: Bearer $K" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "MCP-Protocol-Version: 2025-06-18" \
  --data-binary "$BODY"
