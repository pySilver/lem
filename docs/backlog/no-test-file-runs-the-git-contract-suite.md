---
worth: no
where: tests/contract/suites/git.py
added: 2026-12-11
---
# No test file runs the git contract suite

`tests/contract/suites/git.py` holds the contract suite that checks `ModelGit`, the stand-in for
git that many unit cases of the landing use, against real git. Commit `2b0b24b0c` deleted
`tests/contract/test_git.py` and `tests/contract/test_git_model.py`, the two files that ran it, so
since then a difference between `ModelGit` and real git fails no level of the suite. The task
suite-git-acts-and-cleanup chose a contract file of its own over a runner of this suite (its
decision 4).

Decided against: only a reader of the code meets it; the owner's ruling of 2026-12-08 ("Delete now, write after") cut the suite, and the task new-suite-from-the-merged-list decides which git cases come back.
