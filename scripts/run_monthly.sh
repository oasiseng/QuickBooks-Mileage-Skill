#!/usr/bin/env sh
set -eu

CONFIG="${1:-config.json}"
MONTH="${2:-$(date -d 'last month' +%Y-%m 2>/dev/null || date -v-1m +%Y-%m)}"

python -m qbo_mileage generate --config "$CONFIG" --month "$MONTH"
