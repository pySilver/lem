# A project's own secret scan in its pre-push hook, and a push refusal that keeps the hook's words

careful: no, because the change is the words of one refusal and one part of a docs page: no push that happens today stops, no push that stops today happens, and no record, check, merge or question changes; no topic of `flow.topics` is in reach (checked against each of the thirteen; the nearest, "Lem changes a developer's repository without his word: a push", is not reached, since the push's arguments stay as they are).

## Acceptance criteria

Size: full, because a check found that Lem's refusal of a push drops the words of the project's pre-push hook, so the docs sentence of the ask needs a repair of that refusal first, and a plan never takes the fast track.

1. The `[checks]` part of `docs/settings.md` tells a developer who wants a secret scan to put his own scanner in his project's Git pre-push hook, a hook in the folder that core.hooksPath names too when the task's worktree has that folder (a folder of the branch, an absolute path, or one that checks.setup makes), and to make it read each commit that a push sends and not only the last one; it says that Lem runs that hook each time it pushes a task's branch from the task's worktree, never skips it, and never installs or changes it; and that when the hook refuses, no branch and no pull request reach the remote, and the task's session stops and tells the owner the hook's words.
   1. A throwaway repository with a bare remote and a pre-push hook that reads each pushed commit's diff and prints "secret found" and exits 1 when one adds the line `TOKEN=abc`: a branch with one commit that adds `TOKEN=abc` and a next commit that removes it. Lem's push of that branch from a worktree of the repository fails, the bare remote has no such branch after it, and the refusal Lem returns holds "secret found".
   2. The same repository and hook with a branch whose commits never add that line: the same push succeeds, and the branch is on the bare remote.
   3. The same hook in a folder of the branch that `core.hooksPath` names by a relative path, and none in `.git/hooks`: the push of step 1 fails the same way.
   4. The same folder only in the main checkout, ignored by git, so that the worktree does not have it: the push of step 1 runs no hook and succeeds, which is why the page names the condition.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_git.py` in `tests/contract/test_git.py`
2. When the project's pre-push hook refuses the push of a task's branch, Lem's refusal holds each line the hook printed, on its standard output and on its standard error, beside git's own line, and its fix says to tell the owner what the hook said, that the hook is never skipped, that when the hook reads each commit of the push (a secret scan does) what it found must leave each commit of the branch that holds it and not only the last one, and that the step runs again once the cause is gone.
   1. Task fix-login's landing pushes its branch `fix/fix-login`.
   2. The project's pre-push hook prints "1 finding" on its standard output and "secret found in config.py at commit 1a2b3c4" on its standard error, and exits 1.
   3. Git prints "error: failed to push some refs to 'origin'".
   4. Lem refuses with `git-refused`: its why names the branch and holds "1 finding", "secret found in config.py at commit 1a2b3c4" and git's line.
   5. Its fix says to tell the owner what the hook said, that the hook is never skipped, that when the hook reads each commit of the push what it found must leave each commit of `fix/fix-login` that holds it and not only the last one, and that `lem land next fix-login` names the step again once the cause is gone.
   6. A push that origin's move refuses (the lease) keeps its words and its fix as today: `lem land next fix-login` names what origin holds now.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_git.py` in `tests/contract/test_git.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_propose.py` in `tests/unit/landing/test_propose.py`
3. The same part of `docs/settings.md` tells the developer to set his scanner to name where it found a secret (the file, the line, the commit) and never to print the secret's value, because Lem gives the hook's whole output to the agent of the task's session in its refusal and removes no value from it; and it names each place where Lem keeps those words.
   - no test: a sentence of a document

## How it works

```mermaid
flowchart TD
  A["The landing pushes the task's branch"] --> B{"Does the project's pre-push hook refuse?"}
  B -->|"no"| C["The branch and the pull request reach origin"]
  B -->|"yes"| D["Nothing reaches origin"]
  D --> E["The refusal holds each line the hook printed and git's line"]
  E --> F["The task's session tells the owner what the hook said"]
  F --> G["Once the cause is gone from each commit that holds it, the step runs again"]
  B -->|"origin moved under the push"| H["The lease refusal, as today"]
```

## Tasks

1. **The push refusal keeps the hook's words** (criteria 1 and 2). In `src/lem/adapters/git_cli_acts.py`, `Rewrite.push` gives a refusal that is not the lease's with each line of git's standard output and standard error (`all_words` of `src/lem/adapters/git_cli_shell.py`), not `last_words`, which keeps only git's last line of standard error ("error: failed to push some refs"). The lease's two refusals keep their words. In `src/lem/app/landing/propose_push.py`, `sent` gives a refusal that is not the lease's the fix of criterion 2, and the lease's its fix of today. The same refusal also comes from a push that fails with no hook (the credentials, the network, a rule of the forge), so the fix words "what the hook said" so that it holds there too: what git said, with a pre-push hook's words among it (Fable's note, decision 7). The feature sync (`src/lem/app/tasks/sync_push.py`) and the split (`src/lem/app/tasks/split_branch.py`) take the same words from the adapter and keep their own fixes. Tests: in `tests/contract/test_git.py`, the cases of criterion 1 (a hook that reads each pushed commit's diff, a branch that adds `TOKEN=abc` and removes it, a clean branch, the hook in a relative `core.hooksPath` folder of the branch, and the same folder only in the main checkout and ignored by git, where the push runs no hook) and the case of criterion 2 (a hook that prints on both streams); extend `test_a_push_a_hook_refuses_is_no_lease_refusal` rather than write a second hook case beside it. In `tests/unit/landing/test_propose.py`, the fix of the two refusals.
2. **The docs page** (criteria 1 and 3). The `[checks]` part of `docs/settings.md` gets the text of criteria 1 and 3, with the condition on a relative `core.hooksPath` folder (the worktree has it only when the branch holds it or `checks.setup` makes it), and each place where Lem keeps a refusal's words, which the builder reads in the code (the JSON that the command prints to the task's session; `lem.log` takes faults only, `src/lem/kernel/logs.py`; the landing record's `refused` is a refused merge, not a push), in ASD-STE100 like the rest of the page, in a few short sentences, with no scanner named (the rulings' "Lem's docs do not speak for another tool"). `.venv/bin/zensical build --clean` builds it with no new warning.

## Decisions

- The hook's words come from both of git's streams, since git gives a pre-push hook's standard output to its own standard output and its standard error to its own (a probe of the dialectic's antithesis, 2026-12-08, with a hook that ran `echo "secret found"; exit 1`: the words were on standard output, and standard error held only "error: failed to push some refs").
- No bound on the number of lines: a refused push is rare, and the commit's refusal (`Rewrite.commit`) keeps all of git's words the same way.
- The fix sends the hook's words to the owner and changes no commit: the scan is the project's own, and removing a secret from a branch's history is a rewrite of the task's own branch, which is his call.
- The criteria are the ladder's picks: criterion 1 and 2 by the experts (decisions 6 and 7), criterion 3 by the dialectic (decision 5).
- No stage file changes: `skills/lem/stages/land.md` says to act on the fix of a code it does not name.

## What it does not verify

- A scanner's own behavior: the cases use a hook script of a few lines, since Lem ships and runs no scanner.
- A hook manager's own install: the cases put the hook folder in the branch or only in the main checkout; whether a given manager makes its folder in a new worktree is that manager's, and the page names `checks.setup` as the place that makes it.
