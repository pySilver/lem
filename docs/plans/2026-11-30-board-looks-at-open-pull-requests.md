# The board looks at GitHub while a pull request is open

careful: yes, because task 2 changes the failure path of the board server's look at GitHub, whose result runs `lem land merged` and writes a task's landed or dropped state ("A task's record is lost or wrong"): a defect there could stop a merge on GitHub from reaching the task's record.

## Acceptance criteria

Size: full, because the board's status bar, the forge duty's record and the server's log each change, and the board must calculate a missed look apart from the duty that looks.

1. With no task in `open`, the board's status bar says "no pull request is open; the board asks GitHub nothing", and shows no age: the last look was at 06:46 for pull request 114, and at 17:38 the line has no "10h 51m ago".
2. While a task is in `open` and its pull request got no look for longer than two look intervals (2 x 180 s), the status bar warns with the pull request's number and the age of the last look. The board calculates the warning from the task records and `forge.json` at each draw, so the warning also shows while the server's duties do not run.
   1. Task moved-base-does-not-starve-a-task moves to `open` with pull request 117 at 15:27.
   2. The last look in `forge.json` is at 06:46, and no look comes after it.
   3. At 15:33 the status bar says "pull request 117 got no look for 6 min".
   4. A look comes at 15:34, and the warning goes.
3. A failed look stays on record: `forge.json` keeps the time and the error text of the last failed look, also after the last pull request closes and after a later look succeeds. A look at 13:00 fails with "gh: authentication required"; pull request 115 closes at 13:09; at 17:38 `forge.json` still holds 13:00 and "gh: authentication required".
4. When `serve.log` passes its size limit (1,000,000 bytes), the server keeps the newest half of the file in place of an empty file: the lines of the last hours before the limit stay readable.

## How it works

The status bar's line about GitHub, drawn from the task records and `forge.json` at each draw of the board, with no part of it from the server's duties:

```mermaid
flowchart TD
  A["The board draws the status bar"] --> D{"A board of example tasks?"}
  D -->|"yes"| E["example tasks: no forge is asked"]
  D -->|"no"| F{"A task in open with a pull request?"}
  F -->|"no"| G{"forge.json reads?"}
  G -->|"yes"| G1["no pull request is open; the board asks GitHub nothing"]
  G -->|"no"| G2["no pull request is open; the board asks GitHub nothing, then the read error, in red"]
  F -->|"yes"| B{"forge.json reads?"}
  B -->|"no"| C["Lem could not read the forge facts, in red"]
  B -->|"yes"| H{"No look for 6 min or more since the later of the last look and the move to open?"}
  H -->|"yes"| I["pull request 117 got no look for 6 min, in red"]
  H -->|"no"| K{"A look in forge.json?"}
  K -->|"yes"| J["the board looked at GitHub 2m 10s ago"]
  K -->|"no"| L["GitHub was not asked yet"]
```

With no pull request open, the line always opens with criterion 1's words, and a `forge.json` that does not read adds its error after them, so the damage stays in sight while criterion 1 holds (question 9 of the plan talk). With a pull request open and no look in `forge.json` yet (no file), the line before the warning's time keeps today's words, "GitHub was not asked yet", since it has no age to say (question 8).

## Tasks

1. **The status bar says when no pull request is open, and warns of a missed look (criteria 1 and 2).** `forge_said` of `src/lem/board/views/frame/status.py` takes the order of the chart above. The open pull requests are counted by one rule that the forge duty and the status bar share: today `numbered` of `src/lem/board/duties/forge.py` holds it (a task in `open` with `landing.pull`); move it to a module both layers may import (import-linter's layers, `docs/plans/2026-11-25-lem-built-again.md`, part 2) and call it from both. The clock of a missed look starts, for each open pull request, at the later of the last look that saw it and the task's move to `open` (`record.task.since` while its status is `open`). `Seen` of `src/lem/app/owner/forge.py` gets a key `looked` beside `head` and `mergeable` (decision 7): `written` of `src/lem/board/duties/forge_look.py` sets it to the look's time for each pull request the look saw, and the `Seen` it keeps for a task whose record does not read (`last_seen`) keeps its old time, so a look that skipped that task does not move its clock. A `Seen` with no `looked` (a 0.4.4 `forge.json`) counts from the file's `looked`, and a task with no `Seen` from its move to `open`. Tests of the form, by the rule of two releases (`AGENTS.md`): a 0.4.4 `forge.json` reads, and a new write keeps every old key; and the case of question 4: 117's record does not read at a look of 118 at 15:33 and reads again at 15:34, and at 15:35 the line warns with 117; at 2 x `LOOK_SECONDS` or more the line is the warning (at, not past: criterion 2's case shows the warning at 15:33 for a move at 15:27, which is 360 s to the second), with `forge_bad` true, each starved pull request's number, and the age of the longest in the board's time form (`clock.length`). The investigator's test of commit `ade941f9` (`tests/unit/board/views/test_frame.py`) holds criterion 1 and must pass unchanged; add the case of criterion 2 beside it, at 15:33 (warning with 117) and after a look at 15:34 (no warning), with no duty run. The pull requests a missed look starves are one function of the shared module (the readable records, the look of `forge.json` with each `Seen` and its time, and the time now), which `forge_said` calls, and the board's version holds its answer: an open page redraws only when the kept board's version moves (`version_of` of `src/lem/board/pages/kept.py`, compared by `Address.seen` of `src/lem/board/pages/address.py` and `pushing` of `src/lem/board/stream.py`), and that version holds no time, so with the duties stopped and the records, the tips and the sessions still, an open tab would keep "the board looked at GitHub 2m 10s ago" past the warning's time. `Tick.kept` of `kept.py` reads `forge.json` (`forge.read`) and puts the starved numbers, at the wall clock (`now` of `src/lem/kernel/clock.py`), into `version_of` beside the live facts; the watch of the boards is a loop of its own (`Observations.turn`, every `TICK_SECONDS`, 1 s), not the duties loop, so the version moves at the next tick of the watch after the warning's time (the length of the steps before it plus `TICK_SECONDS`: `kept_up` of `src/lem/board/turns.py`), also while the duties stop, and the page redraws its status bar. The version moves when the set of starved numbers changes, not each second, so the warning's age stays as drawn until the next change: the line then names the age at its draw. Test: a kept board with task 117 in `open` since 15:27 and `looked` at 06:46 has one version at 15:32:59 and another at 15:33:00, with no file changed. Files: `src/lem/board/views/frame/status.py`, `src/lem/board/duties/forge.py`, `src/lem/app/owner/forge.py`, `src/lem/board/duties/forge_look.py`, `src/lem/board/pages/kept.py`, the module that takes the shared rule, `tests/unit/board/views/test_frame.py`, the test of `kept.py` under `tests/unit/board/`.
2. **`forge.json` keeps the last failed look (criterion 3).** `Look` of `src/lem/app/owner/forge.py` gets two keys beside the old ones: the time of the last failed look and its words. `looked` of `src/lem/board/duties/forge_look.py` writes them into `forge.json` on a failure, with `looked` and `seen` of `current` (the look in memory before the file, as `written` takes them today), and keeps that same look in memory (`duty.kept.look`), so a failed look is no look for criterion 2 and keeps the conflict marks: after a good look whose write failed, the memory holds the newer marks and the file the older, and the failure's write takes the newer. `written` carries them over from the look before it, so a later good look keeps them, and the tick with no open pull request writes nothing. The words are the forge's own (`str(error)` of a fault, the `why` of a refusal), not the board's line of `problem_of`, which stays the board's problem as today. A refusal's `why` holds `gh`'s own words only once the adapter puts them there: today `unanswered` of `src/lem/adapters/forge_gh_shell.py` turns `gh: authentication required` into the `gh-login` refusal, whose `why` ("gh has no login for GitHub in this environment ...") drops them. So that refusal's `why` ends with `gh`'s last line, `last_words(ran)` of the same module, after its own words ("...; gh said: gh: authentication required"), and `forge.json` keeps that `why`, which holds criterion 3's text. Every other reader of that refusal (a landing's `lem land propose`) prints the same `why` with `gh`'s line added. Its test: `gh` with `gh: authentication required` on standard error gives the `gh-login` refusal whose `why` holds that line. An answer of `gh` that does not decode into a pull request (`null` for a number GitHub gives no pull request for, or any other shape) is a failed look too: `packet` of `src/lem/adapters/forge_gh_shell.py` turns its `msgspec.DecodeError` (of which `ValidationError` is a kind) into `Unanswered` with `gh`'s name and the decoder's words, as the port's other answers with no use are (`src/lem/ports/faults.py`), so that `looked` takes it as it takes every other failure; today it passes the handler and ends as the duty's failure in memory only (`seams.failure`). The same holds for each other decode behind `ForgeFacts.pull`: for a merged pull request `Pulls.pull` of `src/lem/adapters/forge_gh_pulls.py` reads its commit history, and `found` and `originals` of `src/lem/adapters/forge_gh_history.py` turn their `msgspec.DecodeError` into `Unanswered` too (decision 6, the gate, after question 3 of the plan talk). The callers of these three get a `Fault` in place of the decoder's error, and a command still ends as a fault with exit 3 (`contained` of `src/lem/cli/lazy.py` makes every other error a `Fault`). A write that fails stays a line in the server's log, as in `written` now, and the look's result for the bookkeeping of `lem land merged` does not change. The warning of task 1 names the last failed look in its hover (its clock time and its words) when it is newer than the last good look. Tests: the case of criterion 3 at the duty's level (`tests/unit/board/duties/`), a `null` answer of `gh` to the pull request and one to its commit history (`found`) that each become `Unanswered` and are kept as a failed look, a 0.4.4 `forge.json` with no new key that still reads, and a new write in which each old key stays (the rule of two releases, `AGENTS.md`). Files: `src/lem/app/owner/forge.py`, `src/lem/adapters/forge_gh_shell.py`, `src/lem/adapters/forge_gh_history.py`, `src/lem/board/duties/forge_look.py`, `src/lem/board/views/looked.py`, `src/lem/board/views/world.py`, `src/lem/board/views/frame/status.py`, their tests.
3. **`serve.log` keeps its newest half at its limit (criterion 4).** `trimmed` of `src/lem/board/start.py` runs where it runs now, before a start writes its line. Past `LOG_CAP` it keeps the newest half of the file as it is then (the last `size // 2` bytes, `size` being the file's size at the trim, which a long run of the server can take far past `LOG_CAP`), from the first line start in them, so no line is cut in two, and writes them in place of the file. A file still past `LOG_CAP` after the cut is halved again at the next start. Test: a log of 3,000,000 bytes keeps its last line and its newest 1,500,000 bytes less the part of the first line, and starts with a whole line. Files: `src/lem/board/start.py`, its test under `tests/unit/board/`.

## Decisions

- The clock of a missed look starts at the later of the last look that saw that pull request and the task's move to `open`. Criterion 2's case shows the move: 15:27 to 15:33 is 6 minutes, and 06:46 to 15:33 would be 8 hours. The look is the one that saw that pull request, not the workspace's last look, since a look that skipped a task whose record did not read moves the workspace's time and not that task's (decision 7, the gate, after question 4 of the plan talk).
- The age takes the board's one time form, `clock.length`, as every age on the board does. The case's "6 min" is that age in words; the test checks the number 117 and the six minutes.
- The duty and the status bar count open pull requests by one rule, so they cannot disagree on whether a pull request is open.
- The kept board's version holds the starved pull requests' numbers (question 1 of the plan talk). It prevents an open tab that never shows the warning; the input is a tab left open while the duties stop and nothing else moves, the case of 2026-11-30, when the owner read an open board; without it criterion 2's case fails on an open tab. It sits on existing code, a page that redraws only when its version moves (`version_of`, `Address.seen`, `pushing`), and reaches one token of the version and one read of `forge.json` a tick.
- With more than one starved pull request, one line names each number with the age of the longest. The case has one; one line keeps the bar short.
- The failure's words are the forge's own, since criterion 3's example keeps "gh: authentication required", which `problem_of` would rewrite.
- A failed look does not change `looked` of `forge.json`: the warning then shows looks that fail, and its hover says why.
- The trim stays at the server's start, where `serve.log` is cut today. A trim while the server runs is a change the criterion does not ask for.
- The defect of `outside.md` (`seams.noted` writes a problem that holds to the log at each tick) is the polish pass's.

## What it will not verify

- The cause of the missed looks of 2026-11-30: no new fact exists, and the task's ask leaves it out.
- A server whose duties loop hangs, as a live run: the unit cases draw the status bar from the records and `forge.json` with no duty, which is the property criterion 2 needs.

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.2 Sol at high effort (its pane's status line), the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. Another family than the defender's.
- The defender: Claude Code, Opus 5.5 at high effort (its pane's status line).

The talk had 7 turns, inside its bound of 4 x 9 + 2. Its turns are in the task's `talk-turns.md`.

The list, as the reviewer numbered it:

1. **An open tab does not redraw when only the clock moves.** Settled, a repair: the kept board's version holds the starved pull requests' numbers (task 1, and a line of "Decisions"). The reviewer held the repair's first words, "within a second", against `kept_up` of `src/lem/board/turns.py`, which waits a whole interval after a slow step; the defender's refutation: the bound is the next tick of the watch, the bound of every change on the board (`TICK_SECONDS` of `src/lem/board/pages/observations.py`), and criterion 2 is at the grain of a minute. Closed; task 1 now says "at the next tick of the watch", the words of that refutation. Settled by the two, not checked by the review.
2. **A failed look could write the older conflict marks of the file.** Settled, a repair: a failed look takes `looked` and `seen` of `current`, the look in memory before the file, and keeps that look in memory (task 2). Settled by the two, not checked by the review.
3. **An answer of `gh` that does not decode passes the look's handler.** A design choice. The repair turned a `msgspec.DecodeError` of `packet` (`src/lem/adapters/forge_gh_shell.py`) into `Unanswered` (task 2); the reviewer held that `Pulls.pull` of `src/lem/adapters/forge_gh_pulls.py` also decodes the commit history of a merged pull request (`found` and `originals` of `src/lem/adapters/forge_gh_history.py`) with no such turn, and the defender had no refutation. The plan's side: `packet` only, the one decode of every look. The other side: each decode behind `ForgeFacts.pull` turns its `msgspec.DecodeError` into `Unanswered`. The ladder took the other side: decision 6, by the gate, checkable by criterion 3 and the port's contract; task 2 now says so.
4. **A look that skipped an unread record moves the workspace's look time for it too.** A design choice. With 117's record unread, a look of 118 at 15:33; 117's record reads again at 15:34; a draw then counts 117's clock from 15:33, and the warning comes up to one interval late. The defender's side, with its cite: Lem writes each record whole (`write_whole` of `src/lem/kernel/files.py`), so an unread record comes from outside Lem, and until its restore the status bar shows it in red (`survey.warnings`); the fix, a look time for each pull request in `forge.json` (a new key of `Seen`, two releases), was priced as not worth that input. The reviewer's side: the gap stays with the duties active (`due` puts the next look at 15:36 or later), and `test_a_damaged_task_keeps_its_facts_and_stops_no_other_pull_requests_look` of `tests/unit/board/duties/test_forge.py` covers such a look. The ladder took the reviewer's side: decision 7, by the gate, checkable by the rule of criterion 2 (the judge first said cheap, and changed to checkable when asked about that rule); task 1 now keeps a look time in each `Seen`.
5. **The `gh-login` refusal drops `gh`'s words.** Settled, a repair: that refusal's `why` ends with `gh`'s last line (`last_words`), and `forge.json` keeps that `why` (task 2). Settled by the two, not checked by the review.
6. **The warning came one second late for criterion 2's case.** Settled, a repair: the warning is at two intervals or more (task 1 and the chart). Settled by the two, not checked by the review.
7. **The trim kept half of the limit, not the newest half of the file.** Settled, a repair: it keeps `size // 2` of the file as it is at the trim (task 3). Settled by the two, not checked by the review.
8. **The chart had no line for an open pull request before the first look.** Settled, a repair: "GitHub was not asked yet", today's words (the chart). Settled by the two, not checked by the review.
9. **A `forge.json` that does not read hid criterion 1's line.** Settled, a repair: with no pull request open the line opens with criterion 1's words, and the read error follows them in red (the chart). Settled by the two, not checked by the review.

The mechanisms a repair added:

- The starved numbers in the kept board's version (question 1): a layer over existing code, a page that redraws only when its version moves (`version_of`, `Address.seen`, `pushing`); the reviewer's word: "closed, layer over the existing redraw decision".
- `Unanswered` for a `gh` answer that does not decode (question 3): at the cause, the port's contract for an answer with no use (`src/lem/ports/faults.py`); the reviewer's word: "holds, at the cause", for its reach only.

Raised, not argued:

- `guard.writable` of `src/lem/store/guard.py`, called in `written` of `src/lem/board/duties/forge_look.py` before the write's handler, raises when the state folder's `.gitignore` cannot be written, and that skips `observed` after a good look; task 2 says a write that fails stays a line of the log.

Refused as unpriced: none. The look time for each pull request (question 4) was priced by the defender as not worth it; the ladder took it (decision 7).

What changed in the plan:

- Task 1: the warning at two intervals or more (6); the chart's order and its words before a first look and for a `forge.json` that does not read (8, 9); the starved numbers in the board's version, with their test and `kept.py` among the files (1).
- Task 2: a failed look writes from `current` (2); `packet` turns a decode error into `Unanswered`, with its test and the adapter among the files (3); the `gh-login` refusal keeps `gh`'s last line (5).
- Task 3: the trim keeps the newest half of the file as it is (7).
- "Decisions": the line of the starved numbers in the version (1).
- After the talk, by the ladder: task 2 turns each decode behind `ForgeFacts.pull` into `Unanswered`, with `forge_gh_history.py` among its files (decision 6, question 3); task 1 keeps a look time in each `Seen` and starts each clock from it, with the form's tests and `forge.py` and `forge_look.py` among its files, and the clock's line of "Decisions" says so (decision 7, question 4).
