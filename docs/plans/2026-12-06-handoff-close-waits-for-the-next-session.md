# A handoff's close waits for the next session

careful: no, because the change only refuses a close of a session and writes no record, touches no branch, no merge and no setting; I read it against each of the thirteen topics of `flow.topics`.

## Acceptance criteria

Size: full, because the close gets a new refusal, and the stage text of a change of phase changes with it.

1. A close for a handoff refuses while no session of the task opened after the session it closes, and the session stays open.
   1. The build session of go-alone-and-the-count-of-waits runs `lem session next go-alone-and-the-count-of-waits`, and it refuses with `handoff-form`.
   2. In the same turn the session runs `lem session close go-alone-and-the-count-of-waits --why handoff --when-unselected`.
   3. No session of the task opened after the build session, so the close refuses with the code `no-next-session`.
   4. Its fix says to do what the refusal of `lem session next go-alone-and-the-count-of-waits` says, and to run it again.
   5. The build session stays open, and no close of it is on record.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_use_cases.py::test_a_handoff_close_refuses_until_next_opened_the_tasks_next_session` in `tests/unit/sessions/test_use_cases.py`
2. A close for a handoff after `lem session next` opened the next session closes the old session as before: the build session of gift-note closes once the owner left it, after the landing session of gift-note opened.
   - no test: the change keeps behavior; the suite holds it, with `test_a_handoff_close_after_next_opened_closes_once_the_owner_left_the_session` of tests/unit/sessions/test_use_cases.py, which passes on the base too and fails when the refusal reaches this case
3. A task that waits in the queue closes its session for a handoff with no next session: gift-note-on-invoice is queued after gift-note-in-export, and the close of its session with `--why handoff` closes it as before.
   - no test: the change keeps behavior; the suite holds it, with `test_a_queued_tasks_session_closes_for_a_handoff_with_no_next_session` of tests/unit/sessions/test_use_cases.py, which passes on the base too and fails when the refusal reaches this case
4. A close for another reason than a handoff needs no next session: the session of a landed task closes with `--why ended`, and the session of a task the owner dropped closes with `--why owner`, as before.
   - no test: the change keeps behavior; the suite holds it, with `test_a_close_for_the_end_or_for_the_owner_needs_no_next_session` of tests/unit/sessions/test_use_cases.py, which passes on the base too and fails when the refusal reaches this case
5. The stage text of a change of phase says to start the close only after `lem session next` printed `ok`, and, on its refusal, to do its fix and run it again.
   - no test: a sentence of the stage text `skills/lem/prompts/session.md`, "A change of phase"; a real task is its test

## How it works

A close for a handoff looks at the task's sessions before it closes one.

```mermaid
flowchart TD
  A["A session runs the close for a handoff"] --> B{"Did a session of the task open after it?"}
  B -->|"yes"| D["It closes once the owner left it"]
  B -->|"no"| C{"Does the task wait in the queue?"}
  C -->|"yes"| D
  C -->|"no"| E["It refuses: run lem session next again first"]
```

## Tasks

1. The close refuses a handoff with no next session, and the stage text says to close only after `next` printed `ok`. Serves criteria 1 to 5.
   - `src/lem/app/sessions/closing.py`: in `close_session`, after `chosen`, a close with `why == "handoff"` refuses with the code `no-next-session` when the task's acts hold no `Open` after the `Open` of the session it closes (by the order of the lines in `session-acts.jsonl`, not by time: a moment has whole seconds) and the task's status is not `queued` (`tasks.read(here.where.state, slug).task.status`). The refusal comes before any `Close` is noted. Its why names the session and the task; its fix names `lem session next SLUG` and says to do what its refusal said first, and to run the close it prints after that. The module's docstring says the new rule in one sentence.
   - `src/lem/cli/session/close.py`: its docstring, when it says what a close does.
   - `skills/lem/prompts/session.md`, "A change of phase", steps 4 and 5: start the close that `next` prints only after `next` printed `ok`; on a refusal of `next`, do its fix and run it again, and start no close before that. When that fix is a step of the owner's, the session says it in one line and waits for him (`mark-waiting`), and runs `next` again only after it.
   - `tests/unit/sessions/test_use_cases.py`: one case for each of criteria 1 to 4. Criterion 1 also shows that no `Close` is on record after the refusal, and that the close of the same session goes on once a later `Open` is on record. Criterion 3 writes the task with the status `queued`. The cases that close with `why="handoff"` today and open no next session (`closing_of`, its two tests above `test_list_gives_each_tasks_newest_session_with_its_phase_now_and_its_signs`, and `test_a_close_the_owner_cut_off_by_his_click_is_never_said_done`) keep what they test: each opens a second session first, or closes for another reason where the reason does not matter to the case.

## The decisions of the plan

- **The queue is told by the task's status, `queued`, not by a new flag of the close.** The three stage paths that close for a handoff with no next session (step 7 of "The request" in `stages/new.md`, the queue of `stages/plan.md`, and the split in `stages/feature.md`) each move the task to `queued` before the close (`lem task read ... --after`, `lem task move ... queued`, `lem task split`, which queues the feature after its parts). A flag would ask each of those texts to name it, and a session that forgot it would be refused for a right close.
- **"Opened after" is the order of the lines in `session-acts.jsonl`.** `Open.at` has whole seconds, and `lem session next` opens the next session in the same second as the old one's close may start; the file's order is the order Lem wrote them.
- **The check runs once, before the loop of looks, and not again while the close waits for the owner to leave.** A close that `next` printed runs after the open is on record. A close that waits and finds the task woken already ends with no close (the queue's wake), as today.
- **The old session of the version guard and of "First" in `prompts/session.md` pass**: each closes for a handoff only after a newer session of the task opened (`lem session next --update`, or the guard's or the owner's fresh session).

- **A fix of a refusal of `next` that is the owner's step is said and waited for, not tried again.** The developer persona flagged criterion 5 for this case; the owner approved criterion 5 as written, with no note, and this line only says how its "do its fix" reads when the fix is his.
- **The pull request names the case of 2026-12-05** in its first lines, as the teammate persona asked: the stage text's new rule makes sense only beside it.

## What it will not verify

- The case of two `lem` calls in one turn, with the close in the background, is not run with a real agterm: the unit cases hold the rule by the acts on record, which is all the close reads.
