---
worth: later
where: src/lem/board/views/panel/waiting.py:elsewhere
added: 2026-12-20
---
# The panel of a task whose repair question waits tells the owner to merge

The owner answers **Repair** with no note on the merge question of an open pull request. Lem asks
in the task's Inbox thread what to change, and the task gets one row of the kind `merge` with the
key `repair:SLUG` (`repair_row` in `src/lem/model/owner/merges.py`). The sidebar's row and its
hover say "Answer the question of what to repair in the task’s thread in your Inbox."
(`REPAIRING` in `src/lem/board/views/where.py`). The task's panel reads where he answers through
`elsewhere` in `src/lem/board/views/panel/waiting.py`, and its large card through `where_of` in
`src/lem/board/views/panel/now.py`. Neither checks the repair key: `fixed_of` of `where.py` knows
only the kinds of `FIXED`, so both fall to `answer(task)`. For an open task with no hold, `going`
in `src/lem/board/views/panel/answer.py` returns `MERGE`: "Merge the pull request on GitHub, or
tell the task’s session to land it." The panel's "Waits for" then says "Say what your repair of
the pull request should change" and, beside it, tells him to merge the pull request he just sent
back for a repair.
