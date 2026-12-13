# A refusal of a probe that does not stand never suggests the removal of the whole task

careful: yes, because `lem probe remove` removes worktrees, and the fix of its refusal decides whether an agent removes another builder's probe, which reaches the topic "Lem changes a developer's repository without his word: ... a removed worktree or branch".

## Acceptance criteria

Size: full, because the refusal's fix decides whether an agent removes a worktree another builder still uses, a careful topic, so the task takes the standard track.

1. A removal by a probe's name that does not exist still refuses, and its fix tells the agent to check the name that `lem probe add` printed to it and that a probe it removed already needs no second removal, and never tells it to add a probe or to remove every probe of the task: with `export-notes.probe-1` of builder A in place, builder B's `lem probe remove export-notes --probe export-notes.probe-2` a second time, or with the typo `export-notes.probe-3`, ends with exit 1 and the code `no-probe`, its fix says both, holds no `lem probe remove export-notes` without `--probe`, and `export-notes.probe-1` still exists.
   1. Builder A runs `lem probe add export-notes` and gets `export-notes.probe-1`.
   2. Builder B runs it too, gets `export-notes.probe-2`, and removes it by that name.
   3. B runs `lem probe remove export-notes --probe export-notes.probe-2` a second time, or with the typo `export-notes.probe-3`.
   4. Lem refuses with `no-probe`: no probe of that name exists.
   5. The fix tells B to check the name `lem probe add export-notes` printed to it, and that a probe it removed already needs no second removal.
   6. `export-notes.probe-1` of A still exists.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_probe_refusal.py` in `tests/unit/task/test_probe_refusal.py`
2. The session keeps its cleanup of all the task's probes: `lem probe remove export-notes` with no `--probe` removes `export-notes.probe-1` and `export-notes.probe-2`, and the worktree `export-notes`, its branch and `gift-note.probe-1` stay.
   - no test: the change keeps behavior; the suite holds it
3. The pull request that carries this fix also deletes the backlog item `docs/backlog/the-refusal-of-a-named-probe-that-does-not-stand-tells-the-agent-to-remove.md`.
   - no test: the deletion of a backlog item, a document that no code of the change reads; it reaches no topic

## Tasks

1. **The refusal's fix names the add's name** (criteria 1, 2, 3). Tests first: the case of criterion 1 can be written before the code, and its red fix text tells the builder what to make. In `src/lem/app/tasks/probes_gone.py`, `chosen` keeps its refusal `no-probe` with its why, and its fix becomes a text that tells the agent to check the name `lem probe add SLUG` printed to it, and that a probe removed already needs no second removal; it tells the agent to add no probe, and names no `lem probe remove SLUG` without `--probe`. The module's docstring keeps its rule that no fix of this command names the whole task, and says that this refusal holds it too. The builder removes the backlog item. Files: `src/lem/app/tasks/probes_gone.py`, `docs/backlog/the-refusal-of-a-named-probe-that-does-not-stand-tells-the-agent-to-remove.md`; the tester's case in the unit level, with a plain folder `export-notes.probe-1` under the folder of the worktrees as the stand-in for A's idle probe (`standing` reads only a folder of that name), or in `tests/contract/test_probes.py` where a unit case cannot show it.
2. **The builders' retry skips a `no-probe` refusal** (documentation task, for the writer). `agents/lem-builder.md`, rule 1, says of the removal of a builder's own probe: "When the removal refuses, stop what it names and run it again". The tester and the writer take rule 1 as a standing rule (`agents/lem-tester.md`, `agents/lem-writer.md`), so the sentence reaches every agent that removes a probe by its name. With task 1's fix that a probe removed already needs no second removal, the sentence is false for a `no-probe` refusal, and it is harmful: `lem probe add` (`src/lem/app/tasks/probes.py`, `claimed`) gives the next probe one more than the highest that stands, so after B removed `export-notes.probe-2` an add of A's takes that name again, and B's run "again" removes A's new probe. The writer narrows the sentence: a refusal that names a process or git's words is stopped and run again, as today; a `no-probe` refusal is never run again, the agent checks the name `lem probe add` printed to it, and a name it removed already means its probe is gone. `skills/lem/prompts/session.md`, line 28, keeps its retry: the session's removal there has no `--probe`, and `no-probe` never comes from it. Files: `agents/lem-builder.md`.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra at high (its pane's status line), on the seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`; another family than the defender's;
- the defender: Claude Code, Opus 5.5 at high (its pane's status line).

The say-back agreed with the approved criteria and with the code: no question 1. The list held one question. The talk took 6 turns, within the bound of 6 (4 × 1 + 2).

2. **The builders' unconditional retry against a fix that says a probe removed already needs no second removal.** `agents/lem-builder.md`, rule 1, says "When the removal refuses, stop what it names and run it again", and the tester and the writer take rule 1. `lem probe add` (`src/lem/app/tasks/probes.py`, `claimed`) gives the next probe one more than the highest that stands, so after B removed `export-notes.probe-2`, an add of A's takes that name again, and B's retry of the `no-probe` refusal removes A's new probe. Repaired in 203eea225: the decision "No documentation task" was reversed, and task 2 narrows the retry so that a `no-probe` refusal is never run again. The reviewer held the repair once: its words kept the retry only for a refusal that "names a process or git's words", which misses the removal from inside the probe (`INSIDE`) and a locked worktree (`REFUSED`). Refuted with `probes_gone.py`, lines 42 to 45: each refusal with the code `probe` gives its own step and then `AGAIN`, and task 2 keeps today's sentence for that code and changes only the `no-probe` branch; the writer checks the code (`agents/lem-writer.md`). Closed, at the cause. Settled by the two, not checked by the review.

No mechanism was added: the repair changed a decision (root) and adds one sentence to an agent text. No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan: question 2 added task 2, the documentation task for the writer in `agents/lem-builder.md`, and changed the first decision from "No documentation task" to one documentation task. Task 1 is as the lead wrote it.

## Decisions

- One documentation task, task 2: no guide, stage file or agent text tells an agent to omit `--probe` (a search for `--probe` over `src`, `skills`, `agents`, `hooks`, `docs` and `tests`), but the builders' retry of rule 1 in `agents/lem-builder.md` runs a `no-probe` refusal again, against task 1's fix (plan talk, question 2).
- The session's cleanup of all probes (`lem probe remove SLUG` with no `--probe`, and the fix of `lem session next`) stays as it is: the ask keeps it, and the plan of `no-clone-in-a-task-folder` (`docs/plans/2026-12-12-no-clone-in-a-task-folder.md`, task 1) names it as the one fix of a probe that names the whole task, since by then no builder of the session runs.
- No record of which builder owns which probe: the ask names none, and it adds a mechanism a small task pays for.

## What it will not verify

- Whether a real builder follows the new fix: that is a real task's run, not a test.
