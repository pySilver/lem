---
worth: yes
where: src/lem/app/landing/item_carry.py:added
added: 2026-12-05
---
# The worth commit of the Jev step after the last review makes the request not green

Task `serve-log-notes-problem-once` of the proof of 2026-12-03 had its second review at 08:21:10
UTC on `77a701895`. `lem land file` then committed two backlog items with `worth: no`
(`c4ed48456`), and a review covers such a commit. Jev scored both items over the bar (0.77 and
0.70), and the session changed them to `worth: later` in a commit of their own (`033248df2`,
08:21:59), as the stage tells it to. The checks passed at 08:33:00 with the line "no review is due,
so it is proposed, nothing for you". The proposal of 08:33:07 was not green: "the review does not
cover this change: nobody reviewed what changed after it". The merge became the owner's, for a
change that two reviews had cleared and a two-line edit of two item files had changed.

The cause is on main. In `stages/land.md`, the step after a `jev-over` refusal of `propose` says
an item Jev calls over the bar "becomes `worth: later` in a commit of its own, and `checks` runs
before the step again". Coverage accepts after the review only commits that add new item files:
`item_carry.added` requires that the parent did not have each path, so a change of an item that
`file` wrote breaks the chain, and `review_cover.covers` gives `stale`. The new run of the checks
that the stage asks for also drops `items_after`, which is
`a-run-of-the-checks-on-the-tip-file-made-drops-the-items-after-the-review-so-the-review-no-longer-covers-it.md`.
After two rounds no review is due (`review_due.ROUNDS`), so nothing covers the edit.

What a reader could get wrong: the session said "the error is mine", but it did what the stage
text says.

The fix: `lem land file` asks Jev about each item under the bar before its one commit and writes
the `worth` that the answer gives, so that no commit of the session comes after the last review.
To accept a `worth` edit in coverage instead also needs the fix of the item named above.

Surfaced in the proof of 2026-12-03 (F8), checked against main at 2c750e697 on 2026-12-05.
