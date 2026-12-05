#!/usr/bin/env bash
# Example: get a token, then send one chat request (OpenAI format) with curl.
#
# Fill in .env first (copy .env.example). Your values come from the WashU AI API
# portal, https://askwashu-api.wustl.edu/ (My Apps for credentials, Test Config
# for the token URL, scope, gateway URL and model IDs). Requires the WashU
# network or VPN. Both headers below (Bearer token and X-Api-Key) are required.
# Usage:  set -a; source .env; set +a; ./examples/curl/chat.sh
set -euo pipefail
: "${WASHU_AI_TOKEN_URL:?}" "${WASHU_AI_CLIENT_ID:?}" "${WASHU_AI_CLIENT_SECRET:?}"
: "${WASHU_AI_SCOPE:?}" "${WASHU_AI_API_KEY:?}" "${WASHU_AI_GATEWAY:?}" "${WASHU_AI_MODEL:?}"

# The client secret is sent on stdin (@-), not as a command-line argument, so other users on a shared
# machine can't see it in the process list. -f makes curl fail clearly on HTTP errors.
TOKEN=$(printf 'grant_type=client_credentials&client_id=%s&client_secret=%s&scope=%s' \
    "$(python3 -c 'import os,urllib.parse as u; print(u.quote(os.environ["WASHU_AI_CLIENT_ID"], safe=""))')" \
    "$(python3 -c 'import os,urllib.parse as u; print(u.quote(os.environ["WASHU_AI_CLIENT_SECRET"], safe=""))')" \
    "$(python3 -c 'import os,urllib.parse as u; print(u.quote(os.environ["WASHU_AI_SCOPE"], safe=""))')" \
  | curl -sf -X POST "$WASHU_AI_TOKEN_URL" \
      -H "Content-Type: application/x-www-form-urlencoded" --data-binary @- \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Look up this model's base_url in the discovery list (each model has its own).
BASE_URL=$(curl -sf "$WASHU_AI_GATEWAY/discovery/v1/getConfiguration" \
  -H "Authorization: Bearer $TOKEN" -H "X-Api-Key: $WASHU_AI_API_KEY" \
  | python3 -c "import sys,json; m=sys.argv[1]; print(next(x['base_url'] for x in json.load(sys.stdin)['models'] if x['id']==m))" "$WASHU_AI_MODEL")

# OpenAI-format models: <base_url>/chat/completions
# (The token and API key are in -H arguments here for readability. On a shared machine, put the headers in a
#  file only you can read and pass it with  -H @headers.txt  instead.)
curl -sf -X POST "$BASE_URL/chat/completions" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Api-Key: $WASHU_AI_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"model\": \"$WASHU_AI_MODEL\", \"messages\": [{\"role\": \"user\", \"content\": \"Hello!\"}]}" \
  | python3 -m json.tool
