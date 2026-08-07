#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../backend"
export PATH="$HOME/.local/bin:$PATH"
exec python3 -m uvicorn app.main:app --app-dir . --host 0.0.0.0 --port 8000 --reload
