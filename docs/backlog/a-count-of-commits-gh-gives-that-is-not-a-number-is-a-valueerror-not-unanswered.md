---
worth: no
where: src/lem/adapters/forge_gh_shell.py:Gh.commits
added: 2026-11-30
---
# A count of commits gh gives that is not a number is a ValueError, not Unanswered

`Gh.commits` in `src/lem/adapters/forge_gh_shell.py` turns gh's answer to
`gh api repos/OWNER/REPO/pulls/NUMBER --jq .commits` into a number with `int(...)`. An answer
that is not a number raises `ValueError`, not `Unanswered`. `originals` in
`src/lem/adapters/forge_gh_history.py` reaches it in the board server's look at a merged pull
request, so the board keeps that failure as a duty failure in memory only, and `forge.json` does
not keep it as a failed look, as it keeps a failed decode of gh's JSON
(`src/lem/adapters/forge_gh_json.py`).

Seen by a builder of task board-looks-at-open-pull-requests (2026-11-30).

Decided against: GitHub's `commits` of a pull request is a number, and nobody saw another answer
