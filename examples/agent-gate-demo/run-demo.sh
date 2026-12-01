#!/usr/bin/env bash
# Quick terminal demo for README / screen recording (~20s).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf .demo-venv
python3 -m venv .demo-venv
# shellcheck disable=SC1091
source .demo-venv/bin/activate
python -m pip install -q -U pip
pip install -q -e ../.. 2>/dev/null || pip install -q pyconflict

echo "=== pip cannot install incompatible pins ==="
set +e
pip install -q -r requirements-impossible.txt 2>&1 | tail -3
set -e
echo ""

echo "=== PyConflict: adding pyopenssl (shows resolver plan + caveats) ==="
pyconflict check-add pyopenssl==23.0.0 || true
echo ""

echo "=== PyConflict: safe package ==="
pyconflict check-add idna