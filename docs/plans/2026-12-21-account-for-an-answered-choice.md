# Account for an answered task's choice when its session is gone

careful: yes, because the change lets the board's server put the owner's own answer on an ended task's record ("A task's record is lost or wrong", "A decision that is the owner's is taken without him"): a defect could record an answer he did not give, record it twice beside a live session, or lose it.

## Acceptance criteria

Size: full, because the board's server gets a new duty on the owner's answers, which reaches two of the project's topics.

1. While an answered task's choice waits in the owner's Inbox and the task's session has ended, its row in "Waits for you" asks for his pick and promises no session: its words say that the session has ended, that Lem keeps his answer on the task, and that his answer starts no work by itself.
   1. The task why-export-is-slow ends answered and puts "Fix it now, or keep it as a backlog item?" in its Inbox thread.
   2. Its session closes before he picks.
   3. The row reads "Pick an option in your Inbox", and its words say that the session ended, that Lem keeps his answer on the task and that his answer starts no work by itself, never "The task's session takes your answer".
2. When the owner picks in the Inbox after the answered task's session is gone, the board's server puts his answer on the task's record at its next look, and the row goes from "Waits for you" and from `lem waiting`. The task stays answered, no session opens for it, and no task starts.
   1. The task why-export-is-slow is answered, and its session is gone.
   2. He picks "Fix it now" in the Inbox.
   3. At the server's next look, the task's record holds the answer "Fix it now", taken from the Inbox, with the moment of his reply.
   4. "Waits for you" and `lem waiting` show no row of why-export-is-slow; its status is still answered, and `lem task list` shows no new task.
3. After that take, the task's Inbox thread gets one message from Lem, which asks nothing: it repeats his answer, says that the task's session has ended so nothing acts on it, and names how he starts the work, `/lem new` with the path of the task's `investigation.md`.
   1. He picked "Fix it now" for why-export-is-slow, and the server took it.
   2. The thread gets: his answer "Fix it now", that the session of why-export-is-slow ended and nothing acts on the answer, and "To start the work, type `/lem new` at your Mac with `.lem/state/tasks/why-export-is-slow/investigation.md` and your answer."
   3. The server's next looks send no second message for that answer, and a retry after a lost answer from the Inbox gives the same message, not a second one.
4. While an answered task still has a live session, the board's server takes nothing from its thread and sends nothing: his pick reaches that session, which takes it as it does today.
5. A question that Lem withdrew (`lem ask close`) gives no row, and the server takes no answer for it, also when the owner answers in its thread after the withdrawal.
6. When the server cannot read the task's Inbox thread, the task's record does not change, the row stays as in criterion 1, the failure shows on the board as a problem of Lem's look at the Inbox, and the next look tries again; his reply stays in the Inbox.
   1. He picked "Fix it now"; the Inbox does not answer the server's read of the thread.
   2. The record holds no answer and no part of one; the row still asks for his pick, and the board's status shows the problem of the look at the Inbox.
   3. At a later look the Inbox answers, and criteria 2 and 3 follow.
7. The pull request that carries the fix deletes `docs/backlog/a-pick-an-option-in-your-inbox-row-with-no-live-session-never-clears.md` and says in its text that it closes that item.

## How it works

```mermaid
flowchart TD
  A["An answered task's choice waits in the Inbox"] --> B{"Does a session of the task run?"}
  B -->|"yes"| C["The session takes his pick, as today"]
  B -->|"no"| D{"Can the server read the thread?"}
  D -->|"no"| E["Nothing changes, the row still asks, the next look tries again"]
  D -->|"yes"| F{"Did he answer an open question?"}
  F -->|"no"| G["The row asks for his pick, and says the session ended"]
  F -->|"yes"| H["His answer goes on the task, the task stays answered"]
  H --> I["One message in the thread: his answer and how to start the work"]
  H --> J["The row goes"]
```

## Rules and their places

- **The board's server puts the owner's own Inbox answer on an answered task's record only when its session is gone (the second rule below), by the same take as `lem ask took`, and decides nothing from it.** The rule "only a session records an answer" changes for this one case. Search: `only a session`, `records no answer`, `records an answer`, `decides nothing` under `src/lem`, and one layer up, the callers of `carried.owed` and `asks.one` (`src/lem/addons/inbox/asks.py`). Places, all task 1's:
  - `src/lem/addons/inbox/asks.py`: `needs` (an ended task counts only for its asks that owe an effect today), `one` and `alone` (an ended task goes to `alone` also with a live session: the new take must test the session itself);
  - `src/lem/app/asks/carried.py`: module docstring, line 13, and the new take beside `owed`;
  - `src/lem/app/asks/woken.py`: docstring, line 12;
  - `src/lem/app/asks/old_listed.py`: docstring, line 11.
- **A task's session is gone only when Lem no longer counts it as the carrier: the terminal answered, and it lists no session of the task, or lists one that `agents.live` reads as not live; a session it cannot tell, or a list that failed, is not gone.** The server takes a pick, and the board says that the session ended, only for a session that is gone by this rule; for one it cannot tell, the server takes nothing and the board names no session. Today the look's `Session.live` (`src/lem/app/owner/sessions.py:session_of`, `agent_is_live`) is false for a session that is listed but not drawn (`agterm_tree.Node.ground` gives None, `agents.live` counts it live), so `not session.live` is no proof of an end (plan talk, question 2). Search: `session.live`, `not session.live`, `agent_is_live`, `takes your answer`, `type your answer in the task`, `session on the Mac` under `src/lem`. Places:
  - `src/lem/model/owner/looks.py`: `Session` gets a field `gone` (built at each look, stored in no record; the builder confirms with a search for `Session` under `src/lem/store` and `src/lem/records`); `src/lem/app/owner/sessions.py:session_of` sets it: `entry is None or not entry.live`, and `demo_session` sets it as `not live`. Task 1;
  - `src/lem/addons/inbox/asks.py`: the new take runs only when `look.session` is not None and `look.session.gone`. Task 1;
  - `src/lem/board/views/where.py`: `CHOICE`, `fixed_where`, `fixed_of`. Task 2;
  - `src/lem/board/views/panel/ways.py:asked_way`, which says "or type your answer in the task’s session on the Mac" on the Overview (`panel/now.py:where_of` gives it in place of `fixed_of` when the Inbox's link works). Task 2.

## Tasks

1. **The server takes an answered task's pick when its session is gone, and sends its one note** (criteria 2, 3, 4, 5, 6, 7). Tests first: the server's look has its case entry today, `server_look` in `tests/unit/asks/test_inbox_wakes.py`, which calls `asks.acted` with the test Inbox (`tests/fakes/plannotator.py`) and disposable records, so a red case tells the builder what to make. The cases, one table where they share a form: the session gone before his pick (criteria 2, 3); the session gone after his pick and before any take, his reply already in the thread when the look first finds the session gone (criteria 2, 3); a live session, with nothing taken and nothing sent (criterion 4); a withdrawn ask with his reply after the withdrawal (criterion 5); a thread read that fails, then works (criterion 6); a note of his words before his pick (question 4 below); a write that fails after the note went, then the retry (criterion 3, step 3).
   - In the server's look (`src/lem/addons/inbox/asks.py`), an answered task with an Inbox ask that has a receipt and a waiting question, and a session that is gone by the second rule of "Rules and their places" (`look.session` is not None and `look.session.gone`), gets the new step after its owed effects. `needs` counts such a task too. The step takes only an ask with no criteria and no version of the mockup (`ask.criteria is None`, not `mockup_end.is_version`): the investigation's choice is such an ask, and the criteria's and the mockup's rules stay with a session.
   - The take reuses the code of `lem ask took SLUG --inbox` below its read of the Inbox, and writes no second reader of answers. Today `took_inbox.took` reads through `inbox_thread.read`, which calls the Inbox's status and its list of threads (`inboxes.running`, `inbox_words.threads_of`); the server's port, `addons/inbox/asks_port.py:ServerInbox`, has only `send`, `thread` and `stop`. So the builder splits `inbox_thread.read` in two: a part that takes the task's threads already read and gives the `ThreadsRead` (the sent asks with their messages, `unhandled_of`, the notes, `taken_at`), which `read` keeps calling after its status and list calls; and the server's take, which reads the thread of each receipt of the task's asks through `ServerInbox.thread` (the look found the Inbox running before `asks.acted` runs, `delivery.py:64`), builds the same `ThreadsRead`, and records each ask's answers with `took_inbox.one_ask` and its `Taking`, as `took` does. The answer keeps the moment of his reply (`Answer.sent_at` from `taken_at`), and the replies the take handled go into `Ask.handled`. An answer from the Inbox owes no withdrawal (`model/asks/answer_owes.py:withdrawal_of` gives None for the source `inbox`: the Inbox already holds his answer), so the take's own effects are only those `taking.answered` owes today; the server runs them with `due.ran` on its port, as `carried.owed` does.
   - His own words that Lem cannot read as an option (an "Other" answer, `inbox_read.read_said` gives an `Unread` fault) are not taken: `took_inbox.held_of` keeps them for a session, the take records no answer for that question and does not mark that reply handled (`Taking.handled` leaves out a faulted reply). The question still waits, the row stays as in criterion 1, and the server sends no note for it; his words stay in the Inbox.
   - Then the note of criterion 3, sent as the server, with the idempotency key `ASK_ID:taken` (one note for each ask, ever: after the take no question of the ask waits, so no second take of it can happen, and a retry after a failed write reads the same first answer, `took_inbox` "report an earlier answer only once"). The note repeats his answer and quotes each of his own words the take read beside it (the take's `Took.notes`, which today reach the session that ran `lem ask took`): a note of his such as "Only change the CSV export." sent before his pick is in the note word for word, and the note's `/lem new` line says to give the report, his answer and those words. Send the note before the record is written: a failed write takes the reply again at the next look, and the Inbox gives back the same message for the same key.
   - No new key in a record and no new value of `Effect` (the two-release rule of `AGENTS.md`): the take writes only fields that the release before reads. `Session.gone` is a field of the look, which no record stores.
   - A read or a send that fails is one problem line of `asks.acted`, as today, which reaches the board's status bar (`src/lem/addons/inbox/delivery.py:123-125`, `src/lem/board/templates/status.html:7`), and changes no record. An Inbox that does not run or does not answer its status skips `asks.acted` today (`delivery.py:64`) and leaves the look's problem None; so `Delivery.run`, when the door does not run and a task of the look needs the take (`asks.needs`), writes one problem line that names the task and says that Lem cannot read its thread while the Inbox does not run, and changes no record. The next look tries again.
   - Change the four docstrings of "Rules and their places".
   - Remove the backlog item `docs/backlog/a-pick-an-option-in-your-inbox-row-with-no-live-session-never-clears.md`, with a commit message that says the fix closes it. The task's record holds no `backlog_item` (`lem task show` gives none, and no command sets one after the open), and the pull request's text does not read commit messages (`src/lem/app/landing/pr_text.py:framed`). So the lead logs one decision, `--by lead`, that the branch deletes that item and closes it, which the pull request lists from the record (`pr_decisions.py:line_of`); and the lead's `report.md` says that the branch deletes the item, so that the landing writes no line of `stages/land.md` that the item stays (that line is for an item the branch left in the backlog).
   - Files: `src/lem/addons/inbox/asks.py`, `src/lem/addons/inbox/delivery.py`, `src/lem/app/asks/inbox_thread.py`, `src/lem/app/asks/carried.py`, `src/lem/app/asks/woken.py`, `src/lem/app/asks/old_listed.py`, `src/lem/model/owner/looks.py`, `src/lem/app/owner/sessions.py`, maybe a new module under `src/lem/app/asks/` for the take and its note, the backlog item.
2. **The row's words when the task's session is gone** (criterion 1). Tests first: the row's words have their entry today, `src/lem/board/views/waits/rows.py:wait`, and the Overview's way `src/lem/board/views/panel/ways.py:asked_way`, so the cases are calls of those with a `Seen` whose session is live, gone, and not known (None), and a red case tells the builder what to make.
   - `src/lem/board/views/where.py`: `CHOICE` keeps its words for a live session. For a session that is gone by the second rule of "Rules and their places" (`seen.session` not None and `seen.session.gone`), the row says: pick an option in the task's thread in your Inbox (no "or write your answer": only a session takes his own words, `took_inbox.held_of`, and `skills/lem/harness/claude-code/ask-owner.md`, "His words that Lem could not read"); the task's session ended; Lem keeps his pick on the task and tells him in the thread how to start the work; his pick starts no work by itself. For a session Lem cannot tell (`seen.session` is None, a list of the terminal that failed), the row says only where he picks, and names no session either way. `fixed_where` and `fixed_of` give the same words for both kinds of task where they lack the `Seen`; read their callers, and give the session's words only where the session is known to run.
   - `src/lem/board/views/panel/ways.py:asked_way`: "or type your answer in the task’s session on the Mac" only while the session is not gone; for a gone session, "Answer in the Inbox." with its link. `panel/now.py:where_of` gives this way in place of `fixed_of` when the Inbox's link works, so the Overview (`board/templates/task/now.html`) says the same as the row.
   - `lem waiting` (`src/lem/app/owner/said.py`) names no session for the choice row today; check it, and change nothing there that already holds.
   - Files: `src/lem/board/views/where.py`, `src/lem/board/views/panel/ways.py`, perhaps their callers in `src/lem/board/views/`.
3. **Documentation**: `skills/lem/stages/investigate.md`, step 4, the paragraph "A put ask waits in his Inbox, and the session stays open": add that when the session ends before his pick, the board's server keeps his answer on the task and tells him in the thread how to start the work, and that nothing acts on it. The writer checks `skills/lem/harness/claude-code/ask-owner.md` and `docs/phone.md` for a sentence that says only a session records an answer from the Inbox, and corrects each one that the change makes false.

## Decisions of the plan

- The server takes his pick, instead of a row that stays until he clears it. It rests on the ask ("Show what still needs the owner's action ... show how to continue from it"), on the ruling that the server "brings it his Inbox reply" and never decides (a take of his own words decides nothing), and on the cost: a row that waits for a clear asks the owner for one more act on each such task.
- His answer goes on the record of an ended task, which stays answered: the decided choice "A task that ended stays ended" (`docs/rulings/rulings.md`) forbids a move of its state, not a record of his answer.
- The note goes in the task's thread, where he answered, and the board shows no row after the take: what still needs his act is the start of a new task, which only he can give.
- No new record key: the existing `Answer`, `handled` and the server's send with an idempotency key carry the take and the note.
- A pick the take records is never followed by a session that acts on it: the take waits for a session that is gone by the second rule (plan talk, question 2), so a session that is listed but not drawn, which may still wake and take his reply (`investigate.md`, step 4), keeps it.

## What it will not verify

- A real Plannotator Inbox: the cases use the test Inbox (`tests/fakes/plannotator.py`) and disposable records, as the ask asks.
- A free-text answer with no option after the session is gone: the take does not record it (`took_inbox.held_of` keeps it for a session), the row goes on asking for a pick, and his words stay in the Inbox; no case checks a reader of such words, since this task adds none.

## Plan talk

Who argued the plan:

- The reviewer: Codex, model GPT 6.3 Astra, effort high, as its pane's status line showed them; the seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml` (this machine's choice), no stand-in. Another family than the defender's.
- The defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The say-back agreed with the criteria and the code (`asks.needs`, `waiting.choice_rows`, `where.CHOICE`): no question 1. The list, as the reviewer gave it:

2. What proves that the session ended. **Design choice.** The repair (commit 7ddad2ca6) added the rule "a session is gone only when Lem no longer counts it as the carrier" with `Session.gone`, at the cause; the reviewer then showed that its formula, `entry is None or not entry.live`, reads pane presence alone (`src/lem/app/sessions/listing.py:218`), so a listed shell whose agent ended stays not gone. Positions: the formula as written; against gone = `entry is None`, or not `entry.live`, or `entry.agent is False` past `agents.STARTING` (`src/lem/app/sessions/agents.py:82-89`). Step 5 takes it; its decision is logged below.
3. The order of the note and the write. **Design choice**, shared with 4. The repair corrected one false sentence (an answer from the Inbox owes no withdrawal, `src/lem/model/asks/answer_owes.py:withdrawal_of`); the race with `lem ask close` was refuted (a session's command, `skills/lem/harness/claude-code/ask-owner.md:479`) and the reviewer withdrew it. It held on the order: the note goes before the write, so after a failed write the owner holds the note while `choice_rows` still asks for his pick, against criterion 3 ("After that take") and the chart. Fact from 5: `took_inbox.one_ask` writes in `questions_of` before it returns.
4. The note's key and body. **Design choice**, shared with 3. The repair keyed the note `ASK_ID:taken` and quoted his own words of the take; the reviewer replayed it on the test Inbox: a note of his sent between a failed write and the retry changes the body under the same key, the Inbox refuses it (`plannotator-idempotency_key_reused`), and every retry fails before the write. Positions for 3 and 4 together: the note before the write with a fixed key, as the plan stands; against the write first and the note after it, with a way to owe the note again that the two-release rule allows.
5. The take through the server's port. Settled: the take reads each receipt's thread through `ServerInbox.thread` and builds the same `ThreadsRead` from a split of `inbox_thread.read` (commit 7ddad2ca6). Settled by the two, not checked by the review.
6. A failure while the Inbox does not run. Settled: `Delivery.run` writes one problem line when the door does not run and a task waits for the take (commit 7ddad2ca6); the condition is the take's own, not `asks.needs`, which takes unrelated effects. Settled by the two, not checked by the review.
7. The order and the deadline of the look. **Design choice.** Refuted twice (`door.py:17`, the `LATE` line of `effects.py:37-43`, today's sends starve the same way); the reviewer showed on a simulated clock (each read half of `door.SECONDS`, latency unmeasured) that the new reads of two answered tasks take each look before a live task's wake that succeeds today. Positions: the new reads share the folder order and the deadline; against the new reads after the existing work of each look.
8. The Overview's way to answer. Settled: `panel/ways.py:asked_way` says no session for a gone one (commit 7ddad2ca6); a session not known falls under 2. Settled by the two, not checked by the review.
9. "Or write your answer" for a gone session. Settled: the row asks only for an option, and his own words stay untaken in the Inbox (commit 7ddad2ca6). Settled by the two, not checked by the review.
10. Tests after. Settled: tasks 1 and 2 are tests first, with the cases named, the loss of the session after the pick among them (commit 7ddad2ca6). Settled by the two, not checked by the review.
11. The pull request's line on the backlog item. Settled: the lead logs a decision that the branch deletes the item, and `report.md` says so (commit 7ddad2ca6). Settled by the two, not checked by the review.

Mechanisms a repair added:

- `Session.gone` (question 2): sits on the decision "The server takes his pick", cited by criteria 2 and 4; the reviewer's word: at the cause; its formula is the design choice of 2.
- The problem line of `Delivery.run` for an Inbox that does not run (question 6): a layer over the existing look's problem lines, cited by criterion 6.

Raised after the first turn, not argued: none. Additions refused as unpriced: none from either side; the race of question 3 was refuted as unrealistic, and a rotation or priority for question 7 was named as an addition that would need its four things and not proposed.

What changed in the plan: "Rules and their places" got the second rule and its places (2, 8); task 1 got the gone test, the take's restriction to asks with no criteria and no mockup version, the split of `inbox_thread.read` (5), the no-withdrawal sentence (3), his words not taken (9), the note's key and quoted words (4), the problem line of `Delivery.run` (6), the decision and report line on the backlog item (11), tests first with its cases (10); task 2 got the words for a gone and an unknown session, `asked_way` (8, 9) and tests first (10); "Decisions of the plan" and "What it will not verify" got one line each (2, 9).
