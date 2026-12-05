---
worth: yes
where: src/lem/model/landing/carry.py:source
added: 2026-12-05
---
# His word to merge a tip that no review covers ends at one clean rebase

Task `serve-log-notes-problem-once` (pull request #192) of the proof of 2026-12-03 was proposed not
green at `033248df2`, because no review covered its last commit. At about 09:33 UTC the owner said
merge. Lem refused the merge for the moved base (09:33:18) and kept his approval. Round 2 rebased
`033248df2` to `47e66c7af` with no conflict and no path in `unshown_paths` (09:33:41,
`based.carried: false`). The checks passed in 643 seconds. The proposal of 09:44:38 then said
`owner_merge: ended`, "the previous approval does not cover the change on the new base". The merge
agent read again (`call`, 09:46:35), and he merged at 09:48:17: a second act and 15 minutes.

The cause is on main. His approval carries onto a rebased tip only through
`carry.proposed_carries`, which needs `carry.source`. `source` returns a tip only when the newest
answered review carried (`based.carried`), and `base.judged` sets that from git's merge of the tip
that review covers (`After.reviewed`). Here the reason his merge was needed is that no review
covers the tip, so the merge of the reviewed tip `77a701895` is not the new tree, and the clean
rebase of the tip he approved counts for nothing. `merge_approval_why.uncarried` then gives
`UNCOVERED`.

`a-proposal-of-a-rebased-tip-ends-his-approval-after-two-more-clean-rebases.md` names the same
function with another input: there a review covers the tip, and two more rebases break the chain.

The fix: judge the carry of his approval from the tip he approved (`proposed.tip`), by git's merge
of that tip onto the new base against the new tree, apart from the review's carry. That would
probably close the other item too (untested).

Surfaced in the proof of 2026-12-03 (F11), checked against main at 2c750e697 on 2026-12-05.
