# A Codex worker's Git metadata refusal

## The brief

If the sandbox refuses the Git index, object or ref for a local commit, keep your completed
edits in the task's worktree. Run the checks you can run there. Report the exact refusal, the
changed paths, the intended commit message and the check results. Leave the commit to the
session that started you.

## The session that opened the worker

When a worker reports this refusal, compare its report with the actual diff and the assigned
step. Use the task's worktree. Check the index and any changes that were there before the
worker. Only commit the worker's verified change. If a staged change belongs to another step,
or you cannot tell its edits from another change in the same file, stop this step and resolve
that before staging. Stage the verified paths and commit them with the worker's message if it
fits the project. Check the resulting commit and take it as the worker's result for this step.

The live Codex trial on 2026-12-10 edited the task's README and got a refusal for the linked
worktree's `index.lock` under the main checkout's `.git` folder. The parent checked the empty
index and the one changed path, then committed that path in the task's worktree.
