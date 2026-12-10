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
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_away.py` in `tests/unit/owner/test_away.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_mac_read.py` in `tests/unit/owner/test_mac_read.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_ask.py` in `tests/unit/asks/test_moved_ask.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_away_move.py` in `tests/unit/addons/outside/test_away_move.py`, `tests/fakes/mac.py`
2. When this Mac's screen stays locked for 1 minute, the open questions move the same way, even when the last key or mouse input came less than 10 minutes before.
   1. The owner answers the first of three questions of gift-note-in-export's interview.
   2. He locks the screen at 14:00.
   3. At 14:01 the screen is still locked.
   4. Within one pass, the two open questions are in the thread gift-note-in-export.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_away.py` in `tests/unit/owner/test_away.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_mac_read.py` in `tests/unit/owner/test_mac_read.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_ask.py` in `tests/unit/asks/test_moved_ask.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_away_move.py` in `tests/unit/addons/outside/test_away_move.py`, `tests/fakes/mac.py`
3. One pass moves every task that waits in a talk, with one message for each task, never one message for each question.
   1. The task gift-note-in-export waits on a page of three questions; the task invoice-dates waits on one question in its terminal.
   2. The Mac becomes idle.
   3. The same pass sends two messages: three questions in the thread gift-note-in-export, one question in the thread invoice-dates.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_ask.py` in `tests/unit/asks/test_moved_ask.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_away_move.py` in `tests/unit/addons/outside/test_away_move.py`, `tests/fakes/mac.py`
4. After a move, each question has one place, the Inbox: the page over the session is closed, and the session says one line with the thread's link and that the owner may type the answer there too.
   1. The questions of gift-note-in-export move to the Inbox.
   2. The line in the session of gift-note-in-export: "The questions moved to your Inbox while you were away: LINK. You may type your answer here too."
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_ask.py` in `tests/unit/asks/test_moved_ask.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_session.py` in `tests/unit/asks/test_moved_session.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_moved_ask_link.py` in `tests/unit/board/views/test_moved_ask_link.py`
5. Lem takes the first answer the owner gives to a moved question, in the Inbox or in the session; when he answers it again in the other place, Lem says which answer stands and that he changes it by saying so in the session.
   1. The owner answers question 2 of gift-note-in-export on his phone at 14:20.
   2. The task takes that answer.
   3. At 14:40 he types another answer to question 2 in the session. Lem does not take it again, and says that the Inbox answer of 14:20 stands and that he changes it by saying so in the session.
   4. An answer typed in the session first closes the question in the Inbox, so it cannot be answered there.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_ask.py` in `tests/unit/asks/test_moved_ask.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_session.py` in `tests/unit/asks/test_moved_session.py`
6. Nothing moves back when the owner is back: a moved question stays in the Inbox until he answers it, in the Inbox or in the session, and the talk asks nothing new while it waits.
   1. The questions of gift-note-in-export moved to the Inbox at 14:11.
   2. The owner unlocks the Mac at 15:00 and has not answered.
   3. The three questions stay in the Inbox, and the session asks no new question of the interview.
   4. He answers them in the session at 15:02.
   5. The next question of the interview, at 15:05, opens on a page over the session.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_ask.py` in `tests/unit/asks/test_moved_ask.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_session.py` in `tests/unit/asks/test_moved_session.py`
7. The questions of a task whose session another Mac shows in a window do not move: the Mac the task runs on cannot tell whether the owner sits at the Mac that shows it.
   1. The task reports-export runs on the Mac mini, and the owner sees its session in a window on his MacBook.
   2. The Mac mini's screen is locked.
   3. The questions of reports-export stay in its session.
   4. The owner closes that window. At the next pass the Mac mini is still idle, and the questions move to the Mac mini's Inbox.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_away_move.py` in `tests/unit/addons/outside/test_away_move.py`, `tests/fakes/mac.py`
8. A move that fails leaves each question where it was, the next pass tries again, and the failure shows once on the board and in the board server's log, not once for each pass.
   1. The Mac is idle, and the Inbox does not answer.
   2. The page over the session of gift-note-in-export stays open, and nothing of it is in the Inbox.
   3. The board shows "The questions of gift-note-in-export could not move to the Inbox: WHY", and the log has one line for it.
   4. The passes after it try again, and add no line while the failure stays the same.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_moved_ask.py` in `tests/unit/asks/test_moved_ask.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_away_move.py` in `tests/unit/addons/outside/test_away_move.py`, `tests/fakes/mac.py`
9. The board server's log, `serve.log` in Lem's home folder, has one line for each move, with the task, the number of questions, the idle time it read and whether the screen was locked.
   1. `lem serve: shop: moved gift-note-in-export (3 questions) to the Inbox: no input for 612 s, screen not locked`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_away_move.py` in `tests/unit/addons/outside/test_away_move.py`, `tests/fakes/mac.py`
10. The ruling "A question of a task has one place" says that the questions of a talk move once to the Inbox when the Mac the task runs on is idle and no other Mac shows its session, and that nothing moves back.
   - no test: a sentence of docs/rulings/rulings.md, which no test can hold as a criterion; tests/unit/guides checks the list's form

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
     order, each open question of each open ask of the task placed in the session but the ask
     of a change of his (`Ask.change`), which is no talk's and stays there, and the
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
   The build repairs the five cases the plan talk found in this design (question 1 of "## Plan
   talk", a to e: a lost receipt before an unsent withdrawal, a page decision printed before the
   receipt's write, the order hold a moved question carries, a receipt with too few keys, and a
   moved ask that carries the criteria and other questions), each with a test that fails before
   its repair (decision 12 of the task, the gate's pick).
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
   pass tries it again in the same order (decision 14 of the task, the gate's pick: a call to the
   local Inbox took 4.3 to 11.3 ms against the pass's 10 s). Write one line to `serve.log` for each move, with the task, the number of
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
   in the Inbox that no session read yet. The criteria's typed yes or no reads the criteria ask's
   thread first the same way (`src/lem/app/criteria/answer_yes.py`, `taken`, and the typed No of
   `lem criteria change`), since a moved ask can carry the criteria's question (decision 13 of the
   task, the gate's pick). A second answer to a moved question, after the first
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

## Plan talk

Who argued the plan: the reviewer, Codex, seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`
(its pane's status line: "GPT 6.2 Sol high"), the one reviewer that sat; and the defender,
Claude Code (its pane's status line: "Opus 5.5 high"). Six turns over ten questions; the turns
are in the task directory's `talk-turns.md`.

The list, as the reviewer gave it, and how each question ended:

1. **A retry after a lost receipt sends another body under the same key** (task 2). A design
   choice. The defender's repair (68d78fcb8) changed the decision: one moved ask for each task,
   frozen before its send, settled by its receipt (decision "A move is a moved ask"); the reviewer
   called it at the cause, then found five issues in its new text, each confirmed in the code:
   (a) a moved ask withdrawn unsent after a lost receipt leaves an open message in the Inbox
   (`kept.unsent`); (b) a page decision printed before the receipt's write is discarded once the
   record says `stopped` (`page_wait.program_ended`); (c) the receipt step cannot tell which
   order hold the moved question carried, or its answer (`model/task/read.py`); (d) a receipt with
   too few keys is written before `send.sent` refuses it, after the originals were withdrawn
   (`made.received`); (e) a moved ask that carries the criteria and an interview question goes
   whole down the criteria path (`took_inbox.one_ask`, `criteria_read.answer_of`). No refutation
   closed them. Kept: the moved ask, with the freeze, the receipt's write, the unsent withdrawal
   and the `ask-moved` refusal. Reversed: flip each open talk ask to the Inbox and send its open
   questions at the send, with questions 1, 2, 4 and 6 against it. The gate took A, the kept
   decision (decision 12 of the task: criterion 3 and the key contract), and the build repairs
   a to e inside it (task 2).
2. **An answer given during the send** (task 2). A design choice, under the decision of
   question 1.
3. **The first answer after a move** (task 4). A design choice. The repair (7467a6b89): a typed
   answer on an ask with a receipt reads its thread first and refuses while the Inbox holds his
   sent answer; the reviewer: a layer over "the first write wins" (`answering.answered_one`).
   It held: the criteria's yes path (`app/criteria/answer_yes.py`, `taken`) has no such read, so a
   No on the phone can lose to a later typed Yes while the reply waits for its session; and the
   read happens when the command runs. Defender: both cases need two answers on two devices
   within the window before a live session takes the reply (`asks.wake_live`, a pass every 10 s).
   Reviewer: no rule bounds that window (`asks.acted` may stop before the wake, and agterm's
   mail waits for the end of a turn). The gate took the guard widened to the criteria's typed
   yes or no (decision 13 of the task: criterion 5, with the criteria a moved ask may carry; task 4).
4. **The request's and the order's holds** (task 2). A design choice, under the decision of
   question 1; the moved ask's question carries the hold's words, and the order's line keeps its
   question's words.
5. **The move's place in the server's pass** (task 3). A design choice. The repair (02f501539):
   the move is the pass's first step, with no gate of the Inbox's door and no hold age; the
   reviewer: at the cause. It held: a task the first pass made no call for has no turn promised on
   the next (`effects.ordered` puts unreached delivery calls first, not moves), and several slow
   sends can spend the 10 s (`door.SECONDS`). Defender: a slow Inbox fails each move with its own
   line (criterion 8); no record shows a local send near 10 s. Reviewer: unmeasured either way.
   The gate took the kept decision with the same order on the next pass (decision 14 of the
   task: a local Inbox call took 4.3 to 11.3 ms in ten reads; a send was not timed).
6. **One message for each open ask** (task 2). A design choice, under the decision of
   question 1.
7. **The page's stop and the session's notice** (tasks 3 and 4). A design choice. The repair
   (02f501539): due stops and withdrawals run for a live session too, and a wake follows each
   receipt; the reviewer: a layer over the split of `addons/inbox/asks.py` (`one`). It held: a
   wake that gets no reply in time is not recorded (`app/sessions/waking.py`, `sent`), and
   nothing tells the session again, while criterion 4 asks for the link there. Defender: Lem's
   `serve.log` holds 62 wake lines from 2026-12-09T01:54Z and no failed wake, and the owner's
   word of 2026-12-02 is that agterm is never down. The gate took the kept decision with no
   resend of the wake (decision 15 of the task: criterion 4, the log, and the ruling that a new
   mechanism names the act of Lem's that does harm without it).
8. **The explainer of a moved page** (task 2). Settled by the repair (68d78fcb8): the moved ask
   attaches each explainer and the criteria's copy, as an Inbox ask does
   (`explaining.attached`, `criteria_ask.copy_of`). Settled by the two, not checked by the review.
9. **The board's link and onboarding's texts** (tasks 4 and 5). Settled by the repair
   (c39c1acb6): task 5 makes the panel take the thread of an open Inbox ask's receipt, and task 4
   corrects `skills/lem/stages/init.md` and `skills/lem/assets/handover.html`. Settled by the two,
   not checked by the review.
10. **The marks of the tests** (tasks 1 to 5). Settled by the repair (fc25b9267). Settled by the
    two, not checked by the review.

Mechanisms the repairs added, with the decision each sits on and the reviewer's word:

- the moved ask (freeze, receipt's write, unsent withdrawal, `ask-moved`): it replaced the
  decision to flip each ask; at the cause, with the five issues of question 1 open;
- the move as the pass's first step with no door gate: it replaced the planner's choice of
  "before the delivery"; at the cause, question 5 open;
- the Inbox read before a typed answer: a layer over "the first write wins"
  (`answering.answered_one`), question 3 open;
- the due stops for a live session and the wake after each receipt: a layer over the split of
  `addons/inbox/asks.py` (`one`), question 7 open;
- the panel's fallback to an ask's receipt: a layer over the delivery lookup of
  `board/views/panel/inbox.py` (`inbox_of`), cited by the ruling "Lem's board is the monitor";
  it stays.

Refused as unpriced: none from the reviewer. The defender refused one of its own: reading a page
decision printed between the receipt's write and the program's kill (question 2), whose input
is his first input after ten idle minutes landing in that window.

Raised, not argued: none.

What changed in the plan, by task: task 2 became the moved ask (questions 1, 2, 4, 6 and 8);
task 3, the pass's own step, took the rest of the old task 2 (questions 5 and 7); task 4 took the
Inbox read before a typed answer and the onboarding texts (questions 3 and 9); task 5, the board's
link, is new (question 9); each code task got its mark of the tests (question 10); the old task 4
is task 6.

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
