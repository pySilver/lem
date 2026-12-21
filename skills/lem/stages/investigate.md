# A bug and a question

A bug is investigated before anyone writes a criterion: "typically the root-cause-investigation is
needed to unerstand what triggers the bug that we aim to correct" (the owner, 2026-11-16). A
question is the same work with a question in place of the bug, and its answer is the whole
task.

1. **May it start, the worktree and the state.** `lem task may-start SLUG`, and the worktree
   on the task's branch, as steps 1 and 2 of `stages/start.md` say. A task queued after
   another starts its investigator when its turn comes, not a lead: its read carries `--then
   investigation`, and `lem task show SLUG` gives either no `investigation` yet or one whose
   `call` is `not-reproduced`, which waits for the second investigator. A task with no read yet
   gets it here, on the standard track until the investigation's call, with each `--careful`
   topic of step 1 of "The request" (`stages/request.md`) when it found a topic in reach:

   ```bash
   lem task read SLUG --type fix --why "WHY" --track full --then investigation
   ```

   with `--type question` for a question. When this is the task's first read, it prints `say`:
   say it as it is before step 2, as step 8 of "The request" (`stages/request.md`) says. Then the
   state, with what the investigator does in one line, unless the task is `building` already (the
   second investigator, after his fact):

   ```bash
   lem task move SLUG building --line "an investigator reproduces the bug and finds its cause"
   ```

   with `an investigator finds the answer` for a question.
2. **Start the investigator**, a fresh builder (`spawn-builder`) with the brief

   ```
   Read `skills/lem/prompts/investigator.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
   request: TASK_DIRECTORY/task.md
   type: fix or question
   worktree: the path `lem task worktree SLUG --path` prints
   branch: the branch of step 2 of "The request" (`stages/request.md`)
   task directory: TASK_DIRECTORY
   ```

   Add each failed attempt the investigator could repeat with its cause, from Failed.
   Mark its start as it starts, `lem task span SLUG investigation start --job fix|question` with
   the type of the request. The record of step 3
   is its end. Then wait: its reply wakes
   you.
3. **Read its report.** Its reply is the path of `investigation.md` in the task directory. When
   its agent refused it the write, its reply is the whole report: write it into that file word
   for word, with one line at the top that says who copied it and why. On return and on
   recovery, take the facts even from a draft into Settled and Failed at once
   (`prompts/session.md`). An `Unfinished` draft gives no call. Let a live investigator
   finish. If it ended with only a draft, take the missing report as that file says.

   Only the final report gives the cause or answer for the criteria. Read no diff and
   write no code. Record what the investigator found, which the board shows and the landing reads:

   ```bash
   lem task investigated SLUG --kind fix --call CALL --line "ONE LINE" --where PATH:SYMBOL --reproduced
   ```

   `--call` is the report's: `small` (the fast track), `full` (the standard track), `not-a-bug` or
   `not-reproduced` for a fix, and `answer` for a question (`--kind question`). A fix says
   `--reproduced` when a try showed the bug, and `--not-reproduced` when none did; a question
   says neither. `--line` is the cause, the answer, or what was tried, in
   one line. `--where` is the cause's place, which a plain cause has. `--call not-reproduced`
   takes `--question "TEXT"` too, and no other call does: each try in a few words and the one
   fact you ask him, on one line (step 4).
   When you take another call than the report's (a one-rule fix whose cause is in reach of a
   topic never takes the fast track, and a task whose record says `plan_only` takes `full` in
   place of a `small` call, since he asked for a plan to read), log yours and tell the owner why
   in one line.
4. **The path**, from the call:
   - *small*: the fast track, with its one criterion the rule that removes the cause, in his
     words made exact, and with nothing careful. Read the cause, its place and how far
     the report says it reaches against each topic, as step 1 of "The request"
     (`stages/request.md`) reads an ask. The
     fast track's builder keeps the reproducing test, when the investigator committed one, as the
     criterion's test or deletes it, by rule 10 of "The rules of a test" in the tester's file.
     Move the task back to its shape and read it for the fast track:

     ```bash
     lem task move SLUG shaping
     lem task read SLUG --type fix --why "WHY" --track small --then fast
     ```

     Tell him in one line the criterion and the track, in the first line's words ("Fast track:
     one builder, the checks, one read, then the pull request."), and go on with "The fast track"
     (`stages/fast.md`).
   - *full*: the standard track with an interview and no scout, whose interview starts from the cause
     ("the total adds the refund as a payment, in `billing/invoice.py:total`; should the refund
     lower the total, or stand as a line of its own?"). Move the task back to its shape first,
     with the owner's hold on the interview: the investigator's place is free again.

     ```bash
     lem task move SLUG shaping
     lem task read SLUG --type fix --why "WHY" --track full --then interview --wait interview
     ```

     Then write the lead's `brief.md` as `stages/lead-brief.md` says, and take
     `stages/interview.md` here: it reads `investigation.md` as the scout's report.
   - *not a bug*: tell him what the code does in his case and why, as one run (`SKILL.md`, "What
     the owner has to understand is told as one run"), with where each step was read.
   - *not reproduced*: the question for one more fact (the record, the input, the time, what he
     saw) has one place, the task's thread in his Inbox. The record of step 3 puts the hold
     `owner: fact` on the task, with the line `the investigation waits for one more fact: TEXT`,
     which "Waits for you" shows and the board's server sends to his Inbox. Say its `say` as it
     is, and ask nothing more; his answer comes from the Inbox (`inbox-reply`) or typed here.
     Write his answer into `task.md`, add one line to the brief, `tried before:` with the
     report's tries, and start a fresh investigator from step 1. An autonomous task, a night's
     too, holds nothing and asks nothing: log its end, `lem decisions log SLUG --by lem --what
     "the fact the investigation lacks" --chose "end it" --why WHY`, and it ends as *not a bug*
     does, its line naming the fact it lacks and `/lem new` with the report's path and that
     fact.
   - *answer*, for a question: show him the answer as the report gives it, with where each
     part was read.

   A task that goes on keeps the report, and its pull request's details name the cause from the record.
   *Not a bug* and *answer* end alike. A choice the report leaves him goes through `ask-owner`
   first: one choice block, the recommended option first, each label the change in a few words,
   never a bare letter (the record keeps only the label), and each step with who takes it ("Lem
   runs `lem serve door on` for you", "You run it at your Mac"). In an autonomous task, a
   night's too, `lem ask put` refuses it (`autonomous`): log the recommended option, `lem decisions log SLUG --by
   lem`, as your pick; it starts nothing, since a task from it could reach the merge agent with
   no word of his. Then `lem task move SLUG answered --line "THE LINE"`: the answer in one line,
   and your pick, when you took one, with the report's reason and how he starts it (`/lem new`
   with the report's path, or the option's command). A ticket takes the tracker's "answer" now
   (`load-skill` the skill `tracker.kind` names), before a cleanup that may refuse; it changes no
   status: tell him the ticket's. Then `lem land clean SLUG`: the worktree goes, a branch with
   commits of its own stays with how to delete it, and one the base holds whole goes. When it gives
   a `say`, tell him it with the answer.

   A put ask waits in his Inbox, and the session stays open. Act on his pick as
   on his typed word: a change of code opens a new task from the report with his pick as its ask (step 5), and this
   task changes no code; run the command of an option that says Lem runs it, and none that he
   runs; a pick of nothing more is its record. The session closes last, after his pick when one is
   due (`prompts/session.md`, "The end"). When the session ends before it takes his pick (its
   pane is gone, or no agent runs in it), the board's server takes it: his answer goes on the task,
   which stays answered, and one note in the thread, which asks nothing, repeats it, says that
   nothing acts on it since the session ended, and gives `/lem new` with the report's path and his
   answer to start the work. His words that name no option stay in the Inbox, and the row still
   asks for his pick. A session the terminal lists but does not draw has not ended, and the server
   takes nothing for it.
5. **A task from the report.** He can start one with `/lem new` and the report's path: the new
   task's ask is his words, and the report its written context. `lem prune` deletes the answered
   task whole, its report and its record with it, once nothing of the task happened for
   `state.keep_days` days and no live step needs it; after that a task starts from his words alone. Copy the
   report into the new task's directory as `investigation.md`, name it in its `task.md`, and take
   its path in step 4 of "The request" (`stages/request.md`): when the report and his words settle
   what is wanted, that is the standard track from a complete request, and when they ask for one
   plain change, the fast track. The answered task's branch may hold a test the new task can take.
