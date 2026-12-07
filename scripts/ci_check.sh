#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "Running TruthTrack Backend Pytest..."
(cd "$ROOT_DIR/backend" && python -m pytest -v)

echo "Running Frontend Vitest, Typecheck & Build..."
(cd "$ROOT_DIR/frontend" && npm test && npm run typecheck && npm run build)

echo "All TruthTrack CI checks passed!"
