# A task in its landing goes on by itself, and its session wakes only for a step it can take

careful: yes, because the server decides which step of an open landing its session may take and holds a wake back otherwise, which reaches "The landing lets through a change that should not land" (a wake held back wrongly leaves a task sitting, one let through brings a session to a step on a tip or base the checks did not pass) and "A change bends a ruling of the owner" (the server's ruling in `docs/rulings/rulings.md`, and the no-wake rule of `src/lem/model/owner/stalled.py` that criterion 4 changes); the wake acts in the task folder reach "A task's record is lost or wrong".

## Acceptance criteria

Size: full, because the board's server gets a test before each wake of a landing task, an `open` task gets a wake it does not get today, and the landing's stage texts change how a session waits and answers.

1. The server wakes a task's session once for one step, one tip and one base, and only when that step is the session's and free to run: no hold on the task, and no job of the task running. Task `export-notes` is `open` on tip `t1` with the owner's approval standing, the base moves from `a1` to `b2`, and no recheck runs: the session gets one wake that a recheck is due (the line `lem: export-notes refused`, Lem's line for a merge that waits on a step of the session's, here the recheck on the new base); the next look 20 seconds later, and a look after a restart of the server, at the same tip `t1` and base `b2`, send nothing more.
2. The server sends no wake while the task is on hold, while a job of the task still runs (its checks, its recheck, or a builder that repairs a gap the merge read found on that tip), or while the next step is the server's own (a merge it runs, a cleanup) or the owner's (his merge, his answer).
   1. Task `export-notes` has a gap repair working on tip `c3`.
   2. The base moves from `b2` to `d4`.
   3. The server sends no wake to its session while that repair works on `c3`.
   4. After the repair ends, with no hold and nothing else running, the server wakes the session once for tip `c3` and base `d4`.
3. A failed job and a decision that waits still wake the session, once each, as today. A red recheck of `export-notes` or a conflicting pull request wakes the session once, even when some other step is waiting at the same time.
4. An `open` task whose next step is its session's and free to run gets one wake from the server for that step, tip and base when no turn of its session runs, so that it does not only sit in "Waits for you"; when the step still has not moved 45 minutes later, its row in "Waits for you" shows as it does today. After a merge of another task, an `open` task with no conflict and no step of its session's still gets no wake.
5. The recheck of an approved tip on a moved base stays the session's step, as today: the session rebases the task's branch on the new base (for a feature, it merges its base), runs the checks, and its proposal step then pushes the branch to its pull request, as the landing does now. The server never rebases and never runs checks; before its wake it only tests that no recheck and no gap repair of that tip runs.
6. When a wake reaches the session after its step already started, the session reads the task's record once, finds the step running, says nothing to the owner and ends its turn. In the source, the recheck of pull request 297 started 23 seconds after the server sent its wake and about 44 seconds before the session read it; under this rule that turn is one read.
7. While a landing task waits, no stage text of the landing asks its session for a timer or a repeated look, so the owner has no timer line to type: the session waits for the end of the background command it started and for the server's wake. The line `run lem land checks SLUG --status at each of your turns` of `skills/lem/stages/land.md` goes, and no text sends the session to `CronCreate`, `/loop` or another timer.
8. When the owner asks where a landing task stands, the session answers from the record alone, with no fetch of origin, no git and no call to GitHub, in plain words: the task's state, whether anything blocks it, what comes next and who takes it (the session, the server or the owner), and how long ago the server last looked. The owner types "where is export-notes?" and reads, for example: "export-notes waits to merge and nothing blocks it; its session runs the checks again on base `d4`, the newest base on record; Lem looked 2 minutes ago (20:41 UTC); nothing is needed from you."
9. A wake record that this release writes in the task's folder under `.lem/state/`, which git does not track, reads in the release before (0.4.31), and one that 0.4.31 wrote reads in this release, so the once-per-step-tip-and-base rule of criterion 1 holds across an update of Lem. A wake that 0.4.31 sent for `export-notes` on tip `c3` and base `d4` is not sent again by this release.

## How it works

The merge duty of the server looks at each `open` task every 20 seconds. Before it sends the wake of a task's own step, it asks one rule, the rule the board already reads for "who takes the due step" (`src/lem/model/owner/due.py` with `src/lem/model/landing/taker.py`), and then whether the step is free.

```mermaid
flowchart TD
  A["The server looks at an open task"] --> B{"The forge calls it conflicting?"}
  B -->|"yes"| X["The conflict wake, as today"]
  B -->|"no"| D{"Its due step is its session's, and no rest?"}
  D -->|"no, the server's, the owner's or a wait"| N["No wake"]
  D -->|"yes"| E{"A hold, a refusal of its tip the conflict duty wakes, a builder of the task at work, or this server's merge of it?"}
  E -->|"yes"| N
  E -->|"no"| R{"A read of the merge agent, while the base is about to move?"}
  R -->|"yes"| N
  R -->|"no"| C{"Woken already for this tip and base?"}
  C -->|"yes"| N
  C -->|"no"| T{"A turn of its session runs now?"}
  T -->|"yes"| N
  T -->|"no, or the signs do not read"| W["One wake: lem: SLUG refused"]
```

Today, task `export-notes` with a gap repair:

1. The merge agent's read of tip `c3` names a gap, and the session starts its gap builder.
2. Another task merges, and the base moves from `b2` to `d4`.
3. `merge_wakes.gaps` sees the gap kept through the move and wakes the session.
4. The session reads, finds its builder at work, and ends its turn: a turn for nothing.

After:

1. The same gap builder works on `c3`; the base moves to `d4`.
2. The due step is the gap's `wait`, a rest: nobody takes it, and the server sends nothing.
3. The builder ends. When the record then gives the session a step on `c3` and `d4`, and no turn of the session runs, the server sends one wake, and never a second one for `c3` and `d4`.

## How it holds the load

Four to five open landing tasks in one repository, one look every 20 seconds. The rule of the due step reads the record and the basis the merge duty already has for its tick (`merge_look.bases_of`, read once for every open task), so it adds no fetch and no call to GitHub. The once-per-tip-and-base test reads the session acts on disk, as `wakes.for_base` does today. The read of the session's turn (agterm's tree and the task's transcript, as `lem session list` reads them) runs only for a task whose wake is owed and not yet on record, so a quiet tick with nothing owed reads no transcript.

## Tasks

1. **The server's one test before the wake of an open task's own step** (criteria 1, 2, 4, 5, 9; tests first: the criteria name the duty's input and output, a record and a wake, so a red test of `merge.tick` tells the builder what to make whatever the shape of the code). In `src/lem/board/duties/merge.py`, `looked` passes every record, not only the open ones, to `merge_look.bases_of`, so that the basis's `front` is the front of every task (`line.holder`) and an approval behind a recheck in `landing` reads `wait`. In `src/lem/board/duties/merge_wakes.py`, `owed` gives the wake by the rule of who takes the due step (`due.due_of` and `taker.actor` over `merge_look.look`): only a step whose actor is the session and that is no rest (`taker.RESTS`), so the gap's `wait` while its builder works gets nothing (criterion 2); the merge agent's read (`merge-review`) still only while the base is at rest; the recheck's wake still counted from the owner's approval (`stands`, `counted_from`); no wake while the task has a hold, while a builder span of the task is open (`model/task/spans.open_at`), or while this server runs its merge; none while the forge calls it conflicting, which stays the conflict duty's; and, but for the recheck of an approval that stands (`stands`), none while a refusal of the proposed tip is on record (`merge_wakes.refused`), which `conflict.refused` wakes once after the refusal with an aim that names no head and no base, so that `wakes.for_base` cannot count it: the merge agent's merge that Lem refused because the base moved reads `merge-review` for the session (`merging.refused_wait`), and without this test the next tick at rest would wake it a second time. Today's `reads` and `gaps` hold the same test (plan talk, question 3). The key stays `(why, head, base)` with the why `refused`, so the `Wake` act keeps its form and a wake 0.4.31 wrote counts (criterion 9). Before the send, a task whose session's turn runs now waits for a later tick; when the session's signs do not read, the wake goes as today. The server still never rebases and runs no checks (criterion 5). The docstrings of `merge_wakes.py`, `merge.py` and `src/lem/model/owner/stalled.py` (its "Lem sends nothing for it") say the new rule. Files: `src/lem/board/duties/merge_wakes.py`, `src/lem/board/duties/wakes.py`, `src/lem/board/duties/merge.py`, `src/lem/model/owner/stalled.py`, a new module beside `merge_wakes.py` when the wemake limits ask for one.
2. **The status of a landing from the record** (criterion 8; tests after: the command's form decides where its test belongs). `lem land next SLUG --record` prints the due step of the landing and who takes it from the task's record, the session acts and the server's last look (`forge.json`, `forge.Look.looked`), with no fetch of origin, no git and no call to GitHub: the status, the hold and its line, the due step and its actor, the newest base on record and where it was read, the time of the server's last look and how long ago it was, and a `say` in plain words as criterion 8's example gives it. For an open task, the basis of `due.due_of` is the newest base the record or a wake act names, never a git read. `lem land next SLUG` with no option stays as it is. Files: `src/lem/cli/land/next.py`, `src/lem/app/landing/next.py` or a new module of `src/lem/app/landing/`.
3. **The stage texts** (criteria 6, 7 and the session's part of 8; no mark: a stage text has no test). `skills/lem/stages/land.md`: the line "run `lem land checks SLUG --status` at each of your turns" goes, with its `overdue` part moved to the end of the background run; the session waits for the end of the background command it started and for the server's wake, and sets no timer. `skills/lem/stages/land-owner.md`: the server sends the `refused` wake of a recheck once for a tip and base, only when no recheck and no gap repair of that tip runs and no turn of the session runs. `skills/lem/prompts/session.md`, "A wake-up": a wake whose step already runs (the record shows the recheck, the checks or the builder at work) is one read of the record, no line to the owner, and the end of the turn; and the owner's "where is SLUG?" in a landing is answered from `lem land next SLUG --record` in plain words, with no `lem land next` and no fetch. `skills/lem/SKILL.md`: the paragraph of the server and the paragraph of who takes a landing's due step say that the server wakes an open task's session once for its own free step, and that the row after 45 minutes stays for a step that still did not move. Files: `skills/lem/stages/land.md`, `skills/lem/stages/land-owner.md`, `skills/lem/prompts/session.md`, `skills/lem/SKILL.md`.
4. **The documentation** (writer; last). The pages of `docs/` that say how the server wakes a task's session, what "Waits for you" shows for an open task whose session did not start its step, and how a session waits during its checks (`docs/board.md` and each other page a grep for `wake`, `Waits for you`, `--status` and `stopped` finds): the open task's own step gets one wake from the server, the row after 45 minutes stays, and `lem land next SLUG --record` answers where a task stands. Each page stays in ASD-STE100, and a changed page is looked at on the built site at the widths `AGENTS.md` names.

## Decisions of the plan

- **One why for every wake of an open task's own step**: `refused`, as today's three wakes of `merge_wakes.py`, whose answer with no refusal on record is `lem land next SLUG`. It rests on Lem's decision 13 (the line keeps its name, since 0.4.31 drops a wake act whose reason it cannot decode, `src/lem/app/sessions/log.py`). So the key of criterion 1 is the tip and the base: two steps on one tip and one base get one wake, which is the ask's "no second wake for the same tip and base".
- **The rule of who takes the step is the board's own** (`due.due_of`, `taker.actor`): the server, the board's row and `lem land next` then agree on whose step it is, and no second rule can drift from the first. It rests on the plan of 2026-12-01, step 5, "one rule for the due step and who takes it" (`src/lem/model/landing/taker.py`). Its input is the front of every task's record: `merge.looked` passes every record to `merge_look.bases_of`, so `MergeBasis.front`, which `merge_behind.behind` reads, is the task `line.holder` names. Today `looked` passes only the open tasks, and `merge_bases.gathered` judges the front again from them: a recheck in `landing` that holds the front drops out, and a second approval on a moved base reads `start` for its session in place of `wait` behind the front (plan talk, question 2).
- **A job of an open task is a builder span that is open, or this server's merge**: the checks and the recheck of an open task move it to `landing` (`merge_recheck.RECHECK`), where the merge duty does not look, and the guard of 45 minutes keeps its own test of a running shell there. It rests on `src/lem/board/duties/merge.py` (`looked` takes only `open`).
- **A turn that runs holds the wake back; signs that do not read do not**: mail waits while a turn runs (`skills/lem/prompts/session.md`, "A wake-up"), so a wake held for the turn's end costs at most one tick of 20 seconds, and a turn that starts the step makes the wake needless. A wake held back on signs Lem cannot read would leave the task sitting, the one failure of the outcome, so it goes as today.
- **The status answer is `lem land next SLUG --record`, an option of the command the session already knows**, not a new command: the owner's rulings ask for fewer commands, and the session's answer needs one call. Decision 9 of Lem's record settles that it reads no git.
- **The server's last look is `forge.Look.looked`**, written every 180 s (`src/lem/app/owner/forge_open.py`), as Lem's decision 18 says; the answer says how old it is.

## What it will not verify

- A real wake in a live agterm session: the unit level shows the duty's wake through the test terminal of `tests/unit/board/duties/world.py`; the landing's journeys of the checks run it end to end.
- How many timer lines the owner stops typing: the source's counts are Astra's unmeasured estimates, and only the next days of real tasks show it.
- Criterion 2's step 4 needs a record whose due step is the session's on `c3` and `d4` after the gap builder's span ends; the tester builds that record from the rule of `due.py`, and the plan talk checks that such a record exists.
