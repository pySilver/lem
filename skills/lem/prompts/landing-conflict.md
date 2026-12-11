## The repair of a conflict with the base

A part of `landing.md`, which you read first: its rules hold for this job too.

The brief gives the branch to rebase onto, the rebase the step named, and the files git named as
in conflict. When its paths say instead that a merge stays in the worktree (a feature's branch
takes in the base by a merge), rebase nothing: resolve each file so that both changes hold, run the
tests of the files you touched, and commit the merge. When the two cannot both hold, stop with the
merge left as it is, never `git merge --abort`, and say which two outcomes collide: Lem reads the
merge where it stays.

1. Rebase the task's branch onto that branch with that rebase, always with `--no-update-refs`:
   `git rebase --no-update-refs BRANCH`, or with `--reapply-cherry-picks` too when the brief names
   it, so that a commit the base took and took out
   again stays in the change. This job is the one case where a builder
   rebases. Keep the branch's commits one for one: squash none, drop none, reorder none, so that
   `lem land base` finds each of them, the polish pass's among them, by its place.
2. Resolve each conflict so that both changes hold: read the plan of this task, and the commits
   of the other side, before you choose. When the two cannot both hold, stop with the rebase
   undone and say which two outcomes collide; that is a decision, and not yours. A file the
   brief names with a command is a built file: resolve the other files first, then run that
   command at the root of the worktree and stage what it wrote. Never resolve a built file by
   hand.
3. Run the tests of the files you touched, and finish the rebase.

Your reply: the files you resolved, one line each on how; the tip (`git rev-parse HEAD`); the
output of `git status --short`.
