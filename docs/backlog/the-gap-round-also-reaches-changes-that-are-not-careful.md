---
worth: later
where: src/lem/model/landing/merge.py:due
added: 2026-11-30
---
# The gap round also reaches changes that are not careful

`merge.due` takes the gap path when the reason is `CALLS` and `merge_gap.session_step` gives a step;
it does not read `branch.careful`. In a repository with no `careful` line, a green task that is not
careful gets the reply `Verdict: call.` with `Gap: add a test`. Before the task
merge-agent-merges-careful-change, that call was the owner's wait. Now a builder closes the gap, and
a fresh merge agent can then merge it with no word of the owner. The owner's ask scoped his answer
C1 of 2026-11-30 with "It holds for a repository that says so in its settings", criterion 5 speaks
of "a gap in a careful change", and the ruling's bullet puts "a builder closes a gap" after "A
careful change there". The plan's chart chose the wider path. The owner confirms the scope, or the
gap is due only where `branch.careful` is `agent`.

Found by review 1, finding 3, and review 2, finding 5, of the task merge-agent-merges-careful-change.
