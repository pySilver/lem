---
worth: later
where: src/lem/app/landing/merge_step.py:allowed
added: 2026-12-02
---
# A server merge refused as not due after the checks changed leaves nothing on the record

Found by the read of GPT 6.2 Sol of the branch `repair/one-rule-for-the-due-step` (finding 3,
2026-12-02), and checked in the code; not run.

1. An open task gets a merge agent's read whose verdict is `merge`. The board's step is `merge`,
   and its actor is the server (`model/owner/due.py:opened`, from `merging.merge_wait` →
   `merges`).
2. The project's check commands change in `.lem/settings.toml`.
3. The live rule now says `start`: `model/landing/phases.py:pending` gives a new round when
   `checks.holds` is due and the proposed tip is the tip (lines 88 to 94).
4. The merge duty starts the server's merge (`board/duties/merge_run.py`). Under the step lock,
   `app/landing/merge_step.py:allowed` (lines 49 to 56) reads `phases.due`, finds `start`, and
   `merge_word.admits` gives False for `by=merger`, so `say.not_due` raises before the merge's
   act and before `reconcile.kept`.
5. `board/duties/merge_run.py:ran` (lines 67 to 70) keeps the refusal in the server's memory
   (`kept.said`, a line in the server's log) and waits `memory.RETRY` under the key of
   `board/duties/merge.py:key_of` (the task, its proposed tip, its newest read). The next try,
   300 seconds later, is refused the same way, again and again.

What the record holds: the proposal and the read that says merge. What it does not hold: any
refusal. `Landing.refused` is written only by `app/landing/reconcile.py:kept`, which the `not-due`
refusal never reaches.

What the owner sees: no row. The board still says the server merges it, no wake goes to the
session, and the row of a due step that did not start does not show, since the board's actor is
the server.

The smallest write: when the server's merge (`by=merger`) is refused as `not-due` because the
checks changed, keep the existing refusal code `checks-changed` (kind `tip` in
`model/landing/merge_standing.py:KINDS`) through `reconcile.kept` → `merge_standing.refused_of`
→ `Landing.refused`. No new record value. Its side effects: the owner's merge row shows, since
`model/owner/merging.py:refused_wait` gives `owner` for a refusal of Lem that is not of kind
`base`; and the conflict duty wakes the session once with `refused`
(`board/duties/conflict.py:answered_by_session`, a refusal by the merger of the proposed tip).
That changes who gets a row for a refused merge, so it belongs with the one approval rule of
step 5.
