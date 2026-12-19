---
worth: later
where: src/lem/app/landing/pr_decisions.py:after
added: 2026-12-19
---
# A decision's reason with no end mark runs into the label of the owner's word in the pull request

The open logs the owner's answer to its line with `lem decisions log SLUG --by owner --what
"where the shape runs" --chose new --why "his answer to the line of the open" --typed
"SENTENCE"`, as `skills/lem/stages/new.md` gives it, with no full stop at the end of the reason.
`pr_decisions.after` writes the reason as it is and puts the label of his proof straight after
it. So the fold "Decided with the owner" of the pull request, its details, the merge page and the
plan's message in the Inbox each show `- where the shape runs: "new", by the owner. his answer to
the line of the open The owner's word: the owner typed "new." at 2026-12-16 18:20 UTC`: the reason
and the label read as one broken sentence. The squash commit's line does not, since
`merge_decided.line` passes the reason through `green_words.reason` and adds the full stop. Every
task whose shape starts from the open's line shows it, and so does each other reason a session
logs with no end mark. Seen in the landing of public-proof-quote-only on 2026-12-19; the line
ended the same way before that task, with the label `His word:`.
