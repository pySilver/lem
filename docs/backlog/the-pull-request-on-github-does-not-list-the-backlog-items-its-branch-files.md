---
worth: no
where: src/lem/app/landing/pr_text.py:body
added: 2026-12-12
---
# The pull request on GitHub does not list the backlog items its branch files

A task's polish pass files `docs/backlog/the-notes-keep-a-stale-link.md` with `worth: no` for a
defect outside the task, and the review files one more with `worth: later`. The body on GitHub
opens with `**Green.**` and holds no `## Filed in the backlog` or `## Filed as not worth it` list:
since 50490429e those lists, with the other notes of the build, are only in the details file
`pr-details-ROUND-DIGEST.md` in the task's folder under `.lem/state/`, which git ignores. A
teammate who reads the pull request on GitHub sees the two new files in `docs/backlog/` in the
diff, and learns what each is only from the file itself. The must-fix items of a review's stop
are not part of this: the body's `**Not green.**` reason names each of their paths. The teammate
persona of the interview of journeys-read-the-pull-request-details (2026-12-11) proposed one count
line in the frame, such as "2 items filed in the backlog".

Decided against: the short body is the owner's decision 17 of `docs/plans/2026-12-11-pull-request-text-fits-github-limit.md` ("Nobody reads those PR in detail"), whose approved criterion 1 keeps the notes of the build out of the body; each item's own file says its worth, and `docs/pull-request.md` tells a reader that the details hold the lists.
