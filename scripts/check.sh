#!/bin/bash
# The portable checks for a clean checkout, CI and a remote Stop hook.
set -euo pipefail
cd "$(dirname "$0")/.."
uv sync --locked
if [[ ! -x node_modules/.bin/eslint || package-lock.json -nt node_modules/.package-lock.json ]]; then
    npm ci --no-fund --no-audit
fi
# Use the same assertion output as the local test entry.
for level in gates unit; do
    env -u CI -u GITHUB_ACTIONS .venv/bin/python -I -B tests --level "$level"
done
