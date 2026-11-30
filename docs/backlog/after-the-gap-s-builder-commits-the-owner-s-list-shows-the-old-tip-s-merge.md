---
worth: later
where: skills/lem/stages/land.md
added: 2026-11-30
---
# After the gap's builder commits, the owner's list shows the old tip's merge

Step 7 of `skills/lem/stages/land.md` tells the session to end the span "builder, the close of a
gap" first, then to run `lem land next` and `lem land start`. Once the span ends,
`merge_gap.closing` is false and `merge_gap.due` is None, since the gap round is written. So
`merging.gap_of_session` is false, `proposed_wait` is `owner`, and `calling` returns the old read.
The owner's list cannot see the builder's new commit in the worktree. "Waits for you" shows "Read
the merge review" and a merge row for the old tip, which has no fix, until `lem land start` moves
the landing out of `open`, and a merge row can go to his phone. The window is two commands of the
session, on the normal path of a gap. The landing side is right: `phases.opened` names `start` for
a moved tip. One fix: step 7 runs `lem land next` and `start` before it ends the span when the
builder committed.

Found by review 2 of the task merge-agent-merges-careful-change, finding 2.
