# One question, one place

careful: yes, because it reaches three of the owner's topics: "A task's record is lost or wrong" (a new key on every ask, and the ends of a page), "A decision that is the owner's is taken without him" (the picks of "go alone" and "busy" over an open page, and where his yes to the criteria is asked), and "A change bends a ruling of the owner" (the ruling bullet on focus, and the place of each question).

## Acceptance criteria

Size: full, because it changes where every question of a task goes, the asks' records, the server's own messages, the board's text, and the texts that say where the owner answers.

1. In a talk, a question of a task waits only in its session, and the task's Inbox thread gets nothing of it, now or later. A talk is a task that runs with the owner (no "go alone", no "busy") while its request, its order, its interview or its criteria wait for his answer: also when the board's server opened its session, when the criteria are asked again after a change, and for a task of the night that his "with me" took back.
   1. The task gift-note runs with the owner and is in its interview; the server opened its session from the queue.
   2. Its session asks "Keep the empty cell for a missing note?" with a bare Yes and No: it is one line in the terminal.
   3. Its next ask holds three questions with context: it is one Plannotator page over the session.
   4. The Inbox thread gift-note gets no message for either, also after `lem ask show` and after the server's next look; an unclear request or order of a task with him is asked in its session too, and the server sends no message for it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_place.py` in `tests/unit/asks/test_place.py`, `tests/unit/asks/world.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_hold_place.py` in `tests/unit/owner/test_hold_place.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_asks.py` in `tests/unit/addons/outside/test_inbox_asks.py`, `tests/unit/asks/world.py`
2. In a talk, the criteria for the owner's yes are asked in the session only, with no Inbox message and no attached copy of `criteria.md`: the set of the standard track is one page over the session, and the one criterion of the fast track is one line with a bare Yes and No. His yes or his note on that page, or typed in the session, is his answer, and his typed yes closes the open page. The owner leaves the Mac with the criteria of gift-note open: they wait in the session, and nothing moves them to the Inbox.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_place.py` in `tests/unit/asks/test_place.py`, `tests/unit/asks/world.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_page_typed.py` in `tests/unit/asks/test_page_typed.py`, `tests/unit/asks/talk_pages.py`, `tests/unit/asks/pages.py`, `tests/unit/asks/world.py`
3. Past the owner's yes, in a task that runs with him, a question of the task's session goes to the task's Inbox thread only: no page opens and no question is asked at the Mac. In the session it is one line that shows the question itself, the thread's link, and that he may type his answer there. After "go alone" or "busy" no question is asked at all: each takes its recommended option, logged, as today.
   1. The criteria of gift-note are approved, and its session needs his answer to a question after his yes: "May the export keep the old column name for one release?"
   2. The thread gift-note has the question; no page opens over the session, also when the owner looks at that session.
   3. The session shows one line: the question, the thread's link, and "or type your answer here".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_place.py` in `tests/unit/asks/test_place.py`, `tests/unit/asks/world.py`
4. The server's own questions of a task (a breaker, a plan to read, a merge that calls the owner, a blocked task) go to the task's Inbox thread only. The session shows one line, written when the thing happens and not later: what it is in plain words, the thread's link, and that he may type his answer there; it asks nothing more.
   1. The build of price-rounding trips breaker 1, because the next step would delete the old price table.
   2. The session shows at once: "Breaker 1: the next step deletes the old price table. Answer in the Inbox (link), or type your answer here."
   3. The server sends breaker 1 to the thread price-rounding; the session shows no page and no second question.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_breaker_line.py` in `tests/unit/criteria/test_breaker_line.py`, `tests/fakes/served.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_fact_question.py` in `tests/unit/task/test_fact_question.py`, `tests/fakes/served.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_seat_block_line.py` in `tests/unit/sessions/test_seat_block_line.py`, `tests/fakes/served.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_repair_line.py` in `tests/unit/landing/test_repair_line.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_thread_route.py` in `tests/unit/board/service/test_thread_route.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_plan_waits.py` in `tests/unit/task/test_plan_waits.py`, `tests/fakes/served.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_inbox_merge.py` in `tests/unit/landing/test_inbox_merge.py`
5. The one exception: the owner's words typed in the task's session answer an Inbox question of that task, and Lem withdraws the question in the Inbox (the server, at its next look, for its own questions). A typed "merge" merges only the commit that the Inbox question named, as today. He types "help: keep the old table and add a new one" in the session price-rounding while breaker 1 waits: his help is recorded from the terminal, and the thread shows breaker 1 as no longer asked.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_typed_merge_tip.py` in `tests/unit/landing/test_typed_merge_tip.py`
6. "go alone" or "busy", said while a page of a talk is open, ends the page, and each of its questions takes its recommended option, logged as a decision of Lem's; a question with no recommended option (one that asks for a name or a number) takes the session's own guess, logged the same way. Criteria that somebody else wrote stay with the owner under "busy": their page stays open. The owner has the interview page of gift-note open with two questions and types "busy" in another session: the page closes, the two recommended options are taken, and both are in the task's decisions.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_page_alone.py` in `tests/unit/asks/test_page_alone.py`, `tests/unit/asks/talk_pages.py`, `tests/unit/asks/pages.py`, `tests/unit/asks/world.py`
7. What served only the second place is gone: an Inbox answer to a question of a talk, the withdrawal of its Inbox copy, "answered before" between the page and the Inbox, `lem ask took --inbox` for a question of a talk, the later send of a talk's question that has no Inbox receipt, and the refusal of a talk's question when no Inbox runs. The end `stopped` of `lem ask page` stays only for a page that "go alone" or "busy" ended. The ask of a talk on gift-note is put while Plannotator's Inbox is down: it is asked in the session, and nothing refuses it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_place.py` in `tests/unit/asks/test_place.py`, `tests/unit/asks/world.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_page_report.py` in `tests/unit/asks/test_page_report.py`, `tests/unit/asks/talk_pages.py`, `tests/unit/asks/pages.py`, `tests/unit/asks/world.py`
8. A record of an ask that Lem 0.4.23 (`BEFORE`) wrote still reads, with its pages, its answers from the Inbox and its owed withdrawals, and a record the new code writes from it still holds each old key. A question of a talk that 0.4.23 already sent to the Inbox and that still waits can still be answered there after the update. An ask of 0.4.23 whose page ended `stopped` and whose answer came from the Inbox reads in the new Lem, and its next write keeps `receipt`, `due` and `source: "inbox"`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_old_asks.py` in `tests/unit/asks/test_old_asks.py`, `tests/unit/asks/pages.py`, `tests/unit/asks/world.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_hold_place.py` in `tests/unit/owner/test_hold_place.py`
9. Each text that says where the owner answers says one place for each question and the moment that decides it, and explains "go alone", "busy" and "the night" where it uses them: `skills/lem/harness/claude-code/ask-owner.md` (its sentence "No question falls back to a page or a line alone" is gone), `skills/lem/prompts/session.md`, each stage file and prompt that asks him, `docs/when-lem-needs-you.md`, `docs/phone.md`, the board's line "Answer in the task's session on the Mac, or in the Inbox", and the ruling bullet on focus in `docs/rulings/rulings.md`, which no longer says that a question of a talk waits in his Inbox. A search for "first answer counts" and "in the other places" in `skills/`, `src/lem/board/` and `docs/` outside `docs/plans/` finds no text that says a question waits in two places.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_one_place_ways.py` in `tests/unit/board/views/test_one_place_ways.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_one_place_answer.py` in `tests/unit/board/views/test_one_place_answer.py`

## How it works

The moment decides the place of each question.

```mermaid
flowchart TD
  Q["A question of a task"] --> A{"Did the owner say go alone or busy?"}
  A -->|"yes"| R["No question: the recommended option is taken and logged"]
  A -->|"no"| S{"Does his request, order, interview or criteria wait?"}
  S -->|"yes: a talk"| K{"One simple question?"}
  K -->|"yes"| L["A line in the terminal of the session"]
  K -->|"no, or the criteria"| P["One page over the session"]
  S -->|"no: past his yes, or the server's breaker, plan, merge, block"| I["The task's thread in the Inbox only"]
  I --> T["The session shows one line: the question, the link, type here"]
```

## Tasks

1. **The place of an ask.** One rule in the model gives each ask of a task its place: the session
   (a talk), the Inbox (every other case), or Lem's pick (the task goes alone, as today). A talk is
   criterion 1's: the task goes alone by no cause (`model/owner/alone.py`, `alone(...).alone` is
   false) and takes no night's path (`alone.night_path` is false), and its hold is the owner's on
   `request`, `order`, `interview` or `criteria`. `takes_options` alone cannot tell it: it is
   false for a night's task that still goes alone, whose shape holds go on without him
   (`model/owner/turns.py`, `goes_on`); after his "with me", `night_path` is false and the same
   task is a talk. A test holds both records. The server's own questions (task 3) and the
   criteria somebody else wrote under "busy" (task 2, `criteria_his`) are no asks of this rule:
   the chart of "How it works" draws the asks of a session, and those two go as tasks 2 and 3
   say, whatever the task's word. The rule is a function of the task
   and the machine's word, in `src/lem/model/asks/` beside `kind.py`, and `past_yes` keeps only
   its use for the whole-picture check of `checked.py`.
   - `lem ask put` and `lem ask put --criteria` write a talk's ask with the new key `place:
     "session"` on `Ask` (`records/asks.py`; default `"inbox"`, so each ask of the release before
     reads as one the Inbox took or owes), send nothing, call no `inboxes.running`, and attach no
     copy of `criteria.md`. Its `say` is the line's prompt alone for a line, and the `lem ask page`
     line for a page. An Inbox ask is sent as today, and its `say` is one line: the question
     itself, the thread's link, and "or type your answer here". For an ask of more than one
     question the line names each question by its number and its prompt ("Q1. May the export
     keep the old column name for one release? Q2. Keep the empty cell for a missing note?"),
     never the title alone, which `model/asks/checks.py`, `faults`, does not bind to any prompt;
     a typed answer names the question's number. A test holds an ask of two questions under a
     title that names neither. The whole-picture checks of a page past his yes stay.
   - The place is read in the write that records the ask, never before it: the change that
     `recorded.written` hands to `updated`, and the write of `criteria_ask.written`, read the
     task's word on the record they change and the machine's word (`alone_read.word()`) inside
     that write, and the go-alone checks of `put.put` and `criteria_put.asked_of_him` run again
     there. When the task takes options in that write, the ask goes on record already taken, its
     picks in the same write (`alone_picks.taken_from`), and the command says what `put_alone`
     says; the criteria's ask is refused there as `asked_of_him` refuses it today. So a "go
     alone" or a sweep of "busy" that ran between the first check and the write leaves no open
     ask of a talk, and one that runs after the write finds the ask on record and takes it.
     "busy" writes `busy.json` before its sweep (`app/owner/busy.py`, `busied`: "the marks in
     each repository, then the file, then the sweep"), so a write that reads no "busy" comes
     before the sweep of its task. A test puts an ask on a record whose word changes between the
     first check and the write, for both commands.
   - `kept.unsent` returns no ask whose `place` is `session`, so neither `lem ask show` nor the
     server's `carried.unsent` ever sends a talk's ask.
   - `lem ask page` refuses an ask whose `place` is `inbox`, with a code of its own and a fix that
     says the question waits in the Inbox, and the owner may type his answer in the session.
   - The server makes no message, now or later, for a `request` or `order` hold that was put in a
     talk (`addons/inbox/source.py`, `shaped`): the place of the hold's question is fixed by the
     moment it was put, as an ask's is, and a later word does not move it (criterion 1, "now or
     later"). The hold keeps that moment as a new key, `place` on `OwnerHold`
     (`records/holds.py`; `session` or `inbox`, default `inbox`, so a hold of the release before
     keeps its message), written in the write that puts the hold, from the task's state in that
     write: `session` when the task is a talk then (the rule above), `inbox` otherwise. `shaped`
     reads the key, never the timestamps: a sequence of "busy", "back" and "busy" again cannot
     move a hold (the ladder's gate, by the ruling "A question of a task has one place", decision
     of the plan talk's question 2). Such a hold waits in the session until he answers there, also
     after "go alone" or "busy"; a `request` or `order` hold put while the task already goes alone
     (an order that names no task Lem can tell, `stages/new.md`, step 1) keeps today's message in
     the Inbox. Tests: a `request` hold of a talk, then "busy", and no message after the server's
     next look; an `order` hold put after "go alone", and its message; an `order` hold put alone,
     then "back" and "busy" again, and its message stays; a hold of the release before with no
     key reads as `inbox`, and the record the new code writes keeps each old key.
   - Serves criteria 1, 2, 3, 7, 8. Files: `src/lem/records/asks.py`, `src/lem/model/asks/kind.py`
     (or a new module beside it), `src/lem/model/asks/kept.py`, `src/lem/app/asks/put.py`,
     `src/lem/app/asks/criteria_put.py`, `src/lem/app/asks/criteria_ask.py`,
     `src/lem/app/asks/page_start.py`, `src/lem/app/asks/send.py` (no send of a session ask),
     `src/lem/addons/inbox/source.py`, `src/lem/records/holds.py` and the writes of an owner's hold
     (`model/task/holds.py`), and their tests in `tests/unit/asks/` and
     `tests/unit/owner/`.
2. **A page's end, and "go alone" or "busy" over an open page.**
   - An answer typed in the session (`lem ask took --typed`, `lem criteria approve --source
     typed`, `lem criteria change --typed`) to a talk's ask closes its open page. The page's record
     ends `stopped`, as every close of Lem's does today (`owed.stopped`), so a `lem ask page` of
     Lem 0.4.23 that still runs after the update reads it as it does today
     (`page_wait.program_ended`); `lem ask page` reports `answered` and says that the answer came
     typed in the terminal.
   - Every command that ends the criteria's wait with his word typed in the terminal answers each
     criteria's ask of that wait and closes its page in the same write, as the `--question` forms
     do today (`app/criteria/answer_asks.py`, `with_asks`): also `lem criteria change SLUG
     --typed --words NOTE` with no `--question` (`cli/criteria/change.py`, `run`, which goes to
     `app/criteria/typed.py`, `typed`) and his yes as `lem criteria approve SLUG --file FILE
     [--shown DIGEST]` (`cli/criteria/approve.py`, `run`). `--small`, `--read` and `--alone` are
     no word of his and change nothing here. A test runs each of the two plain forms with a
     criteria page that runs, and finds its question answered from `typed` and the page's close
     reported as `answered`.
   - The record and the report part (the ladder's gate, by `AGENTS.md`'s two releases and
     criterion 7, decision of the plan talk's questions 4 and 8). The page's record keeps today's
     ends: his pick or note `answered`, his close `dismissed`, and `stopped` for every close Lem
     makes, so Lem 0.4.23 reads each record and each of its processes that still runs ends as
     today. What `lem ask page` reports (`app/asks/page.py`, `Paged.ended` and its `say`) is
     JSON output, no record, and it reports by cause, read from what is on record beside the end
     (the answers' `source`, the questions' `went_alone` and state); its type is its own, with
     one value the record never holds:
     - his pick or his note on the page: `answered`, "The owner answered on the page.";
     - his close with no answer: `dismissed`, as today;
     - an answer typed in the terminal, or (an old ask) from the Inbox: `answered`, "The owner
       answered in the terminal (or the Inbox), and Lem closed the page.";
     - "go alone" or "busy": `stopped`, "The task goes alone, and Lem took the picks: lem
       decisions list SLUG."; on the criteria's page, which takes no pick, "The task goes alone,
       and the criteria go to the approval without the owner, which lem decisions list SLUG shows
       once it is made." This is the only report of `stopped` (criterion 7);
     - `lem ask close` of a parked or dropped task, or the criteria asked again over a page that
       runs: `withdrawn`, "Lem withdrew the questions, and closed the page.";
     - agterm did not show the page (`page_shown.not_shown`): no end is reported, since the
       command refuses; the record keeps `stopped` for `page_wait`, and the refusal says why.
     A test of `lem ask page` holds each of these, and one more: a record the new code wrote for
     each cause holds only an end of `records/ask_steps.py`'s `Ended`.
   - "go alone" or "busy" ends a talk's open page with `stopped` and takes each question's
     recommended option (`alone_word`, `alone_picks`), as today. A talk's ask has no receipt, so
     `owed.settled` writes no `held_withdrawal` for an ask whose `place` is `session`, and no
     withdrawal is due for it. A pick with no option still waits for the session's own guess,
     logged as a decision of Lem's (`Went.picks`), and the stage text says so (task 4).
   - The criteria's page has no recommended option (`model/asks/criteria_text.py`, `text_of`), so
     its "recommended option" under criterion 6 is the approval without him that go-alone built:
     "go alone", or "busy" on criteria that are not `criteria_his`, ends the page `stopped` and
     withdraws its ask with no pick (`alone_picks.taken_from`, which skips the criteria's ask, and
     `guesses.due`, which owes no guess for it), and the session then runs the personas' read of
     those criteria and `lem criteria approve SLUG --file FILE --alone`, as a task that goes alone
     does today. `approve.approved` writes the approval (`by: alone`) and a `CriteriaNoted` event,
     and no decision; criterion 6 asks for one ("logged as a decision of Lem's"). So `--alone`
     over criteria whose ask a "go alone" or a "busy" withdrew also logs, in the same write, a
     decision of Lem's: "the criteria as written, approved without the owner", with the why "the
     task goes alone: ask ID" (the ladder's gate, by criterion 6, decision of the plan talk's
     question 7). The stage text says it (task 4), and a test ends a talk's criteria page with
     "go alone", finds the ask withdrawn with no pick and the criteria still waiting for
     `--alone`, then runs `--alone` and finds the approval and the decision in one write. Files:
     `src/lem/model/criteria/approve.py` and its test.
   - Under "busy", the criteria of a request somebody else wrote stay open (`criteria_his`), and a
     page of them stays open.
   - An answer from any place still closes each other page of its ask that runs
     (`answer_owes.owes`, which calls `owed.stopped` for every source), with the record's end
     `stopped` as today: no new page opens for an Inbox ask, but a page that Lem 0.4.23 opened for
     an ask that it also sent can still be open after the update, and his answer on the phone
     closes it. A test holds that case: an old ask with a page that runs and a receipt, his Inbox
     reply, the page's record ends `stopped` with its stop due, and `lem ask page` reports
     `answered`.
   - What served only the second place goes: the `stopped` end of `lem ask page` that says "The
     owner answered elsewhere", and each branch that binds a page's answer to an Inbox reply of
     the same question. The late-reply logic stays for
     the one exception (an answer typed in the session to an Inbox question, then a late reply in
     the Inbox): it is source-agnostic, and a record of the release before still needs it.
   - A test reads an ask record of the release before with a page that ended `stopped`, an answer
     of `source: "inbox"`, a `receipt` and a `due` withdrawal, takes one step on it, and finds each
     old key in the record it writes (criterion 8, beside the two old-record tests that exist).
   - Serves criteria 2, 6, 7, 8. Files: `src/lem/model/asks/owed.py`,
     `src/lem/model/asks/answer_owes.py`, `src/lem/model/asks/criteria_asks.py`,
     `src/lem/app/asks/page.py`, `src/lem/app/asks/page_wait.py`, `src/lem/app/asks/page_stop.py`,
     `src/lem/app/asks/took_typed.py`, `src/lem/model/asks/unread.py`, `src/lem/model/asks/late.py`,
     `src/lem/app/criteria/answer_asks.py`, and their tests (`test_took.py`, `test_page.py`,
     `test_late_reply.py`, `test_show.py`, `tests/contract/test_ask_page.py`,
     `tests/unit/owner/test_busy.py`, `test_go_alone.py`, `test_lem_takes_options.py`).
3. **The server's own questions: the Inbox only, and one line at once.**
   - The command that puts a task in such a wait says, in its `say`, the one line of criterion 4:
     what it is in plain words, the link to the task's thread, and "or type your answer here".
     These are `lem decisions breaker` (a breaker), the lead's move to `planned` with the line
     "the owner reads the plan" (a plan to read), the record of a merge review that calls the owner,
     and the commands that write a `blocked` hold from a session. The builder lists each command it
     changed, and each source of the four waits it found that no session writes, in its report.
   - The wait for one more fact after a bug was not reproduced (`stages/investigate.md`, step 4;
     `model/task/investigation.py`, `investigated`, the hold `owner: fact`) is such a wait too:
     the server's message is its one place, and it carries the question itself.
     `lem task investigated SLUG ... --call not-reproduced` takes `--question TEXT` (each try in
     a few words and the one fact asked), required with that call, and the hold's line is
     `the investigation waits for one more fact: TEXT`, which the server's message shows
     (`addons/inbox/body.py`, `common`, `hold.line`); the command's `say` is the one line of
     criterion 4, and the session asks nothing in the terminal. The flag's four things: it
     prevents a question in two places (the exact words in the terminal, a bare "waits for one
     more fact" in the Inbox); the input is any bug the investigator could not reproduce, which
     is realistic; without it the Inbox holds a question with no words, or the session asks it a
     second time. A test records a not-reproduced call and finds the question in the hold's
     line; `investigate.md` joins the files of task 4.
   - A wait that the server writes with no session to take a reply (the refused cleanup of a
     landed task, `app/landing/clean_server.py`, `kept`, and its row of
     `model/owner/waiting.py`, `unclean_rows`; the `session`, `stopped` and `after_dropped`
     rows) asks nothing: it is the Inbox's note of today (`addons/inbox/payload.py`, `noted`),
     with what the owner does himself (`lem land clean SLUG`, the worktree), and no line, since
     no session is there to write one. It is in one place already, and this task leaves it as it
     is.
   - The link is the board's own address for the task's thread, `BOARD/inbox/SLUG`, which the
     board answers with a redirect to the task's thread at the Inbox's address the viewer reaches.
     It does not take the panel's rule (`board/views/panel/inbox.py`, `inbox_of`, which shows no
     link while the record has no `tailnet_url` or no row of the task waits): it finds the
     task's thread in the server's Inbox record by the slug alone, from any message of the task
     with a `thread_id`, row or no row; a local viewer at the Mac goes to `record.url`, and a
     viewer through the door, or a joined board's, goes to `tailnet_url`. With no thread in the
     record and a wait of the owner's on the task, it answers a short page that says the message
     is on its way and to reload; with no thread and no wait of his (the server withdrew the last
     question, `addons/inbox/delivery.py`, `withdraw`, which drops its entry), a short page that
     says nothing of the task waits for the owner now (the ladder's gate, by criterion 4, which
     asks for "the thread's link", decision of the plan talk's question 10); with a thread but no
     address the viewer reaches (no `tailnet_url` for a viewer through the door, an Inbox that does
     not run) it answers a short page with the reason, in the words of `closed`. A test holds a
     local viewer with a local Inbox and no `tailnet_url`, and a thread whose row is gone. The command cannot give the thread's own link: the server sends the message only when
     the session's turn ended (`model/owner/held.py`, `hold_rows`) and one look later, and the
     Inbox gives a thread its id only with its first message.
   - The owner's typed answer to such a question stays the one exception: it is recorded from the
     terminal, and the server withdraws the question at its next look, as it does today for a wait
     that no longer waits. A typed "merge" merges only the commit the Inbox question named
     (`model/landing/merge_asked.py`), as today (criterion 5). The line of a merge that calls him
     names the whole tip of the merge review the command records. His typed "merge" is
     `lem land merge SLUG --by owner --tip TIP` with TIP the tip of the merge question the Inbox
     holds now, the server's sent record of the task's merge row (`Sent.tip`,
     `board/views/inbox_read.py`), which `lem land next SLUG` prints beside the proposal (the
     builder adds it when no command prints it yet). While the server still holds the newer
     row for its explainer (`addons/inbox/explaining.py`) the Inbox shows the older tip's
     question, `merge_asked.tip_why` refuses that tip, nothing merges, and the session says in
     one line that the question of the newer tip reaches the Inbox soon and he may type "merge"
     again then; with no merge question in the Inbox yet, the session says the same and passes
     nothing. A refusal of the proposed tip that is kept (GitHub refused his merge) is the one
     case with no question: the server sends the refusal as a note (`addons/inbox/merges.py`,
     `review_of`), so `lem land next` prints the proposed tip as the one his typed "merge"
     passes (`model/landing/typed_tip.py`), and his word merges it, as today. A test holds each
     of these cases, and one more: a typed merge after a newer review's line, while the Inbox
     still holds the question of the older tip, merges nothing (the ladder's gate, by
     criterion 5, decision of the plan talk's question 1).
   - The board's line "Answer in the task's session on the Mac, or in the Inbox"
     (`board/views/panel/ways.py`, `asked_way`) says one place by the moment: the session for a
     talk's wait, the Inbox with the typed exception for the rest.
   - Serves criteria 4, 5, and the board's part of 9. Files: `src/lem/cli/decisions/breaker.py`
     and its app module, the planned and blocked moves in `src/lem/app/tasks/`, the merge call in
     `src/lem/app/landing/`, a new route under `src/lem/board/` and its view, `src/lem/board/views/
     panel/ways.py`, `src/lem/board/views/panel/inbox.py`, `src/lem/cli/task/investigated.py`,
     `src/lem/model/task/investigation.py` and its app module, and their tests.
4. **The texts of where the owner answers.** Each text that says where he answers says one place
   for each question and the moment that decides it, and explains "go alone", "busy" and "the
   night" where it uses them.
   - `skills/lem/harness/claude-code/ask-owner.md`: a talk's ask is a line or a page in the session
     and nothing else, with no Inbox and no refusal when the Inbox is down; an ask past his yes goes
     to the Inbox only, with its one line; the typed answer is the one exception; the sentence "No
     question falls back to a page or a line alone" goes; "A page's end" loses "he answered
     elsewhere"; "Who sends" and `lem ask show` lose the later send of a talk's ask; the criteria's
     ask in a talk has no copy attached.
   - `skills/lem/prompts/session.md` ("While the owner is needed", "the first one closes it in the
     other places"), `skills/lem/SKILL.md` (line 30, "or in its thread in his Inbox"),
     `skills/lem/harness/claude-code.md` (`mark-waiting`), `skills/lem/harness/README.md`, and each
     stage and prompt that asks him: `stages/interview.md`, `new.md`, `investigate.md`, `init.md`, `breaker.md`
     ("the first answer counts"), `correct.md`, `plan.md` (step 3: the plan to read is the Inbox's,
     with no page at the Mac), `land.md`, `feature.md`, `status.md`, `prompts/landing.md`.
   - `docs/when-lem-needs-you.md`, `docs/phone.md`, `docs/board.md`, and the ruling bullet on focus
     in `docs/rulings/rulings.md` (line 230), which no longer says that a question of a talk waits
     in his Inbox; his yes to criterion 9 is his yes to those new words.
   - The search of criterion 9 (`first answer counts`, `in the other places`) in `skills/`,
     `src/lem/board/` and `docs/` outside `docs/plans/` finds no text that says a question waits in
     two places; the builder reports the search's output. A backlog item that the search finds is
     read: one that this change makes moot leaves by the item format's `git rm`, and one that still
     holds keeps its defect and loses the sentence of two places.
   - Serves criterion 9. Files: the ones named above. No test: a stage file's test is a real task;
     the docs are built once with `zensical build --clean`, and each chart that changes is drawn on
     the built site.
5. **The sweep.** A fresh builder reads the diff of tasks 1 to 4 against criterion 7 and the list of
   paths that served only the second place, removes each one left (a function no caller reaches, a
   refusal code no command raises, a branch of a `Literal` no write produces, a test of a removed
   path), keeps each value of a `Literal` that a record of the release before can hold, and reports
   the removals with numbers (functions, lines, tests). It files the defect of `outside.md`
   (`src/lem/app/asks/inbox_words.py:35-50` reads the records of every task to check one task's
   questions) by the bar of rule 6. Serves criteria 7 and 8. Files: what the sweep finds.

## Plan talk

Who argued the plan: the reviewer, Codex, model "GPT 6.2 Sol", effort high (its pane's status
line), on the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`, another family than the
defender; the defender, Claude Code, Opus 5.5, effort high (its pane's status line). One reviewer
sat, with no stand-in. 7 turns, within the bound of 4 × 12 + 2. The turns are in the task's
`talk-turns.md`. Agreement carries no authority: the review before the pull request reads each
settled position as a claim.

The list, as the reviewer gave it:

1. **Which commit a typed "merge" authorizes.** A design choice. The plan, repaired
   (58a2c17b2): the line of a merge call names the whole tip of the review it records, and his
   typed "merge" passes the tip of the newest line; `merge_asked.tip_why` refuses every other
   tip, and the line is the Inbox question of that tip before its send (criterion 4, "written
   when the thing happens"; `addons/inbox/body.py`, `merge`). The reviewer: while the server
   holds the newer row for its explainer, the Inbox still shows the older tip's question
   (`addons/inbox/explaining.py`), criterion 5 ties a typed merge to the commit of the Inbox
   question, and `tip_why` cannot tell which question he answers. Decision 14, by the ladder's
   gate (checkable, criterion 5): the reversed decision, a typed merge passes the tip of the
   question the Inbox holds now (b8eef0eab).
2. **Whether "busy" sends a question the session already asked.** A design choice. The plan,
   repaired (75794c05a, at the cause): a `request` or `order` hold put in a talk never goes to the
   Inbox; its `since` before the word that sends the task alone tells it. The reviewer: "busy", an
   order hold put alone, "back", "busy" again: `store/busy.py`, `said`, keeps only the newest
   word, so the hold predates the newest "busy" and reads as a talk's, and the timestamps cannot
   tell the mode at the hold's moment. Decision 13, by the ladder's gate (decided, the ruling "A
   question of a task has one place"): the reversed decision, a key `place` on the owner's hold,
   written when the hold is put (c7c8ee2a9).
3. **Which state decides the place when two sessions act at once.** Settled (52450a581): the place,
   and the branch to Lem's picks, are read inside the write that records the ask, under the
   task's lock (`store/tasks.py`, `update`); "busy" writes its file before its sweep
   (`app/owner/busy.py`, `busied`). Settled by the two, not checked by the review.
4. **How an Inbox reply ends a page of the release before.** A design choice. The plan, repaired
   (40886c784): an answer from any place still closes each other page of its ask, with the end
   `answered`. The reviewer: a `lem ask page` of Lem 0.4.23 that still runs reads only `stopped`
   as Lem's close (`app/asks/page_wait.py`, `program_ended`), so it ends with a false fault, and
   `prompts/session.md` does not hand that result over. Decision 15, with question 8, by the
   ladder's gate (checkable, `AGENTS.md`'s two releases and criterion 7): the reversed decision,
   the record keeps `stopped` for every close of Lem's and `lem ask page` reports by cause
   (a6c8d49a1).
5. **How a block the server writes reaches him.** Settled (4734bebdf and the refutation): a landed
   task's refused cleanup is `landing.unclean`, no `blocked` hold (`model/owner/waiting.py`,
   `unclean_rows`; `skills/lem/SKILL.md`, the hold table), so criterion 4's line does not reach it,
   and its Inbox message stays as it is. Settled by the two, not checked by the review.
6. **Whether a night's task is a talk before "with me".** Settled (1d1b3d740, at the cause): a talk
   needs `alone(...).alone` false and `night_path` false. Settled by the two, not checked by the
   review.
7. **What Lem records when "go alone" ends a criteria page.** A design choice. The plan, repaired
   (d2a276b22): the page ends `stopped`, the ask is withdrawn with no pick, and the session runs
   the personas' read and `lem criteria approve --alone`. The reviewer: `approve.approved` writes
   an approval and a `CriteriaNoted` event and no decision of Lem's, which criterion 6 asks for.
   Decision 16, by the ladder's gate (checkable, criterion 6): the reversed decision, `--alone`
   over a withdrawn criteria ask also logs a decision of Lem's in the same write (facb0b337).
8. **What `lem ask page` reports when a page closes with no "go alone" or "busy".** A design
   choice. The plan, repaired (64e1ca0f6): `stopped` for `lem ask close` of a parked or dropped
   task and for criteria asked again over a running page, since no new value of `Ended` may come.
   The reviewer: criterion 7 keeps the command's `stopped` for "go alone" and "busy" only, and the
   command's report is no record, so the two releases do not decide it. Decision 15, with
   question 4 (above): `lem ask page` reports `withdrawn` for these, and `stopped` only for "go
   alone" or "busy".
9. **Which terminal commands close the criteria page.** Settled (26b575429, at the cause): every
   command that ends the criteria's wait with his typed word goes through `with_asks`. Settled
   by the two, not checked by the review.
10. **Whether the Mac opens the new link with a local Inbox.** A design choice, a layer over the
    decision "The link of the server's question is the board's address of the thread". The plan,
    repaired (8d212f576): the route finds the thread by its slug in the server's Inbox record and
    serves a local viewer at `record.url`. The reviewer: `addons/inbox/delivery.py`, `withdraw`,
    drops the last entry that holds the thread id, so an old link then says "on its way" for a
    thread that holds the message. Decision 17, by the ladder's gate (checkable, criterion 4 asks
    for "the thread's link"): the kept decision, with the guard that the route says nothing of
    the task waits once the last question went (e43bd2c77).
11. **Who asks for a fact after an investigation that did not reproduce the bug.** Settled
    (9237fd2cb), a layer over decision 1 (a wait on a `fact` is no talk), which rests on criterion
    1's list of a talk's waits: the server's message is its one place, and
    `lem task investigated --call not-reproduced --question TEXT` puts the question in the hold's
    line. Settled by the two, not checked by the review.
12. **What the line shows for an ask of more than one question.** Settled (b9248427c): each
    question by its number and its prompt. Settled by the two, not checked by the review.

Mechanisms the repairs added: the read of the place inside the record's write (question 3, at the
cause); the hold's `since` against the word for a `request` or `order` hold (question 2, at the
cause, then a design choice); the board's thread route by slug (question 10, a layer over decision
5, then a design choice); `--question` of a not-reproduced investigation (question 11, a layer
over decision 1, cited by criterion 1). No question was raised after the first turn. No addition
was refused as unpriced.

What changed in the plan, by task: task 1, questions 2, 3, 6 and 12 (the talk's rule, the read in
the write, the hold's place, the line of each question); task 2, questions 4, 7, 8 and 9 (the end
of each page, the criteria page under "go alone", the plain typed forms); task 3, questions 1,
5, 10 and 11 (the merge line's tip, the server's note with no session, the thread's route, the
fact question); task 4, question 11 (`investigate.md`); the decisions, question 6 (decision 1's
words). After the talk, the ladder's gate settled each design choice at level 0 (decisions 13 to
17 of `lem decisions list one-question-one-place`): task 1, question 2 (the hold's `place` key
replaces the timestamps); task 2, questions 4, 7 and 8 (the record keeps `stopped`, the report
goes by cause; `--alone` logs a decision); task 3, questions 1 and 10 (the tip of the Inbox
question; the route's "nothing waits" page); the decisions, "A page's record keeps today's ends".

## Decisions of the plan

- **A talk is told by the hold, not by an approval.** Criterion 1's own words name the waits
  (request, order, interview, criteria) and the mode, so the rule reads the hold, `alone(...)`
  and `night_path` (task 1). It rests on the grilling's two obstacles, checked in the code:
  `model/criteria/approve.py:124` keeps an approval when the criteria change, and
  `model/criteria/approvers.py:63-80` approves the fast track's one criterion in his name, so an
  approval does not tell a talk. A wait of his on a `fact`, a `step` or a `plan` is no talk, and its
  question goes to the Inbox (the ruling: "In each other case it is the task's thread in the
  Inbox"). This replaces the wording of decision 4 of the interview (`past_yes` false), whose
  meaning it keeps.
- **A new key, `place`, on the ask.** A talk's ask stays on the record (decision 5: "go alone"
  takes its picks from the record, and the pull request lists them), and nothing may send it later.
  An ask with no receipt is today an ask still owed to the Inbox (`kept.unsent`), so only a key can
  tell the two. Its default, `"inbox"`, is what every ask of the release before was, and the
  release before reads a record with the key, since msgspec ignores a field it does not know
  (`records/base.py`, `Frozen`). No value of a `Literal` goes.
- **A page's record keeps today's ends, and `lem ask page` reports by cause.** Criterion 7 keeps
  the command's `stopped` only for a page that "go alone" or "busy" ended; criterion 2 has his
  typed yes close the open page; Lem 0.4.23 must read each record and end each of its processes
  that still runs as today (`AGENTS.md`, two releases; `page_wait.program_ended` of 0.4.23 takes
  only `stopped` as Lem's close). So the record writes `stopped` for every close of Lem's, and the
  report, which is no record, says `answered`, `stopped` or `withdrawn` by cause. This replaces the
  plan's first wording ("a typed answer closes a page as `answered`" on record), by the ladder's
  gate after the plan talk's questions 4 and 8. Undo: the report reads the record's end alone.
- **Under "busy", criteria put while "busy" holds go to the Inbox.** A talk excludes "busy"
  (criterion 1), and only a page already open stays (criterion 6). Undo: a criterion that keeps
  them in the session.
- **The link of the server's question is the board's address of the thread.** The thread's own id
  exists only after the server's first message, which comes after the session's turn ends
  (`hold_rows`), so a line "written when the thing happens" cannot hold it. The board already finds
  the thread of a task's waits (`panel/inbox.py`), and a redirect is a view, which the ruling on the
  board allows ("a view: no form and no button answers, starts or merges"). The harm without it: the
  line has no link at the moment it is written. Its cost on a small task: nothing to do, one route.
  Undo: the line gives the Inbox's address and the thread's name instead.

## What it will not verify

- A real Plannotator page over a real session with the owner at the Mac: the contract level runs
  `lem ask page` against Plannotator's fake, as `tests/contract/test_ask_page.py` does today.
- A real push of a breaker to the owner's phone: the server's send is tested at the unit level
  against the Inbox's fake.
- The stage files: their test is a real task after the merge.
