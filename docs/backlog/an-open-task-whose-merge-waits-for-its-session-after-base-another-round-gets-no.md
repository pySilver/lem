---
worth: later
where: src/lem/model/owner/need.py:needs_agent
added: 2026-11-30
---
# An open task whose merge waits for its session after "Base: another round" gets no row when its session is gone

After Base: another round, merge_wait is relands and the session closes before lem land start; needs_agent is True for an open task only on reads, so need gives no session-gone row and calling gives no review row: Waits for you shows nothing for the task

The task merge-agent-merges-careful-change adds a second way into the same wait. With `careful =
"agent"`, the session runs `lem land gap`, which starts the span "builder, the close of a gap", and
the session goes before its builder replies. Only the session ends that span, so
`merge_gap.closing` stays true, `merging.gap_of_session` holds, `proposed_wait` is `relands`, and
"Waits for you" shows nothing for the task, with no end (review 2, finding 1). The same fix covers
both: `needs_agent` gives the session row for `relands` too.

Seen outside the change by review round 2 of task merge-agent-merges-careful-change (2026-11-30); the base commit has it.
