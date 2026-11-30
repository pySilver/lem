---
worth: later
where: src/lem/model/landing/moved_base.py:behind
added: 2026-11-30
---
# Under GitHub's up-to-date rule each merge runs the checks of every open pull request again

A project turns on GitHub's rule "Require branches to be up to date before merging" for its base
branch, as `docs/merge.md` offers. Five Lem pull requests are open and green. Task-1 merges;
GitHub now shows the other four `BEHIND`, and `moved_base.behind` sends each to a new round onto
the new base: a rebase and a full run of the checks. Task-2 merges after its run, and the three
left are `BEHIND` again and run again. A pull request that the merge agent merges holds no front
of the merge line, so on a day of many merges each open pull request can run its checks once for
each merge before its own, with no limit. The merge train of
`docs/backlog/a-merge-train-for-the-tasks-that-wait-to-merge.md` would bound it; the task
`moved-base-does-not-starve-a-task` left it out of its scope.
