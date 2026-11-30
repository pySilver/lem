---
worth: later
where: src/lem/app/landing/merge_called.py:answered
added: 2026-11-30
---
# GitHub's behind refusal of the server's merge of a merge agent's task wakes no session

The board's server merges a task that its merge agent called, with no standing approval of the
owner. Lem fetches under the merge lock, sees origin's base, and calls GitHub's merge. In the
seconds between that fetch and the call, another merge moves the base, and the base branch has
GitHub's rule "Require branches to be up to date", which binds Lem's login. GitHub answers that
the head is behind its base (`MergeBehind`).

`merge_called.answered` and `behind_kept.behind` (`src/lem/model/landing/behind_kept.py`) keep no
`Refused`, no intent and, for the merge agent's merge, no standing approval.
`board/duties/conflict.py:refused` needs a stored refusal, `board/duties/merge_wakes.py:stands`
needs a standing approval, `merge_wakes.reads` needs a merge that waits for the merge agent's
read, where `merging.merge_wait` gives `front` for a head that GitHub shows behind, and no duty
of `src/lem/board/duties/` reads `PullSeen.behind`. So no duty wakes the task's session for the new round that `moved_base.round_due` names, and the task
stays open with a pull request behind its base until a person looks at it.
