#!/bin/bash
# Only a remote session must pass the portable checks before it stops.
set -eu
[ "${CLAUDE_CODE_REMOTE:-}" = true ] || exit 0
cd "${CLAUDE_PROJECT_DIR:?}" || exit 2
umask 077
# Each project and conversation gets its own limit. Hook input arrives on stdin.
session=$(node -e '
  const input = require("node:fs").readFileSync(0, "utf8");
  const key = input.trim() ? JSON.parse(input).session_id : "manual";
  process.stdout.write(require("node:crypto").createHash("sha256").update(key).digest("hex"));
') || exit 2
tries=".claude/.stop-$session"
log=$(mktemp "${TMPDIR:-/tmp}/lem-check.XXXXXXXX") || exit 2
trap 'rm -f "$log"' EXIT
if bash scripts/check.sh > "$log" 2>&1 < /dev/null; then
    rm -f "$tries"
    exit 0
fi
if [[ -L "$tries" ]]; then
    echo "The Stop counter must be a regular file." >&2
    exit 2
fi
echo try >> "$tries"
if [ "$(wc -l < "$tries")" -gt 3 ]; then
    rm -f "$tries"
    echo '{"systemMessage":"The checks still fail after three repairs. Report the failure."}'
    exit 0
fi
echo "scripts/check.sh failed:" >&2
tail -n 80 "$log" | tail -c 8000 >&2
echo "Report a blocked or incorrect check. Keep its requirements intact." >&2
exit 2
