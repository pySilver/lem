---
worth: later
where: src/lem/app/landing/filing_fixed.py:after_review
added: 2026-12-14
---
# --fixed takes a base commit as the fix after a move of the base

`after_review` takes the commits of `git log R..TIP`, with R the tip that the review recorded (`base.py` does not move it). Review 1 of a task records its tip R and finds the should r1.1. The branch is then rebased onto a newer base, or the base is merged into it. Now `R..TIP` holds every base commit since the old merge base and the rebased copy of each commit made before review 1. `lem land file T --fixed r1.1=C` takes such a commit C as the fix: a commit of the base that touches a path outside `docs/backlog/`, or the rebased copy of a commit that review 1 already read. The pull request then says "fixed in this change by C", while the docstring of `after_review` and the refusal of `commit_of` say that C is a commit of the branch after that review.

The repair is `git.commits_after(worktree, review.tip, tip, base)`, as `runs_seen.after` does: it leaves out the base's commits and the rebased copies by their patch. Until then the merge agent reads the diff of C for each "fixed in this change by C" line and calls the owner when C does not fix the defect (`skills/lem/prompts/merge.md`, step 6).

Seen by review round 1 of task no-worth-no-files-are-left as its should 1 and carried by round 2 (2026-12-14); filed on the session's decision 15.
