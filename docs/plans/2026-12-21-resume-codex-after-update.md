# Resume a Codex conversation after an update of Lem

careful: no, because the change adds words to the end of an update and to `docs/update.md`: the
update's steps, their order and its record stay as they are, so no topic of `flow.topics` is in
reach (checked against "Lem writes over something of the developer's" and "Lem as a plugin does
not load": the change writes no setting and installs nothing).

## Acceptance criteria

Size: full, because the advice reaches the end of `lem update`, the board's Update panel and the update guide.

1. When `lem update` has tried to install Lem in Codex again, whether that worked or failed, its last lines say that if a Codex conversation still open during the update shows "Hook failed" on every turn, the fix is to quit that conversation and run `codex resume` in the folder where it was started; after a failed install, the failed step and its own remedy stay in view before that advice.
   1. Lem in Codex is 0.4.36, and a Codex conversation is open in `~/shop`.
   2. The developer runs `lem update --yes`, and the update goes to 0.4.37.
   3. The step `codex plugin add lem@lem` runs, and ends done or failed.
   4. The last lines of `lem update` say: if a Codex conversation still open during the update shows "Hook failed" on every turn, quit that conversation, then run `codex resume` in `~/shop`, the folder where it was started.
   - no test: a missing advice reaches no topic of `flow.topics` and no form of a record; the builder's run of the stand-in Mac shows it

2. After an update started from the board has tried to install Lem in Codex again, whether that worked or failed, the Update panel shows the `codex resume` advice below the list of steps and stays open until the developer closes it, and only then does the page reload.
   1. The developer clicks **Update to 0.4.37** on the board.
   2. Each step ends done, the step `codex plugin add lem@lem` among them.
   3. The panel shows the advice with `codex resume` under the steps.
   4. The panel stays open with the advice. After the developer closes the panel, the page reloads.
   - no test: a missing advice reaches no topic of `flow.topics`; the builder's screenshots of the panel show it

3. Neither `lem update` nor the board mentions `codex resume` when the update did not run `codex plugin add lem@lem`, because Lem in Codex was already at the new version, `codex` is not on the `PATH`, or the update stopped before that step.
   - no test: an extra advice reaches no topic of `flow.topics`; the builder's run of the stand-in Mac with no Codex step shows it

4. The advice names `codex resume`, which lists the conversations of the current folder, and `codex resume --last`, which opens the newest one, both as the `--help` of the installed Codex 0.179.0 lists them.
   - no test: loud: the builder compares the words with the output of `codex resume --help`

5. `docs/update.md` tells a developer who sees "Hook failed" and "No such file or directory (os error 2)" at each turn of a Codex conversation after an update why it happens and how to fix it with `codex resume`, no longer says that an open Codex conversation is unharmed, and keeps its parts on task sessions and on Claude Code's `/reload-plugins`.
   - no test: a document; the writer's look at the built guide shows it

6. The change is advice alone: the update runs the same steps in the same order as before, and Lem writes no Codex setting and starts, stops or resumes no session for it.
   - no test: loud: the diff changes no step of `model/update/` and no command that writes a setting

## How it works

The advice rests on the steps of the run, which the update's record (`update.json`) already
holds: the board and the CLI read the same record.

```mermaid
flowchart TD
  A["The update ends"] --> B{"Did the step codex plugin add lem@lem run?"}
  B -->|"yes, done or failed"| C["The end says: end the Codex conversation, then codex resume"]
  B -->|"no, or not planned"| D["The end says nothing of Codex"]
  C --> E["The board's panel keeps the advice until the developer closes it"]
```

## Tasks

1. **The advice in `lem update`.** Criteria 1, 3, 4 and 6. One rule in Python, beside the update's
   record or its runner (`src/lem/app/update/`), reads a run's steps (`record.Run.steps`) and
   gives the advice's lines when the step of Lem in Codex whose command is `codex plugin add
   lem@lem` (`model/update/codex_plan.py`, `CHECKS`' last entry, the step named `CODEX`) ran: its
   state is `done` or `failed`. `src/lem/cli/update/attempt.py` (`outcome_of`, `finished`) says
   those lines at the end of a run on standard error and in its `say`, for a done run and for a
   failed one; `current` and every refusal before the steps say none. The words name `codex resume`
   and `codex resume --last` exactly as `codex resume --help` of 0.179.0 prints them; the builder
   reads that help again. No new key in `update.json`: the rule reads the steps that the record
   holds today, so the release before reads the record as it is. Expected files:
   `src/lem/app/update/` (a new module or `record.py`), `src/lem/cli/update/attempt.py`,
   `src/lem/cli/update/words.py`. Evidence: the stand-in Mac of `tests/unit/cli/update_mac.py`,
   one run with a Codex step and one without, outputs kept in the task directory. Tests after: no
   criterion takes a test (below), and the builder's evidence is a run of the stand-in.
2. **The advice on the board.** Criteria 2 and 3. `src/lem/board/acts/update.py` gives the advice's
   lines of task 1's rule in the state answer (`State`, a new field beside `brewed`), so the
   words live in one place. `tools/board-kit/controllers/update.js` (`show`, `draw`) shows them
   under the steps, and, when they are there, does not reload the page at the end of a done run:
   it keeps the advice in view and reloads once the developer closes the panel. The built
   `skills/lem/assets/vendor/board-app.js` is built again with the command of `[built]` in
   `.lem/settings.toml`. Expected files: those three, and the update panel's style in
   `skills/lem/assets/lem.css` only when the advice needs one. Evidence: a board on a disposable
   Lem home and a port of its own, with `LEM_SERVE=off`, and a record of the stand-in's two runs;
   screenshots of the panel with and without the advice in the task directory's `media/`. Tests
   after: no criterion takes a test.
3. **The documentation task**, for the writer. Criteria 5 and 4. `docs/update.md`: the sentence "Codex
   keeps the plugin it started with" under "A live task at an update" is false for a conversation
   whose plugin folder the update removed (Codex 0.179.0 removes the old plugin folder,
   `codex-rs/plugin-materialization/src/store.rs`, lines 683 to 694, while a running conversation
   keeps the old root); "If a step stops" gets the symptom "Hook failed / No such file or directory
   (os error 2)" at each turn, and the steps: end the conversation, then `codex resume` in its
   folder (`codex resume --last` for the newest); "From the board" says that the page reloads
   after you close the panel when the panel gives this advice. `docs/codex.md` only when its
   plugin part says the same false thing. The `plugin-gone` and `/reload-plugins` text stays.
   Then the built guide (`.venv/bin/zensical build --clean`) is looked at in a browser with a
   disposable home, a disposable profile and `--use-mock-keychain`, at 375, 390 and 430 wide, a
   tablet's width and a desktop's.

## Decisions of the plan

- **The advice rests on the record's steps, with no new key.** It assumes that the step's command
  `codex plugin add lem@lem` and its state in `update.json` say that the reinstall ran; they do
  today (`record.ran_of`, `runner.judged`). A key would take the two-release rule for no fact the
  record lacks.
- **The words are Python's alone; the board's state answer carries them.** It assumes one place
  of the words is cheaper than a copy in the overlay's JavaScript.
- **A step that failed shows the advice too.** It assumes that a failed `codex plugin add` may have
  removed the old folder already; the advice costs a developer nothing then.

## What it will not verify

- A real update of this Mac's Lem: the ask forbids it, and the stand-in Mac runs the steps.
- The first update that shows the advice is one from a release with this change: during an update
  the running `lem update` and the overlay's page are the older release's, so the update to the
  release with this change still ends with no advice.
- A real Codex conversation's hooks after `codex resume`: the ask reports that a restart brought
  them back on 0.4.36 to 0.4.37, and no conversation of this Mac is touched to see it again.
