#!/usr/bin/env bash

set -euo pipefail

API_URL="http://localhost:8000/tts"

VOICE="${1:-}"
TEXT="${2:-}"

if [[ -z "$VOICE" || -z "$TEXT" ]]; then
    echo "Usage:"
    echo "  $0 <voice> <text>"
    echo
    echo "Example:"
    echo "  $0 alloy \"Hello world\""
    exit 1
fi

curl -X POST "$API_URL" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d "$(jq -n \
        --arg text "$TEXT" \
        --arg voice "$VOICE" \
        '{text:$text, voice:$voice}')" \
    -o speech.mp3