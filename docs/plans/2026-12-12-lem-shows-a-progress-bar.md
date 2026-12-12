# A review round shows revmux's progress bar on the task's row

careful: yes, because the change reaches the topic "A pull request says green when it should not: a check failed, a review found a must-fix": the new command decides whether a review round found something, found nothing or failed, and a round it misreads as "no findings" gives a green pull request with no review (the obstacle O4 of `cards.md`; the owner's "not careful" came before the pick of this way, `handoff.md`).

## Acceptance criteria

Size: full, because a review round moves from a background command into an overlay of the task's session, and the way Lem reads the round's end changes with it.

1. While a review round of a task runs, the task's row in agterm's sidebar shows revmux's own progress bar: the round `01-initial` of the task `gift-note` pulses at its start, then shows 16%, then 50%, as its agents end.
2. Once a round ended, the task's row shows no bar of it: after `01-initial` of `gift-note` ends, the row of `gift-note` shows its mark and no bar.
3. The round runs in an overlay of the task's own session that stays hidden and takes no focus, and the owner can open it while the round runs and read revmux's log lines as they come: he opens the overlay of `gift-note` during `01-initial` and reads its lines, and he never sees it open by itself.
4. A round's result reads the same as before this change, whatever revmux says:
   1. revmux ends `01-initial` of `gift-note` with findings: the review reads them from the output file, as before, and the row shows `completed`.
   2. revmux ends `02-fix` with no findings: the review goes on, as before.
   3. revmux fails, or is not found: the review sees a failed round, as before, and the row shows `blocked`.
5. A round comes back to its review whatever its length: a round of `gift-note` that runs 25 minutes ends with its result read, and no time limit of the agent that started it stops it.
6. When agterm does not open the overlay, the round runs as before this change, in the background with no bar, and its review file says why in one line: the owner has a page open over the session `gift-note`, so `01-initial` runs with no bar, and `review-1.md` says "the row showed no bar: agterm did not open the round's overlay" with agterm's words.

## How it works

```mermaid
flowchart TD
  A["A review round of the task starts"] --> B{"agterm opens a hidden overlay on the task's session?"}
  B -->|"yes"| C["revmux runs in the overlay, and its bar shows on the row"]
  B -->|"no"| D["revmux runs in the background as before, with no bar"]
  D --> E["The review file says why no bar showed"]
  C --> F["The round ends, and the bar goes"]
  E --> G["The review reads the round's result as before"]
  F --> G
```

The round's end, as the new command reads it in the overlay's way:

```mermaid
flowchart TD
  A["The runner runs revmux in the hidden overlay"] --> B{"The exit file is there?"}
  B -->|"yes, revmux said 0 or 1"| C["The round ran: the review reads the output file"]
  B -->|"yes, revmux said another exit"| D["A failed round"]
  B -->|"not yet"| E{"The runner still holds its lock?"}
  E -->|"yes"| A
  E -->|"no"| F{"The exit file is there now?"}
  F -->|"yes"| B
  F -->|"no"| D
```

One run, with the names of the criteria:

1. The landing of `gift-note` comes to its review. The review agent routes a round, `01-initial`, profile `focused`.
2. It runs, in the background, `agst lem land round gift-note --run 01-initial --profile focused --workdir WORKTREE --tasks-dir TASK_DIR/reviews --output OUTPUT --log LOG` (the `agst` only when `agst` is on the `PATH`, as today).
3. `lem land round` reads agterm's tree: the session `gift-note` shows no overlay and no other Mac presents it.
4. It opens an overlay on the session that runs the round's runner, `lem land round --here` with the same words: the runner runs revmux, with its standard output into `OUTPUT`, its standard error into `LOG` and onto the overlay's screen, and writes the round's end into `OUTPUT.exit` once revmux ended. It hides the overlay at once.
5. revmux has a terminal now, so its bar goes to the row: it pulses, then 16%, then 50%.
6. The owner opens the overlay (`agtermctl session overlay show`, or agterm's own key) and reads revmux's log lines.
7. revmux exits 1 (findings). The runner writes `{"revmux": 1}` into `OUTPUT.exit`, and the overlay closes with its program; the bar goes.
8. `lem land round` reads `1` and exits 0 with its result `{"ran": "overlay", "exit": 1, "failed": false}`. `agst` marks the row `completed`. The review reads `OUTPUT` as today.

One failure: in step 3 the session shows the owner's page, or agterm refuses the open. `lem land round` runs revmux itself, as today's line, with no terminal and no bar, and its result names `no_bar`: "the row showed no bar: agterm did not open the round's overlay: AGTERM'S WORDS". The review agent copies that line into `review-N.md`.

## How it holds the load

Each task runs one round at a time (`prompts/review.md`, step 4), so each task's session holds at most one round's overlay. The command looks at one file and, while that file is not there, one lock every 5 seconds (a guess), and calls `agtermctl` only to open and hide the overlay. Several tasks in their landings each have their own overlay and their own command; nothing grows with the count of tasks beyond one such look for each.

## Tasks

1. **The terminal port runs a program in a hidden overlay** (criteria 1, 3, 6). Tests after: the shape of agterm's answers, which the builder probes first, decides what a test can stand in for.
   - First a probe, on this Mac's agterm 0.46.1, in a throwaway session as `probe-bar.md` of the task directory did, written to `probe-overlay.md` in the task directory: what `agtermctl session overlay open COMMAND --target ID` prints and exits with, what it says when the session already shows a page in its overlay, how agterm runs COMMAND (through a shell or as its words, so how a path with a space is quoted), the names (never the values) of the environment variables a program in the overlay has, set against those of a review agent's shell in a task's session, with `command -v revmux claude codex` in each (question 4 of the plan talk), and which keys of `agtermctl tree --json` show a session's terminal overlay (shown and hidden). Close every session and overlay the probe opened.
   - A port of the terminal (beside `TerminalPages` in `src/lem/ports/terminal_pages.py`, or a protocol of its own under `src/lem/ports/`, as the layers of `pyproject.toml` allow) with one act: open a program hidden in a session's overlay. It gives one of three outcomes, and keeps them apart (question 2 of the plan talk): `refused`, with words, when nothing started (Lem's own refusal before the call, or `agtermctl session overlay open` that exited other than 0 with agterm's words); `unanswered`, with words, when the open may have started the program (no answer in `agterm_ctl.TIMEOUT`, or an answer it cannot read); and `opened`. After an open, the hide's own failure is part of the outcome (`shown`, with agterm's words), never a reason to close the overlay or to start the program again. The port does not say whether the program still runs: agterm names a session's terminal overlay by its session or pane, never by an id of the program (`agtermctl session overlay result --help`, agterm 0.46.1), so a later program in that overlay would pass for the round (question 6 of the plan talk). Its adapter on agterm, beside `src/lem/adapters/agterm_pages.py`, through `src/lem/adapters/agterm_ctl.py`: `session overlay open COMMAND --cwd CWD --target ID` with no `--follow` and no `--block`, then `session overlay hide --target ID`. Before the open it refuses with words of its own when the session shows any overlay (a page, a program, a pane's overlay: agterm's `overlay hide` acts on all of them, the grilling's first obstacle) or when another Mac presents it (`AgtermPages.presented`, the obstacle O5a). `src/lem/adapters/terminal_agterm.py` wires it.
2. **`lem land round` runs one review round, in the overlay or as before** (criteria 1 to 6). Tests after: the overlay's answers come from task 1's port, which the tests stand in for.
   - A new verb of `lem land` (`src/lem/cli/land/verbs.py`, a leaf `src/lem/cli/land/round.py`, its work in `src/lem/app/landing/`): `lem land round SLUG --run RUN (--profile PROFILE | --lenses LENSES) --workdir WORKTREE --tasks-dir TASKS_DIR --output OUTPUT --log LOG`, exactly one of `--profile` and `--lenses` (the two ways a round is routed, `review-tool.md`). It takes no words for revmux to pass on: it builds revmux's arguments itself, `--task SLUG --run RUN --profile PROFILE` (or `--lenses LENSES`) `--workdir WORKTREE --tasks-dir TASKS_DIR --no-tui`, so the round it reads is the round it ran, named once (question 7 of the plan talk). It runs in the folder it starts in (the main checkout, as the round does today) and targets the session in `AGTERM_SESSION_ID` of its environment, the task's session (`scout.md`, part 2).
   - It finds `revmux` on its own `PATH` first. Not found: a failed round with exit 127, with no overlay and no run (criterion 4, case 3).
   - The round's runner, one function of the app that both ways run: it opens `OUTPUT` and `LOG` for writing itself, starts revmux by its absolute path with its standard output into `OUTPUT` and its standard error read line by line into `LOG` (and, in the overlay, onto the overlay's terminal too), waits for it, and only then writes the round's end into `OUTPUT.exit` as a msgspec record, whole at once (a temporary file, then a rename): `{"revmux": N}` with revmux's own exit, after revmux ran, or `{"failed": WORDS}` when a file could not be opened or revmux could not start (no exit of revmux then exists, so none is written). No shell stands between the runner and revmux, so no redirection's status can pass for revmux's (question 3 of the plan talk). revmux keeps its controlling terminal through the runner, which is the overlay's own program: revmux sends its bar to `/dev/tty` under `--no-tui` (umputun/revmux#72).
   - The overlay's way: the program is the runner, `LEM --here` and the command's own words, where `LEM` is the absolute path of the `lem` that runs the command (the hidden option `--here` says "run the round here, in this terminal, and write `OUTPUT.exit`"). The command passes its own `PATH` to the runner (the hidden option `--path`), and the runner starts revmux with that `PATH`, so revmux's agents (`claude`, `codex`) resolve in the overlay as in the review agent's shell (question 4 of the plan talk). No other variable is copied: a value passed on a command line shows in the process list. When task 1's probe finds another variable that the review shell has, the overlay lacks and revmux's agents need, the builder stops and says so in its report, and the lead decides. The command removes an old `OUTPUT.exit` and `OUTPUT.run` before the open. The runner, as its first act, takes an exclusive lock (`fcntl.flock`) on a new file beside `OUTPUT` and then renames it to `OUTPUT.run`, so that `OUTPUT.run` is never there unlocked while the runner lives; it holds the lock for its whole life, and the system lets it go when the runner's process ends, in any way. An open that is `opened` or `unanswered` takes this way, never the way as before, so a round is never started twice (question 2 of the plan talk). The command first waits for `OUTPUT.run` at most 30 seconds (a guess, `agterm_ctl.TIMEOUT` once more): no file then is a failed round, "the round's runner did not start in the overlay", with agterm's words of an `unanswered` open. The command then waits: every 5 seconds (a guess) it looks for `OUTPUT.exit`, and while that file is not there, whether the lock on `OUTPUT.run` is still held (a lock it can take, it lets go at once). The runner writes `OUTPUT.exit` before it ends, so when the command finds the lock free it looks for `OUTPUT.exit` once more, after that read of the lock, and only no file then is the runner gone with no end (question 5 of the plan talk). The runner gone with no `OUTPUT.exit` is a failed round, never a round with no findings (the obstacle O4a). agterm is not read for the round's run at all: the exit that agterm reports for the overlay, or a program the owner opens later in that overlay, never stands in for the runner (question 6 of the plan talk).
   - A hide that failed (`shown`): the round goes on in the overlay, which the owner then sees, and the result carries `shown`, the line `the round's overlay stayed shown: agterm did not hide it: WORDS`.
   - The way as before, only when task 1's open is `refused`: the command runs the runner itself, in its own process with no terminal (revmux's standard error into `LOG` only), and reads the record the runner wrote. Its result carries `no_bar`, the line `the row showed no bar: agterm did not open the round's overlay: WORDS` (criterion 6).
   - The end, either way, read from the runner's record only: `revmux` 0 or 1 is a round that ran (revmux exits 1 when a round reports findings, `review-tool.md`): the command exits 0 with its result `ran` (`overlay` or `background`), `exit`, `failed: false`, `no_bar` and `shown` when they are set, and the paths of `OUTPUT` and `LOG`. Any other exit of revmux, a record `failed`, 127, and a runner gone with no exit file, are a failed round: a refusal with the code `round-failed`, exit 1, whose `why` names the exit (or "the round's runner ended before it wrote the round's end") and the last lines of `LOG`. Its envelope keeps the result beside the refusal, `failed: true` with `ran`, `exit`, `no_bar`, `shown` and the paths, as `lem doctor` keeps its rows beside its refusal (`src/lem/cli/doctor/command.py`, `refused`): `output.refused` prints no result (`src/lem/cli/output.py`), and a round that failed with no bar must still give `review-N.md` its line (question 8 of the plan talk). So `agst` around it marks the row `completed` or `blocked` as today's line does (criterion 4).
   - The command has no time limit of its own and runs until revmux ends: the review agent starts it in the background (criterion 5).
   - Its `--help` and each string it prints for a person say "the owner".
3. **`lem doctor` asks for revmux 0.5.0 or later** (criterion 1, the obstacle O3a). `src/lem/cli/doctor/tool_words.py` and `src/lem/cli/doctor/tools.py`: the row of revmux reads the version that `revmux --version` prints (`revmux v0.5.0-2496893-20261211T200604` on this Mac, 2026-12-12) and is not found with a fix that names the update (`brew upgrade --cask revmux` by its cask name) when it is older than 0.5.0, the first release that sends the bar (umputun/revmux#72). Tests after.
4. **The review agent runs its round through `lem land round`** (criteria 1 to 6). `skills/lem/harness/claude-code/review-tool.md`: the round's line becomes `agst lem land round SLUG --run RUN --profile PROFILE --workdir WORKTREE --tasks-dir TASK_DIR/reviews --output OUTPUT --log LOG` (`--lenses a,b` in the place of `--profile` for a set of lenses), run with `run-in-background` as today, and the plain `lem land round ...` with no `agst` when `agst` is not on the `PATH`, with today's line in `review-N.md` for it. The part says what the command does (the hidden overlay, revmux's bar on the row, the log lines when the owner opens it, the exit file), how its result reads (exit 0 with `exit` 0 or 1 is a round that ran, and the findings are in `OUTPUT`; exit 1 with `round-failed` is a failed round), and that a result with `no_bar` or `shown` puts that line, word for word, into `review-N.md`, on exit 0 and on exit 1 alike (the result is beside the refusal then). It keeps the 92-of-92 measurement of background rounds and the reason a round never runs in the foreground. The `revmux` exit rule (`|| test $? -eq 1`) leaves the line: the command holds it. `skills/lem/harness/claude-code.md` (`run-in-background`) names `lem land round` among the background commands. `skills/lem/stages/init.md` (lines 235 to 245, the permission rules of onboarding, the obstacle O7): the overlay's calls of `agtermctl` run inside the `lem` process, so they need no rule of their own; the plain line is `Bash(lem *)`'s. The line with `agst` before it starts with `agst`, which no rule of that list covers, as today's `agst sh -c ...` line is not covered either (question 9 of the plan talk). The list gets `Bash(agst lem land round *)`, which covers the round's line and nothing else that `agst` may run; the builder changes no other line of that text, except where it names the round's old line. Tests: none; a text for agents.
5. **The documents** (no criterion). The writer's task. `docs/install.md`: revmux 0.5.0 or later, and why (the bar on the task's row). Any page of `docs/` that says how a review round runs or what the task's row shows during the landing, which the writer's search finds. The pages of `docs/` that change are looked at on the built site at the widths `AGENTS.md` names.

## Plan talk

Who argued the plan: the reviewer, Codex `gpt-6.3-astra` at `high` (its pane's status line: "GPT 6.3 Astra high"), the seat `codex/gpt-6.3-astra:high` of `.lem/settings.toml`, the only one that sat; the defender, Claude Code, Opus 5.5 at `high` (its pane's status line). Two model families. Six turns (`talk-turns.md` in the task directory), against a bound of 38.

The reviewer's say-back agreed with the approved criteria and with the code of `review-tool.md` and `prompts/review.md`, so the talk has no question 1. The list, as the reviewer gave it:

2. **Open and hide as one act** (tasks 1 and 2): an open that timed out may have started revmux, and the way as before would start it a second time. Repaired in `3a474c8ad`: three outcomes of the open (`refused`, `unanswered`, `opened`), the way as before only on `refused`, a start bound of 30 s, and `shown` for a hide that failed. It held: a launch that agterm puts off while the display sleeps (agterm's `retryCreationAfterWake`, read in its source at 01489b93, untested on 0.46.1) may start the runner after the bound, when the review has run the round again under its name, and the two runners then cut each other's `OUTPUT` and `LOG`. The defender had no refutation with a cite. **A design choice**, for `stages/plan.md`, step 5: the decision it logs is in "The decisions of the plan".
3. **A redirection's failure reads as revmux's exit 1** (task 2). Repaired in `aa8e9e816` (root: the decision "the program is `/bin/sh -c LINE`", the planner's choice only): one runner in Python, which writes the round's end only after revmux ran. The reviewer closed the cause, and held on the new text: "`LEM --here` and the command's own words" puts `--here` before the verb, where Click refuses it, while step 4 of "One run" puts it after `land round`. Refuted (the option is the verb's, and the wrong order fails loudly), which held: **a design choice**, for `stages/plan.md`, step 5.
4. **The overlay's PATH** (task 2): settled, repaired in `7a205b927` (the runner starts revmux with the review shell's `PATH`; the probe sets the overlay's variable names against the review shell's). Settled by the two, not checked by the review.
5. **The exit file's last look** (task 2): settled, repaired in `4196ef3e9` (a free lock, then one more look for `OUTPUT.exit`). Settled by the two, not checked by the review.
6. **A later program in the overlay passes for the round** (tasks 1 and 2): settled, repaired in `7ebe9be2b` (root: the decision "agterm's word on the overlay is only whether it still runs", the planner's choice only; the runner's lock on `OUTPUT.run` replaces it). Settled by the two, not checked by the review.
7. **The round named twice, and any words passed on to revmux** (tasks 2 and 4): settled, repaired in `5486c3bb1` (the command builds revmux's arguments from its own options). Settled by the two, not checked by the review.
8. **`no_bar` lost on a failed round** (tasks 2 and 4): settled, repaired in `1acf36cfc` (the result beside the refusal, as `lem doctor` keeps its rows). Settled by the two, not checked by the review.
9. **No rule covers the line with `agst`** (task 4): settled, repaired in `3fc172659` (`Bash(agst lem land round *)` in the onboarding's offer, and the plan's claim on O7a corrected). Settled by the two, not checked by the review.
10. **No proof that the owner reads fresh log lines** (what it will not verify): settled, repaired in `5219c4589` (two reads of the shown overlay's screen with new lines of `LOG`). Settled by the two, not checked by the review.

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- the runner in Python (question 3): at the cause, the changed decision "the program is `/bin/sh -c LINE`".
- the lock on `OUTPUT.run` (question 6): at the cause, the changed decision on how the round's run is read.
- the second look for `OUTPUT.exit` (question 5): on the decision of question 6, closed with it.
- `--path` for the runner (question 4): a layer over the owner's pick of the overlay (`directions.md`), which stays.
- the result beside the refusal (question 8): a layer over the refusal with exit 1 that `agst` reads (`review-tool.md`), which stays.
- `Bash(agst lem land round *)` (question 9): a layer over the `agst` wrapper of `review-tool.md`, which stays.
- the three outcomes of the open, the start bound of 30 s and `shown` (question 2): a layer over the owner's pick of the overlay and criterion 6; the question is a design choice.

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan, by task: task 1 lost the act "whether the overlay's program still runs", and its open gives three outcomes; its probe also reads how agterm runs a command and the overlay's environment (questions 2, 4, 6). Task 2 has the runner, its lock, its record in `OUTPUT.exit`, its `PATH`, its own revmux arguments, the start bound and `shown`, and keeps its result on a refusal (questions 2 to 8). Task 4 has the new line, copies `no_bar` and `shown` on both exits, and adds one rule to the onboarding's offer (questions 7 to 9). "What it will not verify" has the proof of criterion 3 (question 10). The second chart and "One run" follow tasks 2 and 3.

## The decisions of the plan

- **The command reads the target session from `AGTERM_SESSION_ID`**, not from Lem's record of the task's sessions. It rests on the scout's read of the review agent's shell (`scout.md`, part 2) and on `agst`, which marks the same session the same way.
- **The exit file is the round's end, and the runner's lock on `OUTPUT.run` is whether it still runs; agterm is not read for the round's run.** The exit file rests on the obstacle O4a, which the owner kept with his Approve. The lock replaces a look at agterm's overlay (question 6 of the plan talk): agterm names a terminal overlay by its session, so a program the owner opens there after the round would pass for it, and the wait would not end.
- **The command refuses the overlay when the session shows any overlay at all**, not only a page: agterm's `overlay hide` hides every overlay of a session (`agtermctl session overlay hide --help`, agterm 0.46.1), so a round would hide a page or a pane's overlay of the owner.
- **One runner in Python runs revmux in both ways, and writes the round's end only after revmux ran** (question 3 of the plan talk): a shell line's redirection that fails gives a status of 1 with no revmux run (`/bin/sh -c 'true > /dev/null/not-a-directory; echo "$?"'` prints 1), which would read as a round with findings.
- **A failed round is a refusal of the command (exit 1)**, so that `agst` marks it `blocked` as today's `|| test $? -eq 1` does.
- **The look every 5 seconds is a guess**; a round runs for minutes (the longest of 92, 25.3 minutes, `review-tool.md`).

## What it will not verify

- The drawn bar in the sidebar: the checks read agterm's tree (`progress` with `pane: overlay`, `probe-bar.md`), not the pixels. The review takes one live round of `lem land round` as the proof of criteria 1 to 3: for criteria 1 and 2, the tree's `progress` of the session during the round and after it; for criterion 3, the tree's `hiddenOverlays` and its selected session, unchanged by the open, then the owner's act done once by the review (`agtermctl session overlay show`), two reads of the shown overlay's screen (`agtermctl session overlay text --target ID`, agterm 0.46.1) at least 10 seconds apart, the second with lines of `LOG` that the first did not hold, and `agtermctl session overlay hide` after them (question 10 of the plan talk). A screen read, not a picture: `take-screenshot` has no way checked for a terminal.
- The overlay's flash at its open on a session that is on screen (the obstacle O1a): the owner took it.
- revmux's own bar: its percent (16%, 50%) is revmux's, which this change only lets through.
