# At the Mac, a talk's page of questions is the task's Inbox thread

careful: yes, because the change moves a talk's page from the session to the task's Inbox thread, which rewrites the owner's ruling "A question of a task has one place, and the moment decides it" (the topic "A change bends a ruling of the owner", which criterion 12 changes in his approved words), and it adds a key to the ask's record and changes when a page's stop is written (the topic "A task's record is lost or wrong").

The owner's pick of 2026-12-10 in question-page-ux-evaluation: "Show the Inbox thread alone over
the session". His interview answers: "Pages only" and "Keep it". His note with his Yes to the
criteria: "The main downside of it is that questions goes to plannotator while I'm here in front
of terminal. Response on Inbox is not instant (but still fast). On a positive side - this
question stays in Inbox and if I suddently need to go somewhere, I can answer from Inbox (which
anyway happens when I am away)".

## Acceptance criteria

Size: full, because the place of a talk's page changes in the record, the page at the Mac, the away move, a ruling and the docs.

1. A talk's ask of kind page goes to the task's thread in the owner's Inbox when it is put, and the put prints the thread's link.
   1. The interview of task `export-notes-in-order` puts one ask with two `:::question` blocks.
   2. Lem sends it as one message to the thread `export-notes-in-order`.
   3. The ask's record says it waits in the Inbox, and the put's line names the thread's link.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_1_a_talks_page_is_sent_to_the_tasks_thread_as_one_message tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_1_a_talks_page_attaches_and_links_its_explainer_on_the_tailnet tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_1_a_talks_page_past_his_yes_needs_no_part_of_a_page_past_his_yes tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_1_the_place_reads_the_asks_kind_beside_the_talk tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_1_at_mac_is_left_out_of_an_ask_that_is_no_talks_page` in `tests/unit/asks/test_talk_page_in_inbox.py`, `tests/unit/asks/world.py`
2. The page at the Mac for that ask is the thread alone in the session's overlay, at the address that `plannotator inbox status` prints, with `?thread-tab=ID#thread=ID`, and it takes no focus and marks the session as waiting.
   1. The Inbox status prints `http://localhost:50026/`, and the thread's id is `msg_01ABC`.
   2. The overlay of the task's session opens `http://localhost:50026/?thread-tab=msg_01ABC#thread=msg_01ABC`.
   3. The owner stays in the session he types in, and the task's session shows its waiting mark.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_thread_page.py::test_criterion_2_the_thread_s_address_is_the_inbox_s_with_the_thread_alone tests/unit/asks/test_thread_page.py::test_criterion_2_the_page_is_the_thread_alone_over_the_session tests/unit/asks/test_thread_page.py::test_criterion_2_his_close_of_the_thread_ends_the_page_with_the_thread_s_link tests/unit/asks/test_thread_page.py::test_criterion_2_an_ask_with_no_receipt_opens_no_thread tests/unit/asks/test_thread_page.py::test_criterion_2_a_thread_page_runs_while_its_own_process_runs` in `tests/unit/asks/test_thread_page.py`, `tests/unit/asks/world.py`, `tests/unit/asks/pages.py`, `tests/fakes/terminal.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_inbox_address.py::test_criterion_2_a_plannotator_before_the_thread_page_fails_its_row` in `tests/unit/settings/doctor/test_inbox_address.py`
3. When another Mac presents the task's session, the overlay opens the thread at the Inbox's tailnet address, as the annotate page uses the tailnet today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_thread_page.py::test_criterion_3_a_presented_session_opens_the_thread_on_the_tailnet tests/unit/asks/test_thread_page.py::test_criterion_3_a_presented_session_with_no_tailnet_address_gets_the_line` in `tests/unit/asks/test_thread_page.py`, `tests/unit/asks/world.py`, `tests/unit/asks/pages.py`, `tests/fakes/terminal.py`
4. When I answer the thread, from the page on my Mac or from my phone, the task gets each of my picks and the page over the session closes.
   1. He picks "Queued tasks" on question 1 and "Keep it" on question 2, and sends.
   2. The reply comes to the session that sent the ask.
   3. The record holds both picks from the Inbox, and the overlay of the thread is gone.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_answer_ends_the_page.py::test_criterion_4_his_inbox_reply_ends_the_page_only_when_no_question_waits tests/unit/asks/test_answer_ends_the_page.py::test_criterion_4_the_stop_of_a_talks_page_in_the_inbox_sends_no_signal` in `tests/unit/asks/test_answer_ends_the_page.py`, `tests/unit/asks/world.py`
5. When I type an answer in the task's session, the task takes it for the question it answers, that question leaves my Inbox, and the page closes when no question waits.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_answer_ends_the_page.py::test_criterion_5_his_typed_answer_withdraws_its_question_and_ends_the_page_last` in `tests/unit/asks/test_answer_ends_the_page.py`, `tests/unit/asks/world.py`
6. A one-line question of a talk stays a line in the terminal, and the criteria for his yes keep their annotate page over the session: neither goes to the Inbox while the task runs with him.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_6_a_line_of_a_talk_stays_in_the_session tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_6_the_criteria_of_a_talk_stay_in_the_session` in `tests/unit/asks/test_talk_page_in_inbox.py`, `tests/unit/asks/world.py`
7. A talk's page has one place: no annotate page opens for it, and it is never also a line in the terminal.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_7_the_put_says_the_threads_link_and_the_page_command_alone` in `tests/unit/asks/test_talk_page_in_inbox.py`, `tests/unit/asks/world.py`
8. When the page cannot show, Lem says so in one line with the reason, the thread's link and `lem doctor`, and the question still waits in the thread.
   1. The owner's Plannotator config has `urlHost: "plannotator.localhost"`, so the Inbox redirects the overlay's address to a host that agterm blocks.
   2. Lem reads that the overlay did not load.
   3. Its line says that the page did not open because the address was redirected, gives the thread's link, and names `lem doctor`; nothing is sent twice.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_thread_page.py::test_criterion_8_an_address_agterm_does_not_load_gets_the_line tests/unit/asks/test_thread_page.py::test_criterion_8_a_load_that_fails_ends_the_page_with_the_line tests/unit/asks/test_thread_page.py::test_criterion_8_an_overlay_agterm_does_not_open_gets_the_line tests/unit/asks/test_thread_page.py::test_criterion_8_outside_agterm_the_refusal_gives_the_thread_s_link tests/unit/asks/test_thread_page.py::test_criterion_8_the_load_is_read_from_agterm_s_tree` in `tests/unit/asks/test_thread_page.py`, `tests/unit/asks/world.py`, `tests/unit/asks/pages.py`, `tests/fakes/terminal.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_inbox_address.py::test_criterion_8_the_inbox_row_warns_of_an_address_agterm_does_not_load` in `tests/unit/settings/doctor/test_inbox_address.py`
9. When my Inbox does not run, Lem sends nothing, tells me in one line that the Inbox is off and how to start it, and the task waits.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_talk_page_in_inbox.py::test_criterion_9_with_the_inbox_off_a_talks_page_is_refused_with_how_to_start_it` in `tests/unit/asks/test_talk_page_in_inbox.py`, `tests/unit/asks/world.py`
10. The move of a talk's open questions to the Inbox when the Mac is idle moves only what still waits in the session (lines and the criteria): a page that is in the Inbox already is not sent again.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_move_and_old_pages.py::test_criterion_10_the_move_carries_the_line_and_the_criteria_but_not_the_talks_page tests/unit/asks/test_move_and_old_pages.py::test_criterion_10_a_talk_whose_one_question_is_its_page_in_the_inbox_moves_nothing` in `tests/unit/asks/test_move_and_old_pages.py`, `tests/unit/asks/world.py`, `tests/unit/asks/pages.py`, `tests/fakes/terminal.py`
11. A record of Lem 0.4.27 with a talk's page that waits in the session, its annotate page open or not, still reads, and his answer to it is taken as before.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_move_and_old_pages.py::test_criterion_11_a_0427_page_opens_its_annotate_page_and_takes_his_answer_there tests/unit/asks/test_move_and_old_pages.py::test_criterion_11_a_0427_page_open_over_the_session_takes_his_answer_from_it tests/unit/asks/test_move_and_old_pages.py::test_criterion_11_his_typed_words_answer_a_0427_page_and_stop_it_at_once tests/unit/asks/test_move_and_old_pages.py::test_criterion_11_a_0427_page_moves_while_he_is_away` in `tests/unit/asks/test_move_and_old_pages.py`, `tests/unit/asks/world.py`, `tests/unit/asks/pages.py`, `tests/fakes/terminal.py`
12. The ruling "A question of a task has one place, and the moment decides it" in `docs/rulings/rulings.md` says that a talk's several questions with context are the task's Inbox thread shown alone over that session, and that a line and the criteria stay in the session; the docs pages that name the talk's question page say the same.
   - no test: the criterion is the words of a ruling and of the docs pages, which the review reads; `tests/unit/guides/test_rulings.py` in the checks holds the form of the ruling's bullet

## How it works

A talk's question takes one of three ways, by its kind. Only the page changes its place.

```mermaid
flowchart TD
  A["A talk has a question for him"] --> B{"A line, the criteria or a page?"}
  B -->|"a line"| C["One line in the terminal"]
  B -->|"the criteria"| D["The annotate page over the session"]
  B -->|"a page"| E["Sent to the task's Inbox thread"]
  E --> F{"Does the thread load in the overlay?"}
  F -->|"yes"| G["The thread alone over the session"]
  F -->|"no"| H["One line: why, the thread's link, lem doctor"]
  G --> I["He answers there, or types in the session"]
  H --> I
```

The page over the session lives as long as a question of its ask waits:

```mermaid
stateDiagram-v2
  state "The thread shows over the session" as S
  state "The page ends, and its overlay closes" as E
  state "One line: the page did not open" as F
  state "The questions still wait in the thread" as W
  [*] --> S: "lem ask page"
  [*] --> F: "the address does not load"
  S --> S: "he answers one of two questions"
  S --> E: "no question of the ask waits"
  S --> W: "he closes the overlay"
  W --> S: "lem ask page --again, on his word"
  F --> [*]
  E --> [*]
```

## Today and after

Today:

1. The interview of task `export-notes-in-order` puts one ask with two `:::question` blocks.
2. `lem ask put` records it with `place="session"` and sends nothing (`model/asks/place.py`,
   `placed`).
3. `lem ask page` starts `plannotator annotate` of the ask's file and shows it over the session
   (`app/asks/page_made.py`, `page_shown.py`).
4. He picks on each card and clicks Send Feedback; Lem reads his picks from the page's end.

After:

1. The same interview puts the same ask.
2. `lem ask put` records it with `place="inbox"` and `at_mac: true`, and sends it as the session to
   the thread `export-notes-in-order`. Its line names the thread's link and the page's command.
3. `lem ask page` opens `http://localhost:50026/?thread-tab=msg_01ABC#thread=msg_01ABC` in the
   session's overlay, marks the session as waiting, and waits.
4. He picks on each card and sends. Plannotator brings his reply into the session, and `lem ask took
   SLUG --inbox REPLY` records both picks. No question waits, so the page ends and its overlay
   closes.

## Tasks

1. **A talk's page goes to the Inbox when it is put.** The place rule reads the ask's kind beside
   the talk: in a talk, an ask of kind `page` is placed in the Inbox and marked with a new key of
   the ask, `at_mac: true` (default false, so each ask of 0.4.27 reads as before, and 0.4.27 reads
   past the key). A line and the criteria's ask keep their place in the session. The put checks that
   the Inbox runs before anything is written, and sends the ask as the session that runs the
   command, as for every Inbox ask (`send.sent`). With no Inbox that runs, it refuses with
   `plannotator-no-inbox`; for an ask of a talk, the refusal's why says that the Inbox is off and its
   fix says how the owner starts it (the words of `lem doctor`'s Inbox row) (criterion 9). The put's
   `say` for an `at_mac` ask is one line with the thread's link and the page's command, `lem ask
   page SLUG ID`, and none of the questions, so he does not read them twice (criterion 7). Its
   explainer link is the Inbox's, the board's tailnet address, as for every Inbox ask. That link is
   chosen where the text is stored, before the write places the ask (`recorded.written` calls
   `explained.shown`, which reads `place.talk` alone today): both read one rule of the place, by
   the task and the ask's kind, so a talk's page stores the Inbox's link and its text and its place
   never differ (question 10 of the plan talk). The text of
   an `at_mac` ask needs none of the parts an ask past his yes needs (`Agreed:`, `Holds up:`): it is
   still a talk's. Serves criteria 1, 6, 7 and 9. Expected files: `src/lem/model/asks/place.py`,
   `src/lem/model/asks/placed.py`, `src/lem/app/asks/put.py`, `src/lem/app/asks/inbox.py`,
   `src/lem/app/asks/explained.py`, `src/lem/app/asks/recorded.py`,
   `src/lem/records/asks.py`, the check of the parts past his yes (`src/lem/app/asks/checked.py`
   or the model it calls), and their unit tests under `tests/unit/asks/`.
2. **The thread alone over the session.** `lem ask page SLUG ID` for an `at_mac` ask opens no
   annotate page: it reads `plannotator inbox status`, takes `url` (or `tailnet_url` when another Mac
   presents the session), and opens `URL?thread-tab=ID#thread=ID` in the session's overlay with no
   focus taken (`--persistent --js`, as today), ID the receipt's `thread_id`. It opens only for an
   `at_mac` ask whose receipt is on record and whose every question holds its key in the message
   (`made.received`): an ask with no receipt (a send that failed after the write) is refused with
   `lem ask show SLUG`, which sends it again, as its fix; an ask whose keys the Inbox counted
   otherwise (`ask-keys`, `send.keys_differ`) is refused with that refusal's own fix, `lem ask close`
   and a new put, so no page shows a thread whose answers Lem cannot bind (question 6 of the plan
   talk). It writes a page into
   the ask with the fields of 0.4.27's `Page` (`pid` the pid of the `lem ask page` process itself,
   `address` the thread's address, `path` the ask's stored file), marks the session as waiting, and
   writes the small file of `hooks/page_mark.py` with its own pid, so the Stop hook keeps the mark
   with no change (criterion 2). It reads agterm's tree every few seconds: an overlay whose `state`
   is `failed`, or whose `page` is on another origin (scheme, host and port) than the address it
   opened, ends the page with one line that says why. A page on the same origin with another path
   or query, as after his click on "‹ Inbox", which drops `thread-tab`, is no failure, and the page
   waits on (question 9 of the plan talk). The line gives why (the error agterm gives, or the host
   it was redirected to), the thread's link and `lem doctor`. The same line ends the page before
   any overlay opens for a presented session whose Inbox has no `tailnet_url`, and for an
   address the page would open whose host agterm does not load over plain http (a host other than
   `localhost`, `.local` or an IP literal). That check reads the address the page opens, chosen
   first: `url` for this Mac, `tailnet_url` for a presented session, so a blocked `url` never
   stops a page that opens on another Mac (criteria 3 and 8). Two failures come before any look at
   the tree, and each gives the same line: an overlay agterm does not open (its slot shows another
   page; `page_shown.shown` today refuses with `page-not-shown`) writes the page's end as Lem's stop
   and refuses with why, the thread's link, `lem doctor`, and `lem ask page SLUG ID` once the slot
   is free; and a command that runs in no agterm session. For that one, `lem ask page` reads the ask
   before it binds the Mac (`cli/ask/page.py`, `run`; `at_mac.bound`), so an `at_mac` ask is
   refused with the thread's link and the words that the owner answers there or types his answer
   in the session, never with today's fix that says the questions in the terminal (criterion 7;
   question 8 of the plan talk). Nothing is sent again. The page ends when no
   question of the ask waits on record: it closes its overlay, removes its small file, and reports
   its end by the rule of today's pages, `page_cause.cause_of`: `answered` when a question it shows
   has an answer, `withdrawn` when none has one (`lem ask close` of a dropped or parked task, an ask
   put again), so the session acts on no answer that is not there (question 7 of the plan talk).
   When he closes the overlay, the page ends `dismissed`, as today: the questions still
   wait in the thread, and `lem ask page SLUG ID --again` opens it again only on his word. A
   `--again` refused today for an Inbox ask (`ask-in-inbox`) stays refused for every Inbox ask that
   is not `at_mac`. Criterion 3 is shown by unit cases with the fake terminal: a presented session
   opens `tailnet_url` with the thread's parameters, and one whose Inbox has no `tailnet_url` gets
   the line of criterion 8. A load of `tailnet_url` on the Mac that runs the Inbox proves nothing
   of another Mac's load, since the Inbox may redirect its own Mac to its local address
   (Plannotator's `inboxCanonicalRedirect`), so no builder measures it; the load from a second Mac
   stays under "Not verified", as the annotate page's `--tailscale` today (question 4 of the plan
   talk). The builder measures the thread at `url` in an overlay of a throwaway agterm session of
   its own, closed after, and reports its `state`. `lem doctor`'s Inbox row warns when the Inbox's `url` is an address agterm does not load,
   with the fix in words ("remove `urlHost` from your Plannotator config"). Plannotator shows a
   thread alone from its release 0.29.18 ("Open an Inbox thread in its own browser tab", its
   release notes), and Lem's floor is 0.29.17 today (`TESTED` in
   `src/lem/cli/doctor/plannotator_words.py`): the floor becomes the release the builder's own load
   of the thread page runs on (0.29.27 on this Mac, `investigation.md`, "Later facts"), never
   lower than 0.29.18, and `docs/install.md` says the same (task 5) (question 3 of the plan talk).
   Serves criteria 2, 3 and 8. Expected files: `src/lem/cli/doctor/plannotator_words.py`,
   `src/lem/app/asks/page.py`, `page_start.py`, `src/lem/cli/ask/page.py`,
   `src/lem/app/asks/at_mac.py`, a new module for the thread's
   page beside `page_made.py`, `page_shown.py`, `page_wait.py`, `src/lem/adapters/agterm_pages.py`,
   `src/lem/adapters/agterm_overlays.py`, `src/lem/ports/terminal.py`, the Inbox's port and adapter
   when `status` needs a field, `src/lem/cli/doctor/plannotator_rows.py`, and unit tests with the fake
   terminal and the fake Plannotator.
3. **His answer ends the page.** His Inbox reply (`lem ask took --inbox`) and his typed words
   (`lem ask took --typed`) record his answer as today. For an `at_mac` ask, the stop of its page is
   written only when no question of the ask waits after that write, and a page of an `at_mac` ask is
   stopped by its end on record alone: the effect of its stop sends no signal to its pid, which is
   the page's own `lem ask page` (task 2 reads that end and closes the overlay). His typed words
   withdraw the questions they answered in the Inbox, as for any Inbox ask (criterion 5). The board
   server's wake does not change: `woken.others` wakes the task's live session only for a reply to
   an ask that session did not send. So an `at_mac` ask that the task's session sent costs no wake,
   since Plannotator brings the reply into it; one the server sent (`carried.unsent`), or one a
   session that is gone sent, wakes the live session, which takes the reply. The page's process
   plays no part in who gets a reply. The brainstorm's ways page, which its companion sends, can
   wake the task's session too, which takes that reply as for any ask and then waits on for the
   pick (task 5; decision 3 of the task's log, the gate's pick). The companion that takes the same
   reply later records nothing and gets the answer on record ("answered before", `took_inbox.py`),
   and a page of that ask ends `answered`; so a reply that went to a companion that is gone still
   reaches the companion that replaced it. Serves criteria 4 and 5. Expected
   files: `src/lem/model/asks/answer_owes.py`, `src/lem/model/asks/owed.py`,
   `src/lem/app/asks/due.py`, and their unit tests.
4. **The move and the records of 0.4.27.** The away move carries only the questions placed in the
   session (`model/asks/moved.py`, `of_asks`), so an `at_mac` ask is never carried; a test holds it
   (criterion 10). An ask of 0.4.27 with `place="session"` and kind `page`, with an annotate page
   open or not, still opens its annotate page, is answered from that page or by typed words, and
   is moved while he is away, as before; a test reads a record of 0.4.27's form and finds each of its
   keys in the record the new code writes (criterion 11). Serves criteria 10 and 11. Expected files:
   tests under `tests/unit/asks/`, a fixture of a 0.4.27 record, and code only where a test fails.
5. **The ruling, the docs and the stage texts.** The ruling's bullet in `docs/rulings/rulings.md`
   says the new place in the owner's words of criterion 12 and keeps its quotes; its day list adds
   2026-12-10. The docs pages say the same and that the Inbox must run for a talk's page:
   `docs/when-lem-needs-you.md` ("How a task asks you", "When you leave the Mac", the close of a
   page), `docs/flow.md` (the brainstorm's ways, line 121), `docs/board.md` and `docs/phone.md`
   (a talk's row has an Inbox link once its page is sent, which the board takes from the receipt
   already, `board/views/panel/inbox_sent.py`, `received`), `docs/update.md` (a talk's page no
   longer moves later), and `docs/install.md` (the Plannotator floor of task 2, and its words on a
   talk's questions). The texts the agents read say it:
   `skills/lem/harness/claude-code/ask-owner.md` ("Its one place", "A line or a page", "The page at
   the Mac"), `skills/lem/harness/README.md` (the rows `ask-owner` and `inbox-reply`),
   `skills/lem/prompts/session.md` ("While the owner is needed"), `skills/lem/SKILL.md`
   ("Each question has one place"), `skills/lem/stages/init.md`, `skills/lem/stages/interview.md`
   and `skills/lem/stages/new.md` (where each says a talk's question waits in the session),
   `skills/lem/stages/brainstorm.md` and
   `skills/lem-brainstorm/SKILL.md` (the ways page goes to the task's thread and shows over the
   companion; in step 4 of the stage, a wake of the task's session for the ways page's reply is
   taken there as for any ask, and the task's session then waits on for the pick, which the
   companion still logs; a companion that meets "answered before" goes on with the answer on
   record), `skills/lem/harness/claude-code/brainstorm.md` (step 4, the mark), and the docstrings
   that say a talk's page waits in the session (`model/asks/place.py`, `placed.py`,
   `app/asks/put.py`, `page.py`, `records/asks.py`, `model/asks/kept.py`, `app/asks/inbox_first.py`).
   The list is the defender's sweep of 2026-12-11; before its last commit the builder sweeps
   `docs/`, `skills/`, `README.md`, `landing/` and `src/lem/` again with at least three spellings
   ("waits in the session alone", "nothing goes to his Inbox", "a question of a talk", "of a
   talk") and brings each text it finds under the new rule, `docs/plans/`, `docs/backlog/` and
   `docs/rulings/history.md` aside (question 11 of the plan talk). Each changed docs page is built and looked at at the phone widths
   375, 390 and 430, a tablet's and a desktop's. Serves criterion 12.

## Decisions of the plan

- **A new key `at_mac` on the ask, not a third place.** A third value of `Ask.place` would make
  each ask of 0.4.27's reader fail on a record the new code writes; a key with a default false is
  read past by 0.4.27 (msgspec, `Frozen` forbids no unknown field) and keeps each place check of
  the Inbox (send, withdrawal, wake, `inbox_first`) working for the new page with no change. It
  rests on the two-release rule of `AGENTS.md`.
- **The page's own process is the page's pid.** The Stop hook keeps the waiting mark only while the
  pid of the small file runs (`hooks/stop_agterm.py`), so `lem ask page` stays alive until no
  question waits, as the card's O3a read. It rests on the hook as it is: no hook changes.
- **A thread page is stopped by its end on record, never by a signal.** Today the stop effect stops
  the page's program by its pid (`app/asks/due.py`, `run`); for a thread page that pid is `lem ask
  page`, whose end closes the overlay and removes the small file, so a signal would leave both
  behind.
- **The page closes only when no question of the ask waits** (criterion 5; card O7a). Today every
  recorded answer stops each page of its ask (`owed.stopped` from `answer_owes.owes`). The change
  holds for `at_mac` asks only: an annotate page of 0.4.27 still ends at the first answer, as
  criterion 11 asks.
- **A blocked address is told from the Inbox's status before any overlay.** While `urlHost` was
  set, `plannotator inbox status` printed the `plannotator.localhost` address, and with it gone it
  prints `http://localhost:50026/` (`investigation.md`, "Later facts"). So Lem reads no file of
  Plannotator's (the ruling "Another program's settings stay where that program keeps them"), and
  `lem doctor` names the fix in words (card 8b, Lem's read).
- **The overlay's load is read from agterm's tree** (`htmlOverlays[].state`, `loading`, `loaded` or
  `failed`, with `error` and `page`; agterm's reference, read 2026-12-11), never from the page id,
  which agterm gives also for a load that fails (card O8a).
- **No fallback to an annotate page** when the Inbox is off or the thread does not load (card O4a;
  his rule of 2026-12-05, no "in case" fallbacks). The question waits in the thread, and he can type
  his answer in the session.
- **The brainstorm's ways page follows the same rule** (card O2a): it goes to the task's thread,
  shows over the companion that put it, and its reply comes back there.
- **The wake reads the sender, never the page** (question 2 of the plan talk). Who gets a reply
  is Plannotator's delivery to the session that sent the ask, and the server's wake for an ask
  the live session did not send (`woken.others`), both as they are. A wake of the task's session
  for the companion's ask is taken there as for any ask, and records nothing twice (decision 3 of
  the task's log, the gate's pick after the talk: a stage line that let the task's session take
  nothing lost the reply after a restart of the companion).
- **The explainer's link is the Inbox's** (card O5a): the board's tailnet address, as for every
  Inbox ask, so it opens on each of his machines.
- **The fast track's one criterion stays a line** (card O10a): criterion 6 keeps the criteria
  where they are today.
- **A move still refuses a new ask of the talk while a moved ask waits** (`moved-waits`). It keeps
  one moved message for the task; an `at_mac` page put meanwhile waits for his answers there.

## Not verified

- Whether the Inbox pushes a talk's page to his phone while he sits at the Mac: Plannotator's
  notifications are its own, and he accepted the cost with his Yes.
- The thread at the tailnet address over a session that another Mac presents: no task measures it,
  since a load on the Mac that runs the Inbox may be redirected to its local address and proves
  nothing of another Mac's; a presenting Mac reports its load state in the tree (agterm's
  reference, "Remote sessions"), which the tests reach through the fake terminal.
- How long his Inbox reply takes to reach the session: no number is on record, and the criteria set
  none.

## Plan talk

Who argued the plan, 2026-12-11:

- The reviewer: Codex, `gpt-6.2-sol` at `high` (its status line: "GPT 6.2 Sol high"), the seat
  `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. Another family than the defender's.
- The defender: Claude Code, Opus 5.5 at `high` (its status line: "Opus 5.5 high").

Seven turns, eleven questions; the turns are in the task directory's `talk-turns.md`.

The list, as the reviewer numbered it:

1. **Lem 0.4.27 writes back a task and drops `at_mac`.** A design choice. The reviewer: a server
   of 0.4.27 that stays up after a failed handover (`v0.4.27:src/lem/board/handover.py`, `ended`)
   writes the task's record (`v0.4.27:src/lem/store/tasks.py`, `update_held`) and drops the key;
   the next partial answer can then close the overlay while a question waits, and the ask cannot be
   opened again with `lem ask page`. The defender: the two-release rule of `AGENTS.md` asks only
   that the release before reads the new form (`records/base.py`), every key added under it has the
   same exposure (`place`, `explainer`, `change`, `moved_from`, `records/asks.py`), and the dropped
   key leaves a plain Inbox ask whose questions wait in the thread. The ladder: decision 1 of the
   task's log, by the gate (`checkable`): the two-release rule of `AGENTS.md` prescribes the new key
   and forbids a third value of `place`, which 0.4.27 cannot decode. The key stays.
2. **The page's process decides who gets a reply.** A design choice, after a repair at the cause
   (50a00da7f): the wake filter by the page's process went, and the wake reads the sender as today
   (`woken.others`), with one line in step 4 of the brainstorm stage. The reviewer, on the repair:
   after a restart of the brainstorm's companion, the owner's reply to the first companion's ask
   goes to the first companion's Claude session, the task's session takes nothing for it by the new
   line, and the new companion read `lem ask show` before the reply came
   (`skills/lem/stages/brainstorm.md`, step 4.3; `skills/lem-brainstorm/SKILL.md`, section 1). The
   defender had no refutation. The two positions: the stage line as it stands, against the plain
   wake with no exception (the task's session takes the reply as for any ask, and a companion that
   takes it later gets "answered before" with the answer on record, `ask-owner.md`). The ladder:
   decision 3 of the task's log, by the gate (`checkable`, a trace of the restart case through
   `woken.py`, `took_inbox.py` and step 4 of the stage): under the stage line nobody takes the reply
   and the pick never comes; under the plain wake the task's session records the picks, the new
   companion's page ends `answered`, and the companion logs the pick. The plain wake is taken, and
   tasks 3 and 5 and the decision "The wake reads the sender, never the page" say it.
3. **Plannotator 0.29.17 shows no thread alone.** Settled by a repair (e8ce7594c): `lem doctor`'s
   floor and `docs/install.md` go to the release the builder's load runs on, never below 0.29.18
   (its release notes: "Open an Inbox thread in its own browser tab"). Settled by the two, not
   checked by the review.
4. **A load of `tailnet_url` on the Inbox's own Mac proves nothing of criterion 3.** Settled by a
   repair (23e1bb2c5): the host check reads the address the page opens, criterion 3 is shown by unit
   cases, and the second Mac's load stays under "Not verified" (Plannotator's
   `inboxCanonicalRedirect`). Settled by the two, not checked by the review.
5. **A typed answer while the Inbox is stopped.** Settled by a refutation: the take reads the thread
   first by the rule of `inbox_first.py` (decision 13 of
   `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`), and with no Inbox it refuses with
   `plannotator-no-inbox` and the steps to start it (`adapters/plannotator_inbox.py`,
   `InboxCalls.running`). Settled by the two, not checked by the review.
6. **Which receipt makes an `at_mac` ask ready for the overlay.** A design choice, after a repair
   (f598eaaeb): the thread page opens only for an ask whose receipt binds a key to each question.
   The reviewer, `holds, layer over` the decision that an `at_mac` ask opens its Inbox thread: after
   `ask-keys`, until the session runs that refusal's fix, a typed answer to Q1 withdraws the whole
   message (`owed.supersedes_of`) while Q2 stays open on record. The defender: that decision rests
   on criteria 1 and 2, the whole-message withdrawal is today's rule for every Inbox ask, and the
   fix of `send.keys_differ` closes the whole ask. The ladder: decision 2 of the task's log, by the
   gate (`cheap`): the case lives only between the `ask-keys` refusal and its fix, no page opens for
   such an ask, and a refusal of a typed take on an unbound ask can come later as one small task.
   The plan stays as the talk left it; the option that reverses the decision would change approved
   criteria 1 and 2.
7. **The page reports `answered` after a withdrawal.** Settled by a repair (26f920e90): the end is
   reported by `page_cause.cause_of`. Settled by the two, not checked by the review.
8. **The failures before any look at the tree.** Settled by a repair (c88eb6761): the slot-busy
   refusal and the refusal outside agterm give the line of criterion 8, and `lem ask page` reads the
   ask before it binds the Mac. Settled by the two, not checked by the review.
9. **His click on "‹ Inbox" reads as a failed load.** Settled by a repair (dade217f2): a load fails
   on `failed` or on another origin only. Settled by the two, not checked by the review.
10. **The stored explainer link.** Settled by a repair at the cause (d3f187a7a): `explained.shown`
    and the place read one rule, by the task and the ask's kind. Settled by the two, not checked by
    the review.
11. **Other texts of the old rule.** Settled by a repair (70d1b2f50): task 5 names eight more files
    and asks the builder for a sweep with four spellings. Settled by the two, not checked by the
    review.

Mechanisms a repair added, each with the decision it sits on and the reviewer's word:

- The receipt check of the thread page (question 6): it sits on the decision that an `at_mac` ask
  opens its Inbox thread, which rests on criteria 1 and 2; the reviewer: a layer over that
  decision. It stays.
- Question 2's repair removed a mechanism (the wake filter) and changed its decision, at the cause.
  Question 10's repair changed the rule of the stored link, at the cause.

Raised, not argued (for the review before the pull request):

- From the defender: `page_start.none_runs` reads a thread page's run with `page_stop.runs`, which
  calls Plannotator's annotate reader; when the `lem ask page` of a thread page was killed with no
  end on record, `adapters/plannotator_process.py`, `decision`, reads a missing answer file, a
  `FileNotFoundError` that `runs` does not catch, so the next `lem ask page` of the task faults.
  Place: task 2.

No addition was refused as unpriced.

What changed in the plan, by task:

- Task 1: the stored explainer link reads the same place rule as the ask; `explained.py` and
  `recorded.py` join its files (question 10).
- Task 2: the receipt check (6); the end by `page_cause.cause_of` (7); the two early failures with
  the line of criterion 8, and the ask read before the Mac is bound (8); a load fails on `failed` or
  another origin only (9); the host check reads the address the page opens, criterion 3 by unit
  cases, no same-Mac tailnet measurement (4); the Plannotator floor (3).
- Task 3: the wake filter by the page's process is gone, and `woken.py` leaves its files (2); the
  task's session takes a reply to the companion's ask as for any ask (2, the gate's decision 3).
- Task 5: the brainstorm stage's line of step 4, which now says that the task's session takes that
  reply and waits on for the pick (2, the gate's decision 3); `docs/install.md` (3); eight more texts and a sweep (11).
- Decisions: "The wake reads the sender, never the page" (2). "Not verified": the second Mac's load
  (4).
