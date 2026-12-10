# An autonomous request after a task Lem does not have asks which task it is

careful: yes, because it reaches the topic "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads": today an autonomous task drops the order in his words when its task is no task of Lem's, and the change puts that order back in his hands; it also touches "A task's record is lost or wrong" (the order and its `after` on the record) and "A change bends a ruling of the owner" (it applies his answer of 2026-12-10 next to "A task order in his words stays").

The owner's answer of 2026-12-10, in the Inbox thread "Check of the 10 PRs Codex merged", to "What
should an autonomous task do with "after X" in your words, when X is no task in Lem?": "The task
does not open, and the terminal asks you which task X is". It was option C of decision 24 of
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md` (part "The plan talk", question
3), which that task left unsettled with "no order, logged".

## Acceptance criteria

Size: full, because the open of an autonomous request gets a question, the read of its order changes in the app and in the stage, and a document and a ruling change.

1. An autonomous request whose words put it after a task that Lem does not have opens no task, and the session where the owner typed it asks him in one line which task that is.
   1. The owner types `/lem new the export keeps the gift note, after export-notes lands --auto`.
   2. `lem task list` has no task that fits "export-notes".
   3. No task opens. The terminal asks: "Which task is export-notes? Name the task, or say no order."
   - no test: the open's question is a stage text (`skills/lem/stages/new.md`), whose test is a real task
2. His answer that names a task opens the task autonomous and queued after that task, with his order in its record.
   1. To the question of criterion 1, he answers "gift-note-in-export".
   2. The task opens and runs without him; its record has `after: gift-note-in-export` and his order "after export-notes lands".
   3. Its first line says that it waits for gift-note-in-export, and it starts when that task lands.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_autonomous_queue.py::test_his_answer_at_the_open_queues_the_task_after_the_task_he_named` in `tests/unit/task/test_autonomous_queue.py`
3. When the owner answers "no order", the task starts at once, and its pull request quotes the order he gave ("after export-notes lands"), says that no task had that name, and says that he chose to drop the order.
   - no test: his "no order" at the open is a stage text (`skills/lem/stages/new.md`, "Open the task", step 3, which logs the decision whose `why` quotes his order), whose test is a real task; the task's read with no `--order` and the pull request's line of a decision are the base's, so a case of either passes on the base
4. An autonomous task that is already open, and whose order names a task Lem does not have with no answer of his on record, keeps the order and waits for his answer in its thread of his Inbox; it builds nothing before his answer.
   1. The task export-gift-note opened with `--auto` on Lem 0.4.27, before this change, with the words "after export-notes lands".
   2. Its session reads the request after the update, and Lem has no task that fits "export-notes".
   3. The task waits with "the order waits for the owner", and the question is in its thread of his Inbox.
   4. His reply "gift-note-in-export" queues it after that task; his reply "no order" lets it go on with no wait.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_autonomous_queue.py::test_an_order_that_fits_no_task_holds_the_task_for_the_owners_answer` in `tests/unit/task/test_autonomous_queue.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_autonomous_queue.py::test_his_answer_that_names_a_task_queues_it_and_keeps_his_order` in `tests/unit/task/test_autonomous_queue.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_autonomous_queue.py::test_his_no_order_lets_the_task_go_on_with_no_wait` in `tests/unit/task/test_autonomous_queue.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_hold_place.py::test_an_order_with_no_task_of_a_task_without_the_owner_waits_in_his_inbox` in `tests/unit/owner/test_hold_place.py`
5. An autonomous request whose order fits one task or more opens with no question and waits for each task that fits, and its first line names each of those tasks.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_autonomous_queue.py::test_a_read_after_two_tasks_names_both_in_each_first_line` in `tests/unit/task/test_autonomous_queue.py`

## How it works

```mermaid
flowchart TD
  A["The owner types an autonomous request"] --> B{"Do his words put it after a task?"}
  B -->|"no"| O["The task opens and runs without him"]
  B -->|"yes"| C{"Does Lem have a task that fits?"}
  C -->|"one or more"| Q["The task opens, queued after each task that fits"]
  C -->|"none"| D["No task opens, and the terminal asks which task it is"]
  D -->|"he names a task"| Q
  D -->|"no order"| O
```

## Tasks

1. **The read keeps an autonomous task's order that fits no task, as a hold for the owner.**
   `lem task read SLUG --order "HIS WORDS"` with no `--after` on a task that runs without the
   owner (`way.autonomous`) is refused today with the fix "read it with no --order when none
   fits" (`src/lem/model/task/read_unasked.py`, `refusal`, the `order_held` branch). It now puts
   the same hold that a task with the owner gets (`owner: order`, `ORDER_WAIT` of
   `src/lem/model/task/read.py`), whose place is his Inbox (`model/asks/place.py`, `hold_place`:
   no talk in a task that runs without him), and the board's server sends its question to the
   task's thread as it does for an Inbox hold of the release before. The refusal of `--wait
   request` stays. A task of the night keeps today's path: the `order_held` refusal stays for a
   task on the night's path (`src/lem/model/owner/alone.py`, `night_path`), since `--night` makes
   a task autonomous too (`src/lem/app/tasks/opening.py`, `autonomous_of`) and the night is out
   of scope (decision 2 of the task); the stage's night sentence stays with it (task 2). No `Ask` carries that hold: the board's server sends its question as a message
   of its own, "Which task should SLUG wait for?" (`src/lem/addons/inbox/body.py`, the `order`
   branch; `src/lem/addons/inbox/source.py`, `shaped`, lets a hold with the place `inbox`
   through), and wakes the task's live session with `lem: SLUG inbox` at his reply, which the
   session reads in the task's thread (`harness/claude-code/ask-owner.md`, "His reply to a message
   of the server"); `lem ask show` and `lem ask took` list no such reply. The builder checks that
   the send and the wake reach a hold on an autonomous task (no test of `way.autonomous` or
   `alone` on that path), adds a unit case of the server's message for that hold, and says where in
   its report; when one is not reached, the task makes the smallest change there. The docstrings of `read_unasked.py` and of
   `tests/unit/owner/test_hold_place.py` say the new rule. In that file,
   `test_criterion_2_a_task_without_the_owner_puts_no_request_or_order_hold` expects the
   `autonomous` refusal and no write for each way and each queue: its `order` cases of the ways
   `auto` and `go-alone` now assert the hold `owner: order` with the place `inbox` and the
   server's message (`message_of`), its `order` case of the way `night` keeps the refusal, and
   its three `request` cases stay; `test_an_order_with_no_task_is_read_with_no_order_in_an_autonomous_task`
   keeps its read with no order, which is still the read for "no order". Unit cases: in
   `tests/unit/task/test_autonomous_queue.py`, an autonomous task's read with `--order` and no
   `--after` puts `owner: order` with the place `inbox` and moves the task nowhere past
   `shaping`; a read again with `--after` the task he named, and the same `--order`, queues it
   and keeps the order; and the read with `--wait request` is still refused. The first line that
   `lem task read` prints for a read with `--after` (`src/lem/model/task/first_line.py`) names
   each task the task waits for, two or more too ("It waits for gift-note-in-export and
   gift-note-on-invoice"): the builder reads it, changes it only where it names fewer, and adds a
   unit case of a read after two tasks. That line is the task's own session's. The session where
   he typed the request says the line of `lem session wait SLUG --first-line` ("Open the task",
   step 5), which `src/lem/app/sessions/first_line.py` makes (`line_of`, `track_line`) from the
   shape and the ask, with no word of the queue. It now names each task a queued task waits for,
   in the words of `src/lem/model/task/first_words.py` (`named_tasks`, `needs`), after the
   track's sentence; a unit case of a task queued after two tasks, and one with no queue whose
   line stays as it is. The pull request's list of decisions (`src/lem/app/landing/pr_decisions.py`,
   `line_of`) prints a decision `--by owner` as its `what`, its `chose` quoted, who, its `why`
   and his words: the builder checks it on a decision of the form task 2 logs, with his order
   quoted in `why`, and says in its report where it shows. Serves criteria 2, 3, 4 and 5.
2. **The open of an autonomous request reads its order first, and the task's session takes his
   answer.** In `skills/lem/stages/new.md`:
   - "Open the task", step 3, the paragraph of `--auto`: before `lem task open`, the session where
     he typed the line reads whether his words (or the ticket's text, for a ticket) put the task
     after another task, the same read as step 1 of "The request" gives, against `lem task list
     --ended`: with no `--ended` the list leaves out each task that landed, was answered or was
     dropped (`src/lem/app/tasks/listing.py`, `listed`; `model/task/claim.py`, `ENDED`). A task
     that landed or was answered fits too: it met the order, as step 1 says, and adds no wait; a
     dropped one fits, and step 7 takes it as today: his word in a task that runs with him, and in
     an autonomous task its session's own logged decision (`after-dropped-decide`,
     `src/lem/model/task/decide_dropped.py`; decision 8 of the task, the gate's pick of question 3
     of the talk). The read
     takes each task his order names on its own ("after gift-note-in-export and export-notes
     land" names two). Each name that fits one task or more: the task's session queues it after
     each of them (criterion 5). When every name fits, the open goes on as today. A name that fits
     none: it opens nothing and asks him in one line for that name, one line for each such name,
     before the open. The line is criterion 1's, with the name in his words: "Which task is
     export-notes? Name the task, or say no order." It lists no task: the owner approved
     criterion 1 with that line, and left card 1a (the open tasks in the line) untaken (his "Yes"
     on the criteria's page of 2026-12-10, with no card's code). An answer that names no task Lem has
     gets the same line once more, and nothing opens before an answer that names a task or says
     no order. After his answers, the open with `--auto`, then, once for each name he was asked about, `lem decisions log SLUG --by owner
     --what "the order of the ask" --chose "after TASK"` (or `"no order"`) `--why 'his order
     "HIS ORDER WORDS" named X, and no task of Lem had that name; the owner named TASK'` (or `'...;
     the owner chose to drop the order'`) `--words "HIS ANSWER"`, then the rest of the open. The
     `what` is the exact text the with-owner path of step 1 logs already, so one reader finds both
     by an exact match; his order goes quoted into `why`, which the pull request prints after the
     choice (`src/lem/app/landing/pr_decisions.py`, `line_of` and `after`): `- the order of the
     ask: "no order", by the owner. his order "after export-notes lands" named export-notes, and no
     task of Lem had that name; the owner chose to drop the order.` (criterion 3). His words show
     after it only when they differ from the choice ("drop it"; `after`, line 80): decision 6 of
     the task, the gate's pick of question 7 of the talk. This is
     the one read of the code-free open that looks at the words: it names no type and no track.
   - "The request", step 1, the paragraph of an autonomous task: an order with his decisions "the
     order of the ask" on record (`lem decisions list SLUG`), one for each name he was asked
     about, its name in `why`, takes his answers name by name (decision 7 of the task, the gate's
     pick of question 2 of the talk, by the ruling "A task order in his words stays"): a name he
     answered with a task gives `--after` that task (criterion 2); a name he answered with "no
     order" is dropped alone, and gives nothing; each name that fits one task or more gives
     `--after` for each of them. The read keeps `--order "HIS ORDER WORDS"` while any `--after`
     is left, and with none left it is the read with no `--order`, and the task starts at once
     (criterion 3). The chart's "no order" branch is that case: every name of the order dropped.
     One task or more that fit: as today, `--after` once for each. A name that fits none with no answer of his on
     record: the read with `--order` and no `--after`, also when another name fits, since a read
     with `--after` puts no hold (`src/lem/model/task/read.py`, `read`); it holds the task for
     him in his Inbox (task 1, criterion 4), and his answer gives the read again with `--after`
     for each task that fits and the one he named. The sentence "when none fits, the read takes
     no order" and the line "`--order` with no `--after` ... is for a task that runs with him
     only" stay for a task of the night alone, whose read keeps today's path (task 1). Step 1's
     sentence "X is a task that `lem task list` lists" says `lem task list --ended`, for both
     ways a task runs: the same step already counts a task that landed or was answered as a fit,
     and the list it names hides those, so the session's read and the open's read find the same
     tasks.
   - Step 7, where it says how a hold on the order ends, and `prompts/session.md`, "What comes
     next", the owner's hold on the order: an autonomous task asks nothing itself, and says in one
     line that the question waits in his Inbox. His reply to the server's message is the answer,
     which the session reads in the task's thread as `inbox-reply`, "His reply to a message of the
     server", says for "his order" (not `lem ask show` and `lem ask took`, which list only the
     replies to an ask); it logs his answer in the form of the first bullet, and reads the request
     again as for a task with him. The builder reads both places and changes only the words that
     say otherwise.
   Serves criteria 1, 2, 3, 4 and 5. No test: a stage file's test is a real task (`AGENTS.md`,
   "Checks").
3. **The documents.** `docs/when-lem-needs-you.md`, "An autonomous task": the stops that still
   wait for him get the order: at the open, when his words put the task after a task Lem does not
   have, the terminal asks him which task it is, before the task opens; and a task opened before
   that asks in his Inbox. The example list stays. `docs/rulings/rulings.md`: the bullet "A task
   order in his words stays" gets his answer as one more sentence with its day: "An autonomous
   request whose order names a task Lem does not have does not open, and the terminal asks him
   which task it is." (2026-12-10). The page is checked on the built site at 375, 390 and 430, at a
   tablet's width and at a desktop's. Serves no criterion: the change makes these documents false.

## Plan talk

Who argued the plan: the reviewer, Codex, `gpt-6.2-sol` at `high` as its pane's status line
showed them ("GPT 6.2 Sol high"), on the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`,
the only reviewer that sat; the defender, Claude Code, Opus 5.5 at `high` as its pane's status line
showed them. Two families. Five turns; the bound of the rules is 4 × 8 + 2 = 34.

The list, as the reviewer gave it in its first turn (word for word in `talk-turns.md` of the
task's folder):

1. **How the task takes his Inbox reply in criterion 4.** Settled by repair f22afa2d4: no `Ask`
   carries an order hold; the server sends "Which task should SLUG wait for?"
   (`src/lem/addons/inbox/body.py`, the `order` branch) and wakes the session, which reads his
   reply in the task's thread (`harness/claude-code/ask-owner.md`, "His reply to a message of the
   server"), not with `lem ask show`. Settled by the two, not checked by the review.
2. **"One or more" fits: for one name, or for the whole order.** Repaired at the cause in
   0af8916d0 (the read takes each name on its own); the reviewer held it, at the cause: the
   session's reader still applies one answer to the whole order, so "no order" for one name while
   another fits has no branch, and the chart sends "no order" to the run. No refutation: a design
   choice, which step 5 of `stages/plan.md` takes up the ladder (below, "The ladder's picks").
3. **A task that already ended, and `lem task list`.** Repaired in eaba08f6b (`lem task list
   --ended` for both reads). The reviewer held the repair's own new text: an autonomous task
   after a dropped task decides by itself (`src/lem/model/task/decide_dropped.py`, `DECIDE`;
   `stages/new.md`, step 7), not "for his word". No refutation: a design choice, for the ladder.
4. **The first line in the terminal where he typed the request.** Settled at the cause by
   962d37cdb: `src/lem/app/sessions/first_line.py` names each task a queued task waits for.
   Settled by the two, not checked by the review.
5. **The night's path.** Settled at the cause by 7d9d758a3: the `order_held` refusal stays for a
   task on the night's path (`src/lem/model/owner/alone.py`, `night_path`). Settled by the two,
   not checked by the review.
6. **The line of criterion 1.** Settled by 690c19f88: the line is criterion 1's, with no list of
   tasks; card 1a was not taken. Settled by the two, not checked by the review.
7. **The words of the decision, for the reader and the pull request.** Repaired in f13ef873c
   (`what` stays "the order of the ask", his order quoted in `why`). The reviewer held the
   repair's own example: `src/lem/app/landing/pr_decisions.py`, `after`, prints "The owner's
   words" only when they differ from the choice, so the example's last sentence does not show for
   "no order". No refutation: a design choice, for the ladder.
8. **The assertion of `tests/unit/owner/test_hold_place.py` that changes.** Settled by e7e10a2e9.
   Settled by the two, not checked by the review.

The ladder's picks, after the talk (`stages/plan.md`, step 5), each settled at level 0, the gate,
by a fresh judge, and written into the tasks above:

- question 2, decision 7: **each answer applies to its own name**, by the ruling "A task order in
  his words stays" (`docs/rulings/rulings.md`, "A request: its type, its track and its
  commands"); a "no order" for one name drops that name alone, against the other option, one
  answer for the whole order, which would drop the names that fit without his word.
- question 3, decision 8: **a dropped task is taken by step 7 as today** (checkable:
  `src/lem/model/task/behind.py`, `after-dropped-decide`), against an autonomous task that waits
  for his word, a change of behavior out of this task.
- question 7, decision 6: **the example line is the one the app prints** (checkable:
  `src/lem/app/landing/pr_decisions.py`, `after`, line 80), against a change of `pr_decisions.py`
  that no criterion asks for.

Mechanisms a repair added: one, the condition of repair 5 that keeps the `order_held` refusal on
the night's path. It sits on the plan's decision that task 1 lifts that refusal for an autonomous
task, and it rests on decision 2 of the task's record (the night is out of scope). The reviewer
called it at the cause. No question was raised after the first turn, and no addition was refused
as unpriced.

What changed in the plan, by question and by task: task 1 took 1 (the server's message and its
reply path), 4 (the opener's first line), 5 (the night keeps the refusal), 7 (the pull request's
line is `pr_decisions.py`'s) and 8 (the test's cases); task 2 took 1 (the reply in the thread), 2
(each name read on its own, and a decision bullet), 3 (`--ended`), 5 (the night's sentences stay),
6 (criterion 1's line) and 7 (the decision's form).

## Decisions

- **The open asks, not the task's session.** His words: "The task does not open, and the terminal
  asks you which task X is". So the read of the order moves before `lem task open` for an
  autonomous request, in the session where he typed it. A task that runs with him keeps its read in
  its own session: it is open already and asks him there (out of scope, decision 1 of the task).
- **His answer reaches the task as his decision, not as a new key.** `lem decisions log --by owner`
  exists and the pull request lists it; a new key on `lem task open` or on the record would take
  two releases (`AGENTS.md`, "A change of the form of a record"). `lem task open --after` exists,
  but it moves the task to `queued` before any read, a path no stage takes for a request today.
- **An open task with an order that fits no task holds for him in his Inbox (criterion 4).** The
  case is real after the update: a task opened with `--auto` on 0.4.27 whose session reads its
  request on the next release. The two choices are to drop the order, which breaks "A task order in
  his words stays" and is what his answer replaced, or to wait for him. The wait is the existing
  hold of a task with him, with its Inbox place; it asks him one question in a task that runs
  without him, which criterion 2 of the plan of 2026-12-07 did not allow. His answer of 2026-12-10
  chose a question over no order, and the personas' read of these criteria is where a doubt shows.
- **More than one task that fits stays as today: queued after each.** His answer was about X that
  is no task of Lem's; after each task that fits, his order is kept.
- **"Fits" is read for each name of the order, not for the order as a whole.** An order of two
  names where one fits no task would otherwise open and start when the other lands, and drop the
  name that fits none: the case criterion 1 forbids. So criterion 5's "one task or more" is the
  tasks one name fits, and the chart's "one or more" branch is taken only when every name fits.
  His answer for one name applies to that name alone: a "no order" for one name never drops a name
  that fits, since nobody asked him about it ("A task order in his words stays"; decision 7 of the
  task, the gate's pick of question 2 of the talk).

## What it will not verify

- The open's question in a live session: the open is a stage text, and its test is a real task.
- The night's path: out of scope (decision 2 of the task).
