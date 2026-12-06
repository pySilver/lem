# A later "go alone" runs to a pull request

careful: yes, because a wrong clear builds a plan the owner asked to read before he read it ("A decision that is the owner's is taken without him"), and the change adds a key to the task's record ("A task's record is lost or wrong").

## Acceptance criteria

Size: full, because the record must tell a stop the open set from one his word set, and a stage text tells a lead at the stop to go on.

1. After "go alone, plan only", a later "go alone" on the same task runs it to a pull request.
   1. The task export-notes runs with the owner, and its lead has not committed a plan yet.
   2. He says "go alone, plan only".
   3. Later he says "go alone" on export-notes.
   4. The lead commits its plan, does not stop for his read, builds, and opens a pull request whose merge is his.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_later_go_alone.py` in `tests/unit/owner/test_later_go_alone.py`
2. The line that his later "go alone" gets says that the stop after the plan is gone: "export-notes goes alone: Lem takes the recommended option of each question for the owner, and the merge is his. Its stop after the plan, which go alone, plan only set, is gone: it runs to a pull request."
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_later_go_alone.py` in `tests/unit/owner/test_later_go_alone.py`
3. A lead that already waits at the plan for his read goes on to the build when his later "go alone" comes.
   1. export-notes went alone with "go alone, plan only", and its lead waits at the committed plan.
   2. He says "go alone" in the task's thread of his Inbox.
   3. The lead builds the plan and opens a pull request, with no "build it" from him.
   - no test: a stage text (`skills/lem/stages/plan.md`, step 3); its test is a real task
4. A stop he asked for when he opened the task stays after a later "go alone": export-notes opened with "plan only" (or `/lem plan`) and later sent alone still stops after its plan for his read.
   - no test: it keeps behavior the base has (the base keeps a stop of the open after "go alone"), so the suite holds it, with `test_a_stop_of_the_open_stays_after_a_later_go_alone` and `test_a_stop_of_the_open_stays_after_plan_only_then_go_alone` of `tests/unit/owner/test_later_go_alone.py` as its guards; their line "It still stops after its plan for the owner's read" is the decision "The line says when a stop stays", which no criterion names (review 1, finding 2)
5. "go alone, plan only" said again keeps the stop: export-notes waits at its committed plan after "go alone, plan only", he replies "go alone, plan only" once more, and it still waits for his read; the line does not say that the word works as go alone.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_later_go_alone.py` in `tests/unit/owner/test_later_go_alone.py`

## How it works

```mermaid
flowchart TD
  A["The owner says go alone on a task"] --> B{"Does the task stop after its plan?"}
  B -->|"no"| G["It runs to a pull request"]
  B -->|"yes"| C{"Who set the stop?"}
  C -->|"his go alone, plan only"| D["The stop goes"]
  C -->|"the open, plan only or /lem plan"| E["The stop stays: the lead waits for his read"]
  D --> F{"Does the lead wait at the plan already?"}
  F -->|"no"| G
  F -->|"yes"| H["The lead builds the plan"]
  H --> G
```

## Tasks

1. **The record and the rule.** Criteria 1, 2, 4 and 5. Files: `src/lem/records/task.py`, `src/lem/model/task/alone_word.py`, `src/lem/model/task/build_word.py`, `src/lem/app/tasks/alone.py`, `src/lem/app/tasks/alone_one.py`, `src/lem/cli/task/alone.py` (its module docstring and the help of `--plan-only`: the word works as "go alone" only on a task with no stop whose plan is committed, or on the fast track; said again on a task with a stop it keeps the stop; question 6 of the talk), and tests under `tests/unit/owner/` (beside `test_go_alone.py`, with `alone_world.py`).
   - A new key on `Task`, `plan_only_word: bool = False`: the stop after the plan came from his "go alone, plan only". `Task.plan_only` keeps its meaning and its name, so the release before reads every record this one writes; this release reads a record with no new key as a stop the open set.
   - `alone_word.Word` keeps `plan_only` as he said it, and gets a field `plan_committed: bool = False`: the plan was committed, or the task is on the fast track, when the word was read (`alone.planned`). `alone.said` no longer rewrites the word to "go alone" before the write; the choice is made on the record the write changes, under its lock (question 2 of the talk: a "plan only" read as "go alone" before the write could clear a stop that another word saved in between).
   - `alone_word.worded`, on the record under the lock: "go alone, plan only" on a task with a stop keeps that stop as it is, the open's or his word's (`plan_only_word` as it was); on a task with no stop it sets `plan_only` and `plan_only_word`, unless `plan_committed`, where it works as "go alone" and sets no stop. "go alone" with no "plan only" on a task whose stop his word set clears both. "with me" and the sweep of "busy" change neither. The docstring says the new rule.
   - `build_word.built` clears `plan_only_word` beside `plan_only`.
   - `alone.said` and `alone_one.Went`: whether the "plan only" worked as "go alone" (`plan_taken`), whether the word cleared a stop his word set, and whether a stop stays are read from the record before and after the one write, never from the read before it. `line` adds the sentence of criterion 2 when the word cleared his word's stop. A "go alone" or a "go alone, plan only" that leaves a stop on the task (the open's stop, criterion 4, or the word said again, criterion 5) adds "It still stops after its plan for the owner's read: "build it" builds it." in place of the line of `PLAN_TAKEN`. The module's docstring says it.
   - Tests: criterion 1 (the record after the two words has no stop; the case fails on the base commit), criterion 2 (the line), criterion 4 (a task opened with `plan_only` keeps its stop after "go alone"; also after "go alone, plan only" then "go alone"), criterion 5, a "go alone, plan only" with `plan_committed` written on a record whose stop his word set after the read (the stop stays), "with me" between the two words (the later "go alone" still clears), "build it" clears the new key, and a record of the old form (no `plan_only_word`, `plan_only` true) read by this release keeps its stop after "go alone", while a record this release writes decodes with every old key in it.
2. **The texts.** Criterion 3, and the texts the change makes false. Files: `skills/lem/stages/plan.md` (step 3: a later "go alone" clears a stop that "go alone, plan only" set. A lead that waits at the plan took its decisions through step 5 before it stopped, so on its wake with `plan_only` false it goes on at step 6, the build, with no "build it", and logs no decision again. A lead that has not stopped yet, whose plan talk or step 5 still runs, reads `plan_only` once more just before it writes the stop, and with `plan_only` false it goes on at step 6 and writes no stop; question 3 of the talk), `skills/lem/stages/correct.md` (the "go alone" lines: a later "go alone" ends the stop his "go alone, plan only" set, the new line of criterion 2, and a stop of the open that stays), `docs/when-lem-needs-you.md` (the bullet of "go alone, plan only": a later "go alone" takes the stop away; a plan only asked at the open stays), and `skills/lem/prompts/session.md` only when its wake line for `owner` needs a word for the lead at the plan.
   - no code; criterion 3 has no test: it is a stage text, and its test is a real task.

## Plan talk

Who argued the plan:

- the reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed ("GPT 6.2 Sol high"); the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. Another family than the defender.
- the defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed ("Opus 5.5 high").

Seven turns: the request, the reviewer's list of six questions, and two answers of each side, then "nothing further". No question was raised after the list, and no addition was refused.

The list, as the reviewer gave it:

1. **How does criterion 3 get the plan message in the Inbox?** No code writes `OwnerHold(on="plan")`; the stop's `lem task move SLUG planned` clears the hold (`holds.moved`), so neither "Waits for you" (`model/owner/held.py`, `hold_rows`) nor the Inbox (`addons/inbox/source.py`, `facts`) has a plan row. Settled: the defect is on the base; the plan names it in "A defect on the base, outside the change", and Task 1's builder files it as a backlog item (commit 15484ee90). The reviewer held once (a complete request whose first word came at the Mac has no Inbox thread); the defender refuted it: criterion 3's case names the task's thread, which `app/asks/inbox_words.py` (`ids_of`) finds and `app/owner/heard.py` (`on_task`) applies, and the case without a thread is the base defect's. Settled by the two, not checked by the review.
2. **How does Task 1 keep the owner's own words through the write?** `alone.said` turned a "plan only" into "go alone" before the write, out of the lock, so a stop another word saved in between could be cleared by the new rule. Settled: `Word` keeps `plan_only` as said, with `plan_committed` beside it, and `worded` makes the choice on the record under the lock (commit 680b73b8f). The reviewer: closed, at the cause (`app/decisions/writing.py` gives the record of each try). Settled by the two, not checked by the review.
3. **Why does Task 2 send a lead that already waits back to step 5?** The waiting lead took step 5 before it stopped, and `model/decisions/log.py` (`logged`) would log the decisions again. Settled: a waiting lead goes on at step 6; a lead that has not stopped yet reads `plan_only` again just before it writes the stop (commit 0b623dfc6). The reviewer: closed, a layer over the decision that the lead owns the move to `building` (`stages/plan.md`, step 6, existing text). Settled by the two, not checked by the review.
4. **How does the decision for records of the release before fit criteria 1 and 3?** A task that took "go alone, plan only" under 0.4.25 and "go alone" after the update keeps its stop. A design choice. The defender's position: on a record of 0.4.25 with mode `alone` and `plan_only` true, the open's stop and his word's stop are the same bytes (`app/tasks/opening.py`, `fresh`, writes no trace of the open's stop; `alone_word.went` writes none of the word), so no rule meets both criterion 1 and criterion 4 there; the careful topic and `SKILL.md` ("in doubt the answer is careful") keep the stop, and the line tells him that "build it" builds it. The reviewer's position: the careful rule explains the choice but no approved criterion approves the exception; clearing it would meet criterion 1 at the risk of a build he asked to read. Open: `stages/plan.md`, step 5, took it. Decision 2 of the task, by the gate (cheap): A, the stop stays, as the plan held it; it reaches only a task live across this one update, no record of this repository holds a stop now, and a wrong A costs him one "build it", which the line names, while a wrong B builds a plan he asked to read.
5. **Does criterion 1 hold when the two words reach `lem task alone` in the same second?** `kernel/clock.py` (`now`) is to the second and `alone_word.newer` refuses an equal moment, so the second, different word changes nothing and the line is OLDER. A design choice. The defender's position: no route issues his two words in one second (a typed word is a turn of a session's agent; an Inbox reply carries its own moment, `heard.py`, `on_task`); the commit 61e730a09 case had an approved criterion that asked for no limit of time, and an equal-moment rule widens the replay guard. The reviewer's position: `stages/correct.md` lets him give a word from any session, two sessions can reach `run` in one second, and the result is untested; the choice is the strict order against telling an equal-time word from a replay. Open: `stages/plan.md`, step 5, took it. Decision 1 of the task, by the gate (cheap): A, the strict order stays, as the plan held it; a later change of `alone_word.newer` turns it into B with no change of a record's form, and a wrong A is not silent: he sees the OLDER line, and one more "go alone" takes effect.
6. **Where does Task 2 correct the command's description?** `src/lem/cli/task/alone.py` said that a "plan only" on a committed plan works as "go alone". Settled: Task 1 names its module docstring and the help of `--plan-only` (commit 7d3ea0b6b). Settled by the two, not checked by the review.

The mechanisms the repairs added:

- the choice of a "plan only" made under the write's lock (question 2): it sits on criterion 5; the reviewer's word: at the cause.
- the second read of `plan_only` before the stop, and step 6 for a lead that waits (question 3): it sits on the lead's own move to `building` (`stages/plan.md`, step 6); the reviewer's word: a layer over that decision, which has its cite in existing text.

What changed in the plan, by question and by task:

- Task 1: `alone_one.py` and `cli/task/alone.py` join its files (questions 2 and 6); `Word` gets `plan_committed`, `alone.said` no longer rewrites the word, and `worded` chooses under the lock, with a test of a stop saved between the read and the write (question 2); its builder files the missing plan wait as a backlog item (question 1).
- Task 2: the text of `stages/plan.md`, step 3, sends a waiting lead to step 6 and has a lead that has not stopped read `plan_only` again (question 3).
- A new section, "A defect on the base, outside the change" (question 1).

Agreement carries no authority: the review before the pull request reads each settled position as a claim, not as a fact.

## Decisions

- **Where the stop came from is a new key, not a guess from the mode.** The mode cannot tell: a task opened with "plan only" that later went alone has the mode `alone` and a stop the owner did not rule on. The key rests on the two-release rule of `AGENTS.md`: a new key beside the old one, and no old key renamed.
- **A stop the open set wins over a later "go alone, plan only" then "go alone".** He did not rule on a stop of the open; the open's stop stays until his build, as today. A record of the release before with a stop (no new key) counts as the open's, so a task that took "go alone, plan only" under the release before keeps its stop after a later "go alone": the safe side of the careful topic.
- **The line says when a stop stays.** Both personas asked that the line of a "go alone" that keeps a stop say so and name the word that ends it; the owner's page of 2026-12-06 named that line beside criterion 4, and he approved the criteria as written.
- **"busy" clears no stop.** His ruling names his "go alone" on the task; "busy" is his word on the machine and keeps every stop, as today.
- **The lead at the plan goes on by the stage text, and the word moves no status.** The record write clears the stop and wakes the session, or opens one when none carries a task that waits at its plan (`planned`), as his build does (review 1, finding 1); the lead reads the record and builds. The choice reads the task as the word leaves it (gone alone, `planned`, no stop), not whether this write cleared the stop, and a "go alone" that writes nothing, being not newer than the task's word, takes it too: a fault of the terminal after the write that cleared the stop then leaves no task without a session, since the same word run again, or a newer one, opens it (the landing's review 1, finding 1). The fault stops no take of his words: it goes on record as a missed wake, which the board's server sends again to a live session, as for every wake of his word (the landing's review 2, finding 1). A move to `building` inside the word would race the plan talk, whose end also writes `planned`.

## What it will not verify

- Criterion 3 runs only in a real task: no test drives a lead through the stage text.

## A defect on the base, outside the change

- No code writes the owner's wait on a plan (`OwnerHold(on="plan")`): the stop of `stages/plan.md`, step 3, is `lem task move SLUG planned`, and `holds.moved` clears the hold, so a plan that stops for his read has no row in "Waits for you" (`model/owner/held.py`, `hold_rows`) and no message in his Inbox (`addons/inbox/source.py`, `facts`), with or without this change (question 1 of the talk; the reviewer ran both records through `waiting.rows`). Criterion 3 does not need that message: his "go alone" reaches the task typed in its session, as `/lem go-alone SLUG` in any session, or as a reply in a thread of the task, which `app/owner/heard.py` reads. The repair writes a new wait at the stop, which reaches the open's stop of `/lem plan` that the ask leaves as it is, the plan talk's `planned` and the board, so it is a task of its own. Task 1's builder files it as a backlog item with this evidence, and the item says that a later "go alone" which clears the stop must clear that wait too.
