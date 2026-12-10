# A talk moves to the Inbox when the owner is away from the Mac

careful: yes, because the change moves a question of the owner to another place by itself (the topic "A decision that is the owner's is taken without him": an answer lost or taken twice) and rewrites his ruling that a question has one place and none moves by itself (the topic "A change bends a ruling of the owner"), which Part 6 of his plan of 2026-12-07 changes in his words.

Part 6 of `.claude/reviews/2026-12-07/plan-one-contract.md`, which the owner approved on 2026-12-07.
His words: "Being away from computer and away from agterm are two different things. We want to
move disucssion to inbox when I am away from computer." And: "Ok, we can battle test it and adjust
when needed."

## Acceptance criteria

Size: full, because the change reaches the board server's Inbox pass, the record of the owner's questions, the page over a session, the session's texts and a ruling.

1. When nobody used this Mac's keyboard or mouse for 10 minutes, Lem moves the open questions of each task that waits for the owner in its session to that task's thread in this Mac's Plannotator Inbox, which he reads on his phone, and closes the page over the session.
   1. The task gift-note-in-export waits in its interview: a page over its session holds three questions.
   2. Nobody touches the Mac's keyboard or mouse for 10 minutes.
   3. Within one pass of the board server (about 10 seconds), the page closes, and the thread gift-note-in-export in the Inbox holds one message with the three questions.
2. When this Mac's screen stays locked for 1 minute, the open questions move the same way, even when the last key or mouse input came less than 10 minutes before.
   1. The owner answers the first of three questions of gift-note-in-export's interview.
   2. He locks the screen at 14:00.
   3. At 14:01 the screen is still locked.
   4. Within one pass, the two open questions are in the thread gift-note-in-export.
3. One pass moves every task that waits in a talk, with one message for each task, never one message for each question.
   1. The task gift-note-in-export waits on a page of three questions; the task invoice-dates waits on one question in its terminal.
   2. The Mac becomes idle.
   3. The same pass sends two messages: three questions in the thread gift-note-in-export, one question in the thread invoice-dates.
4. After a move, each question has one place, the Inbox: the page over the session is closed, and the session says one line with the thread's link and that the owner may type the answer there too.
   1. The questions of gift-note-in-export move to the Inbox.
   2. The line in the session of gift-note-in-export: "The questions moved to your Inbox while you were away: LINK. You may type your answer here too."
5. Lem takes the first answer the owner gives to a moved question, in the Inbox or in the session; when he answers it again in the other place, Lem says which answer stands and that he changes it by saying so in the session.
   1. The owner answers question 2 of gift-note-in-export on his phone at 14:20.
   2. The task takes that answer.
   3. At 14:40 he types another answer to question 2 in the session. Lem does not take it again, and says that the Inbox answer of 14:20 stands and that he changes it by saying so in the session.
   4. An answer typed in the session first closes the question in the Inbox, so it cannot be answered there.
6. Nothing moves back when the owner is back: a moved question stays in the Inbox until he answers it, in the Inbox or in the session, and the talk asks nothing new while it waits.
   1. The questions of gift-note-in-export moved to the Inbox at 14:11.
   2. The owner unlocks the Mac at 15:00 and has not answered.
   3. The three questions stay in the Inbox, and the session asks no new question of the interview.
   4. He answers them in the session at 15:02.
   5. The next question of the interview, at 15:05, opens on a page over the session.
7. The questions of a task whose session another Mac shows in a window do not move: the Mac the task runs on cannot tell whether the owner sits at the Mac that shows it.
   1. The task reports-export runs on the Mac mini, and the owner sees its session in a window on his MacBook.
   2. The Mac mini's screen is locked.
   3. The questions of reports-export stay in its session.
   4. The owner closes that window. At the next pass the Mac mini is still idle, and the questions move to the Mac mini's Inbox.
8. A move that fails leaves each question where it was, the next pass tries again, and the failure shows once on the board and in the board server's log, not once for each pass.
   1. The Mac is idle, and the Inbox does not answer.
   2. The page over the session of gift-note-in-export stays open, and nothing of it is in the Inbox.
   3. The board shows "The questions of gift-note-in-export could not move to the Inbox: WHY", and the log has one line for it.
   4. The passes after it try again, and add no line while the failure stays the same.
9. The board server's log, `serve.log` in Lem's home folder, has one line for each move, with the task, the number of questions, the idle time it read and whether the screen was locked.
   1. `lem serve: shop: moved gift-note-in-export (3 questions) to the Inbox: no input for 612 s, screen not locked`
10. The ruling "A question of a task has one place" says that the questions of a talk move once to the Inbox when the Mac the task runs on is idle and no other Mac shows its session, and that nothing moves back.

## How it works

```mermaid
flowchart TD
  A["A pass of the board server, every 10 seconds"] --> B{"No input for 10 minutes, or the screen locked for 1 minute?"}
  B -->|"no"| Z["Nothing moves"]
  B -->|"yes"| C{"A task waits in a talk, in a session this Mac shows?"}
  C -->|"no"| Z
  C -->|"yes"| D["Its questions go to its thread: one message for the task"]
  D --> E{"The Inbox took it?"}
  E -->|"no"| F["The questions stay in the session, and the board shows the failure once"]
  E -->|"yes"| G["The page closes, and the session says the thread's link"]
  G --> H["The first answer counts: in the Inbox or typed in the session"]
```

## What the code has today

Read in the worktree at 1cdc1ce84 on 2026-12-10:

- A question's place is set once, when it is written: `src/lem/model/asks/place.py` (`TALK`,
  `talk_on`, `hold_place_of`), applied by `src/lem/model/asks/placed.py`. Two fields carry it:
  `Ask.place` (`src/lem/records/asks.py:148`, `"session"|"inbox"`) for the interview's and the
  criteria's asks, and `OwnerHold.place` (`src/lem/records/holds.py`) for the request and the order,
  which have no ask record: the session asks those in its terminal.
- An ask with `place == "inbox"` and no receipt is sent by `kept.unsent`
  (`src/lem/model/asks/kept.py:41-49`). The board server sends such asks only for a task with no
  live session (`src/lem/addons/inbox/asks.py:78-88`, `src/lem/app/asks/carried.py`).
- A request or order hold whose place is `inbox` gets the server's own wait message
  (`src/lem/addons/inbox/source.py:105-113`, `shaped`).
- A running page ends from another process only by a kill of its Plannotator program:
  `Due(effect="stop")` (`src/lem/model/asks/owed.py:64-79`), run by `src/lem/app/asks/due.py:55-62`.
  The `lem ask page` process sees `stopped` on record and closes its own overlay
  (`src/lem/app/asks/page_wait.py`, `page.py:111-119`).
- An answer is recorded only while the question is `open` (`src/lem/model/asks/answering.py:76-92`);
  a typed answer of an Inbox ask owes a withdrawal (`src/lem/model/asks/answer_owes.py`).
- The Inbox turn of the board server runs every 10 seconds (`src/lem/addons/inbox/schedule.py:21`,
  `src/lem/cli/serve/inbox.py:47-59`, `src/lem/addons/inbox/workspace.py`).
- A session another Mac presents is known by `terminal.presented`
  (`src/lem/adapters/agterm_pages.py:78-81`).
- Nothing reads the Mac's idle time or its lock today: no `ioreg`, `HIDIdle`, `CGSession` or
  `ScreenIsLocked` in `src/`, `skills/`, `docs/` or `tests/`.
- On this Mac, `ioreg -c IOHIDSystem -d 4` gives `HIDIdleTime` in nanoseconds, and
  `ioreg -n Root -d1 -a` gives `IOConsoleUsers` with `CGSSessionScreenIsLocked` and
  `CGSSessionScreenLockedTime` (read 2026-12-10).

## Tasks

1. **The away rule and the Mac's read.** Tests first: the rule is a function of the idle time, the lock and the moment, and a red case of each limit tells the builder what to make. A pure rule in the model, `away(idle, locked_since, now)`,
   with the two limits as constants that name their source (the owner's plan of 2026-12-07, Slack's
   defaults, "a first try"): 10 minutes with no input, or 1 minute locked. An adapter behind a port
   reads `HIDIdleTime` and the console user's lock from `ioreg`; an `ioreg` that fails or gives no
   value is a read that failed, which the caller logs, and never an idle Mac. Serves criteria 1 and 2.
   Files: `src/lem/model/` (a module for the rule), `src/lem/ports/`, `src/lem/adapters/`, unit tests.
2. **The moved ask: one message for each task, kept before its send, settled by its receipt.**
   Tests first: the freeze, the receipt's write and the refusals are functions of a record, and a
   red case of each tells the builder what to make. A move is two writes of the task's record, each
   under the task's lock, with the send between them (decision "A move is a moved ask").
   - **The freeze** puts one new ask in the Inbox place, the moved ask. Its questions are, in their
     order, each open question of each open ask of the task placed in the session, and the
     question of a request or an order hold of a talk, in the words of the hold's line. Its text
     is stored as `lem ask put` stores an ask (its file, its digest, its blocks checked as
     `inbox_blocks` reads them), under its own idempotency key. It attaches each explainer of the
     asks it carries and, when it carries the criteria's question, the copy of the criteria, as an
     ask placed in the Inbox attaches them (`explaining.attached`, `placed.criteria_kept`), and the
     criteria's wait is bound to its question. A new key beside the old ones, `moved_from`
     (default empty), names for each of its questions the question it carries (`ASK/N`, or the
     hold's `on`). The freeze changes nothing else: the asks it carries stay open in the session,
     a page over the session stays, and the hold keeps its place. Every send of the moved ask, by
     the server, by `lem ask show` or again after a failure, sends that stored text with that key,
     so a send whose receipt was lost returns the first message (`send.py`, `idempotency_key`;
     `tests/contract/suites/plannotator.py`, the second send with the same key).
   - **The receipt's write** (`kept.received`) withdraws in the session each carried question that
     is still open, which owes the stop of each page of those asks that runs (`owed.settled`); and
     owes the withdrawal in the Inbox of each question of the moved ask whose carried question was
     answered between the freeze and the receipt, with the words of where that answer came from
     (`answer_owes.told`). So from the receipt on each question has one place, and an answer given
     in the session meanwhile is taken once and leaves the Inbox at once.
   - **A moved ask with no receipt** is withdrawn unsent when no question it carries still waits,
     and when a pass finds the Mac no longer away (task 3): its questions never left the session.
   - The read keeps the words of the order's question in its hold's line, as it keeps the
     request's (`src/lem/model/task/read.py`, `read_question.line_of`), so the moved ask asks
     what the terminal asked.
   - After the receipt, an answer typed to a carried question (`lem ask took --question ASK/N`)
     is refused with the key of the moved ask's question that carries it (`ask-moved`), so the
     session takes it there. The session takes the answer of a hold's question as it takes his
     typed answer to that hold, and its read clears the hold.
   Keep every record form that release 0.4.27 reads: `moved_from` is a new key with a default, and
   no closed `Literal` gains a value. Serves criteria 1 to 6. Files: `src/lem/model/asks/`,
   `src/lem/model/task/read.py`, `src/lem/app/asks/`, unit tests.
3. **The move, a step of its own in the board server's Inbox pass.** Tests after: where the step sits in the workspace's turn decides where its tests belong, beside the cases of `addons/inbox`. It runs at each pass of
   each workspace's Inbox turn, first, before the calls of `Delivery.run`, so that no earlier call
   spends the time it needs (`effects.due`); and whether or not the Inbox runs, so that neither
   `rules.can_send` nor the `look.door.running` gate before the asks' step hides a failed move. It
   reads away once for the pass (task 1). When away, for each task that runs with the owner, has a
   live session that this Mac shows (not `presented`), and waits in a talk with a question open in
   the session (an ask placed there, or a request or an order hold), with no move to wait for (the
   hold's own age, `rules.grown`, does not apply): when the Inbox does not run, the move fails with
   that why; else it freezes the task's moved ask when it has none (task 2), sends it as the
   server, and writes its receipt. A task whose moved ask has its receipt gets, at each pass while
   one is due, the run of the stops and withdrawals its asks owe (`due.ran`), also with a live
   session, since the asks' step runs them only for a task with no live session
   (`addons/inbox/asks.py`, `one`); so a stop that failed is run again until the page is gone.
   When the Mac is not away, a moved ask with no receipt is withdrawn unsent (task 2). A send that
   fails leaves the moved ask on record with no receipt and every question in the session, and the
   next pass sends it again with its key. Each failed move is one problem line of the pass, "The
   questions of SLUG could not move to the Inbox: WHY", one for each task, which the board shows
   (`src/lem/addons/inbox/delivery.py:113-115`, `src/lem/board/pages/joined.py`); the log writes
   it once for each change of its words, as `shown` does (`src/lem/board/duties/context.py:58-67`),
   never once for each pass. A task the pass has no time left for is such a line too, and the next
   pass reaches it. Write one line to `serve.log` for each move, with the task, the number of
   questions, the idle time and the lock (criterion 9). After each receipt, wake the task's session
   once with `lem: SLUG inbox` (`WakeWhy` `inbox`, a value that exists), whether a page ran or not,
   so that the session hears of the move when the page's stop failed or no page ran. Keep every
   record form that release 0.4.27 reads: a new value of a closed `Literal` in a record the old
   release reads is a change of form; check `WakeWhy` and the page's `Ended` before you add one, and
   use a value that exists when it says the same thing. Serves criteria 1, 2, 3, 7, 8 and 9. Files:
   `src/lem/addons/inbox/`, `src/lem/app/asks/`, `src/lem/cli/serve/inbox.py`, unit tests.
4. **The session's side.** Tests first: each line and refusal is a command's output from a record, and a red case of each tells the builder what to make. `lem ask page` that ends because its ask moved prints, as its `say`, the
   line of criterion 4 with the thread's link; `lem ask show` lists a moved ask with that line, so
   a session the server woke says it; the session says that line once, whether the page's end or
   the wake brought it; a page refused with `ask-in-inbox` says the same line.
   His typed words take the first answer he gave: `lem ask took --typed` with no `--reply`, on an
   ask the Inbox took (a receipt on record), reads its thread once (`inbox_read`) before it
   records anything, and refuses (`inbox-answer-first`) when the Inbox holds his sent answer to
   that question, with the fix to take that answer first (`lem ask show SLUG`); today it reads no
   thread for typed words (`took_typed.thread_of`), so a typed answer could beat an earlier one
   in the Inbox that no session read yet. A second answer to a moved question, after the first
   was taken, gets the line of criterion 5: which answer stands, and that he changes it by saying
   so in the session.
   The texts that a session follows say the new rule: `skills/lem/prompts/session.md` ("While the
   owner is needed", and the wake the task 3 sends), `skills/lem/harness/claude-code/ask-owner.md`,
   `skills/lem/stages/interview.md`, `skills/lem/stages/new.md`, `skills/lem/SKILL.md`, and what
   onboarding tells a new owner, `skills/lem/stages/init.md` ("The assumptions") and
   `skills/lem/assets/handover.html`, where each says that nothing of a talk goes to the Inbox
   when he leaves the Mac. Serves criteria 4, 5
   and 6. Files: `src/lem/app/asks/`, `src/lem/cli/ask/`, the stage texts named, unit tests.
5. **The board links the thread of a moved ask.** Tests first: `inbox_of` is a function of the record and the rows, and a red case of an ask with a receipt and no delivery entry tells the builder what to make. A row that waits links to its thread in the
   Inbox on the phone (the ruling "Lem's board is the monitor, and it is a view"), and today the
   task's panel finds the thread only in the server's delivery entries
   (`src/lem/board/views/panel/inbox.py`, `inbox_of`; `inbox_sent.py`, `sent_of`), which hold no
   ask: so `inbox_of` also takes the thread of the receipt of the task's open Inbox ask when no
   delivery entry names one. Serves criterion 4 on the board. Files: `src/lem/board/views/panel/`,
   unit tests.
6. **The ruling and the documents.** Change the bullet "A question of a task has one place" of
   `docs/rulings/rulings.md` to the rule of criterion 10, from his words in Part 6, with the day
   2026-12-07 kept and none added. Correct each docs page that says a talk never leaves the session:
   `docs/when-lem-needs-you.md` (lines 48, 61-62, 159), `docs/phone.md` (23-26, 68), `docs/board.md`
   (89-91), `docs/update.md` (60-61). The page about questions says that the board server reads
   the Mac's idle time and its lock, and nothing else of the keyboard or the screen (the newcomer's
   point in the personas' read). Build the site and look at each changed page at 375, 390 and
   430 px, a tablet's width and a desktop's. Serves criterion 10.

## Decisions of the plan

- **The move is the board server's, not the session's.** The server already runs the Inbox pass
  every 10 seconds and sends asks; a session that waits for his typing has no turn to run a timer.
- **A session that another Mac shows does not move; one that no Mac shows moves.** This Mac's idle
  time says nothing of the owner at another Mac; Lem knows no machines (his ruling of 2026-12-05),
  and `presented` is the only fact agterm gives, at the moment of the pass. A session that no
  window shows is in front of nobody, so its questions move. Undo: drop the check in task 3.
- **No switch to turn the move off.** One persona asked for one; the Inbox binds 127.0.0.1, so
  the questions do not leave the Mac, and a switch is a key for every developer to learn
  (decision 10 of the task's record).
- **A move is a moved ask: one for each task, kept before its send, settled by its receipt.**
  A send's body is fixed by its key (`tests/contract/suites/plannotator.py`, a second send with
  the same key and another body is refused), so the message is written on record before it goes,
  as every ask is (`app/asks/send.py`, "The ask and its idempotency key are on record before the
  send"), and only the receipt moves the questions, as the owner's "nothing is in two places"
  asks. One ask for the task, not one for each open ask, since the interview may hold two open
  asks at once (`skills/lem/stages/interview.md` step 2, a scout's fact asked as it comes) and the
  owner asked for one message for each task. Undo: send each open ask as it is, and accept a
  second message for a task that holds two.
- **The limits are constants, not settings.** The plan calls them a first try, and the log gives
  the count that a later change reads; a setting is a key for every developer to learn. Undo: a
  settings key in a later task.
- **No push-less send.** `plannotator inbox --help` (read 2026-12-10) shows no option on
  `send_message` that sends with no push; only a `steps` update "notifies no one". Each message of
  a pass may push. The report says so.

## Not verified

- A real lock and a real idle Mac against a live Inbox: the tests give the idle time and the lock
  as facts. The landing's journeys may run none of it.
