---
worth: later
where: src/lem/app/landing/pr_decisions.py:after
added: 2026-12-11
---
# The line of a pick by time says its event is below, but the event is above it

A task whose record Lem 0.4.19 wrote holds a pick by time: decision 4, the recommended option of
a card that waited 30 minutes with no answer of the owner. `lem land propose` writes the event's
document, folded as "The event of decision 4, event-4.md", in the head of the pull request's body,
under the reason that names the pick (`pr_head.blocks`, `pr_events.blocks`). The line of
decision 4 in the fold "Decided without a person" comes after the results and the explainers, and
ends with "its event is event-4.md, below" (`pr_decisions.after`). The event is above the line,
so a reader who looks below it finds no event. A fix changes the line's words, and a body the
release before wrote then gets the changed line again at the next edit, as `merge_picks.missing`
compares whole lines (decision 25 of pull-request-text-fits-github-limit).
