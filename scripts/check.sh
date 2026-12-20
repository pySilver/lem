#!/bin/bash
# The portable checks for a clean checkout, CI and a remote Stop hook.
set -euo pipefail
cd "$(dirname "$0")/.."
uv sync --locked
if [[ ! -x node_modules/.bin/eslint || package-lock.json -nt node_modules/.package-lock.json ]]; then
    npm ci --no-fund --no-audit
fi
# Keep the first failure visible to the hook even when the next level passes.
failed=()
for level in gates unit; do
    if ! env -u CI -u GITHUB_ACTIONS .venv/bin/python -I -B tests --level "$level"; then
        failed+=("$level")
    fi
done
if (( ${#failed[@]} )); then
    echo "Failed levels: ${failed[*]}" >&2
    exit 1
fi
