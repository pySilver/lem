# The five must-fix that codex-can-drive-a-task left open

careful: yes, because tasks 1 and 2 reach "A builder or a lead works outside its brief" (the reach rule of a Codex patch, and a Codex lead that runs with no reach rule), task 3 reaches "Lem changes a developer's repository without his word" (a merge agent that moves a branch), and task 5 reaches "A criterion's test is taken as its proof when it is not".

Status: planned. Base: `main` at bb79ec641, the merge of pySilver/lem#357.

## Acceptance criteria

Size: full, because the change has five defects in four modules, a proof that #357 left out, and a page of the docs, and three careful topics.

1. A Codex builder's patch that puts spaces or a tab before the name of the file it changes is still refused when that file is in my main checkout, and still goes through when the file is in the task's own worktree.
2. When either of Lem's two Codex hooks (the one that runs when a session starts, or the one that checks each write) is off or not trusted in Codex's `/hooks`, Lem refuses to open a Codex task session, names the hook that is off and the step in `/hooks` that turns it on, and opens the session once both are on.
   1. In Codex's `/hooks`, the owner turned Lem's PreToolUse hook off, or never trusted it.
   2. `lem session open` for a task whose session seat is Codex refuses, and names the step in `/hooks` that turns the hook on.
   3. With both hooks trusted and on, the same command opens the session.
3. When the merge agent runs on Claude Code, nothing it runs in its shell can change a file in the task's worktree or in the repository's git data, so a command like `git branch -f fix/report-dates HEAD~1` fails and the branch stays on its commit.
4. On a Mac with Claude Code older than 2.1.98 and a project that uses Claude Code for every job, `lem doctor` says Claude Code is too old and gives the command to update it, with no "missing" message and no hint about Codex; a Mac with no Claude Code at all still gets the hint that it can run every job on Codex.
5. When I answer "Yes" in the Inbox to a question from a task that Codex runs, my reply counts as my approval just as it does for Claude Code, and a message from the agent in the same thread never counts as my approval.
6. The install page says what a Mac needs: the Plannotator plugin of Claude Code and the `StopFailure` hook are needed only where a seat runs on Claude Code, and on a Mac with every seat on Codex `lem doctor` does not fail for them.

## Tasks

1. **The reach rule reads a patch's file line with spaces before it.** `src/lem/hooks/reach_edit.py`, `patched`: strip each line's leading whitespace before the match against `PATCH_HEADS`, since Codex applies such a line as a file line (the merge agent's confirmation in #357's merge review; the builder checks it against Codex's patch parser and says what it read). Criterion 1. Tests first: a red case of the hook's input tells the builder exactly what to make.
2. **A Codex lead opens only with Lem's reach hook trusted and on.** `src/lem/adapters/codex_plugins.py`, `installed`: besides the `session-start` hook of `sessionStart`, find Lem's `reach` hook of `preToolUse` and refuse, with its own code and the `/hooks` step, when it is absent, off or not trusted; `harness_codex.py` calls it for the launch and for the hand-over, and both keep calling it. Criterion 2. Tests first: the refusals are facts of a fake `hooks/list` answer, known before the code.
3. **A Claude merge agent's sandbox writes none of the shared git folder.** `src/lem/cli/seat/run.py`, `access_of`, and `src/lem/adapters/seat_command.py`, `Access` and `claude_reader`: the merger's access names, beside its worktree, the worktree's git folder and the common git folder (`git rev-parse --path-format=absolute --git-dir --git-common-dir`, as `seat_profile.reach_of` reads them), and its sandbox's `denyWrite` holds all three. A Codex merger keeps `--sandbox read-only`. Criterion 3. Tests first: the denied paths of the built command are known before the code.
4. **An old Claude Code is too old, not absent.** `src/lem/cli/doctor/claude_seats.py`, `session_rows`: offer the Codex seats line only when `claude` is not on the PATH, and keep the row of `agents.claude_dated` (too old, with the update line) when it is there and older than 2.1.98. Criterion 4. Tests first: the two rows are known before the code.
5. **The proof of criterion 5.** The tester writes the case of an Inbox reply in a Codex lead's task in `tests/unit/owner/test_owner_word.py`, beside the typed case of #357, and breaks the reply path in a throwaway copy first, as rule 2 of "The rules of a test" says. A builder starts only when the case shows a defect of the code; then it repairs it in `src/lem/app/owner/word_reply.py` or where the case points. Criterion 5. Tests first: the case is the task.
6. **The install page.** The writer corrects `docs/install.md`: under "Required", the line of the `plannotator@plannotator` plugin and the paragraph "If `claude plugin list` does not show ...", which say that `lem doctor` fails without the plugin; and "The StopFailure hook", which says that `lem doctor` fails until the entry is there. Each says what `lem doctor` does on a Mac whose seats all name Codex, read from `src/lem/cli/doctor/` (`plannotator_plugin.py`, `plannotator_rows.py`, `mailbox_hooks.py`, `seat_needs.py`), and the page is looked at on the built site at 375, 390 and 430 px, a tablet's width and a desktop's. Criterion 6.

## Decisions

- **Which Codex hooks a launch requires.** The SessionStart `session-start` hook, as today, and the PreToolUse `reach` hook, which carries the reach rule and the load fence. Not the `serve` and `corrections` hooks: without them no guard fails (the board's server starts another way, and a missed correction harms no task), and `lem doctor` already has a row for each event (`codex_plugin.py`). It rests on `hooks/codex.json`, where the PreToolUse entry with matcher `^(Bash|apply_patch)$` runs `hooks/run reach`.
- **What a Claude merge agent may not write.** The worktree, the worktree's git folder and the common git folder. It rests on the docstring of `claude_reach`, which says that Claude Code's sandbox writes the shared git folder of a linked worktree, and on the merge agent's own confirmation in #357's merge review that a branch moved. The merge agent writes its review through `lem`, outside those folders, so the denial takes nothing from it.
- **Where the strip goes in the reach rule.** Leading whitespace only, before the match; the path keeps its own `strip()` after the head, as today. A line with text before `***` that is not whitespace names no file, for Lem and for Codex alike.

## What it will not verify

- A real Claude Code sandbox that refuses the merger's `git branch -f`: the case checks the command's `denyWrite` list, since a live sandbox run needs Claude Code signed in, which the landing's checks do not have. That Claude Code's `denyWrite` refuses a write the sandbox would otherwise allow is from its sandboxing docs, read for `claude_reach` on 2026-12-11.
- A real Codex `hooks/list` with the PreToolUse hook off: the case uses the answer's form that `codex_plugins.Discovered` decodes, as #357's cases do.
