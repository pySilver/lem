# The owner's Inbox reply reaches the task's own session

careful: yes, because the change decides which session takes the owner's Inbox reply, the proof of his word for acts such as Start again ("A decision that is the owner's is taken without him"), and a misrouted Start again ends a task and removes its worktree ("Lem changes a developer's repository without his word").

## Acceptance criteria

Size: full, because two separate paths route the owner's Inbox reply, and a wrong route reaches the proof of his word.

1. When a reviewer under `demo-task` has compacted and exited, the next question Lem's server asks the owner about `demo-task` is addressed to the session of `demo-task`, and his reply reaches that session exactly once.
   1. The session of `demo-task` opens and starts.
   2. A Codex reviewer starts under `demo-task`, compacts, and exits.
   3. The server puts a question of `demo-task` in his Inbox.
   4. The question names the session of `demo-task` as its recipient.
   5. He replies, and that session gets his reply once.
2. If a question about `demo-task` was addressed to a reviewer before this fix, his reply to it still reaches the session of `demo-task`: Lem's server wakes that session once with `lem: demo-task inbox`, never again for the same reply, and when no session of `demo-task` is open at his reply, the next session that opens for it is woken once.
3. After the session of `demo-task` restarts in its own terminal pane (its context is compacted, it is cleared, or it resumes), the next question Lem asks the owner about `demo-task` is still addressed to that session.
4. When a session with no task asks the owner whether to start `demo-task` again and he picks Start again, only the session of `demo-task` gets his answer, once, and the session that asked does nothing; when no session of `demo-task` is open at his answer, the next session that opens for it gets his answer once.
   1. A session with no task runs `lem task again demo-task --ask`.
   2. The question waits in the thread of `demo-task` in his Inbox.
   3. He picks Start again.
   4. The session of `demo-task` gets his answer once, and runs `lem task again demo-task --reply ID`.
   5. The session that asked takes no step.
5. If the owner picks Start again on an older question after a newer Start again question about `demo-task` went out, Lem refuses that answer with a line that says a newer question replaced it, every other check on his word stays as it is, and the task, its branch and its worktree stay as they were.

## How it works

A reply goes to the session its question names, or the server brings it there:

```mermaid
flowchart TD
  A["He replies in the task's thread"] --> B{"Which session does the question name?"}
  B -->|"the task's own session"| C["That session gets the reply once"]
  B -->|"a session that no longer carries the task"| D["The server reads the thread"]
  D --> E["It wakes the task's session once"]
  C --> F{"Does the reply answer the newest question?"}
  E --> F
  F -->|"yes"| G["The session runs the act with his proof"]
  F -->|"no"| H["Lem refuses it, and nothing changes"]
```

The task's own session is the session that its newest open started. Its line in the task's `sessions.jsonl` is the first line at or after that open in the open's agterm pane. Later lines are its own when they carry the same agent session id (a compaction), or when they are a `clear` or a `resume` in that pane (a restart of the agent in the same pane). Every other line, a reviewer of the review tool or a Codex worker of a seat, which start with `startup` and an id of their own, is not the task's session, also when it is newer and also when it is in the history from before this fix. The read is at the reader, so no line of the record changes form.

## Rules and their places

**The session a reply reaches is the task's own session, by the rule of "How it works".** Searched as `reply_line`, `reached(`, `session_of`, `live_of`, `agent_session`, `pane`, `hand_on`, `put_on_record`, `woke_to`, `woke=`, and one layer up and down: its callers, the writers of `sessions.jsonl` and the readers of it.

- `src/lem/app/sessions/reply_line.py:reached`: the rule itself. It takes the open that carries the task, its moment and its agterm session, in place of the moment alone: a line is in "the open's agterm pane" when its `pane` is the open's `session` (task 1).
- `src/lem/addons/inbox/live.py:session_of` and `live_of`: the recipient of the server's questions, and the live session of the reply check (`addons/inbox/replies.py:gone`); they pass the open of `log.carrier` to `reached` and change with it. With no carrier open, they keep today's moment, `look.session.since`, and match no pane (task 1).
- `src/lem/app/sessions/listing.py:entry`: `harness` and `agent_session` of `lem session list`; passes its open to `reached` and changes with it (task 1).
- `src/lem/addons/inbox/replies.py:reply` and `src/lem/addons/inbox/records.py:Entry`: the server keeps every session it woke for a reply, in a new key of `Entry` beside `woke_to`, and wakes a session only when it is not among them, so that a session woken once is never woken again for the same reply, also after a clear to another conversation and a resume back to it (decision 12, criterion 2); `src/lem/addons/inbox/delivery.py`, which carries `woke` and `woke_to` from an old entry to the one that replaces it, carries the new key too (task 1).
- The writers the rule reads, left as they are: `src/lem/hooks/session.py:framed` writes `AGTERM_SESSION_ID` as a line's `pane`, which is the `session` of the open that started it; `src/lem/app/sessions/opening_here.py:put_on_record` writes the line of a here open; `src/lem/app/sessions/handing.py:hand_on` opens the fresh session of a hand-over, a new open in a new agterm session, whose first line is that session's own.
- Left as they are, because they answer another question: `app/owner/word_typed.py` (which tasks a session holds, the proof of his word), `app/sessions/signs.py`, `app/sessions/limit_look.py`, `addons/cast/setup.py`, `adapters/claude_task_map.py`, `adapters/harness_codex.py`, `addons/scan/transcripts.py` (usage and transcripts of every session of the task, reviewers too).

**A start again asked from another session goes to the task's own session, and the session hears his pick in one place.** Searched as `again_ask`, `inboxes.bound`, `send(`, `again.json`, `asks` of `records/again.py`, `again_file.`, `newest(`, `pending(`, `needs(`, `replies_after`, `owners_after`, `of_thread`, `unhandled_of`, `fresh(`, `reply_to`, `class Message`, `lem ask took`, and one layer up and down: the writers of `again.json`, the server's look, and the session's texts on an Inbox reply.

- `src/lem/app/tasks/again_ask.py:sent`: sends the question as the task's own session (the line of task 1, named by `identity.named`, as the server's `addons/inbox/client.py:send` names a session) while one is live, else as nobody (`adapters/plannotator_inbox.py:callerless`), never as the caller; it writes that recipient into the ask (task 2).
- `src/lem/records/again.py:Asked`: a new key `to`, the recipient the question went to, beside the old keys; written once, by the existing write of the ask (`again_file.asked`). No other new writer of `again.json` (task 2).
- `src/lem/app/asks/show.py:show`: the one place a session hears his pick. It lists each reply of the owner's that picks Start again on any ask of `again.json` while the file holds no intent, each with its reply id and the line `lem task again SLUG --reply ID`; the run of a pick on an earlier ask says the line of criterion 5 and changes nothing (decision 10) (task 2).
- The server's look, `src/lem/addons/inbox/workspace.py:watched` and a step beside `addons/inbox/asks.py:acted`: a task whose `again.json` holds an ask with a question and no intent makes the look needed, and the look reads that question's thread for his replies after it; the look wakes the live session of the task with `lem: SLUG inbox` when the ask's `to` is not that session, or the ask has no `to`, once for each session and reply. The mark of that wake is a new key of the server's own record (`addons/inbox/records.py:Record`), which only the look writes, under its lock (`store.LOCK`) (task 2).
- Each reader of a thread for the replies to another question skips an owner message whose `reply_to` is the message of an ask of `again.json`, so that only the start again's own path carries his pick (decision 11) (task 2): `src/lem/addons/inbox/replies.py:replies_after`, the server's wake for its own questions, with `reply_to` added to the type it decodes, `src/lem/addons/inbox/messages.py:Message`, which keeps only `id` and `author` today; `src/lem/app/asks/replies.py:of_thread`, which the list of `lem ask show` (`unhandled`), `app/asks/inbox_thread.py:unhandled_of` and `app/asks/criteria_read.py` read through; and `src/lem/app/asks/replies.py:owners_after`, which `app/asks/woken.py:fresh` and `app/asks/old_listed.py:replies_to` read through.
- `src/lem/app/tasks/again_word.py:newest`: the ask whose question message is latest in the task's Inbox thread, the order in which the questions went out, which the run reads for his reply already; not the latest `at` and not the last ask of the file, which a slow send can put out of that order (decision 9). An ask with no question (a talk's line, a spent word) keeps its place by its `at` among them (task 2).
- `src/lem/app/tasks/again.py:started`: the refusal of a `--reply` that answers an earlier ask, before `again_file.pending` is read, so that it holds with an intent on record too; a call with no proof finishes an intent as today (`skills/lem/stages/again.md`, "Its refusals") (task 2).
- `skills/lem/prompts/session.md`, the wake `inbox`, `skills/lem/harness/claude-code/ask-owner.md`, "inbox-reply", and the part of `skills/lem/harness/codex.md` that says the same: a Start again pick that `lem ask show` lists is the proof of `lem task again SLUG --reply ID`, never of `lem ask took` (task 2).

## Tasks

1. **The reply reaches the task's own session.** Serves criteria 1, 2 and 3. `reply_line.reached` takes the open that carries the task (its moment and its agterm session) and returns the open's session and its own later lines by the rule above, and no other line; `live.session_of`, `live_of` and `listing.entry` pass it that open. The server keeps every session it woke for a reply beside `Entry.woke_to` and wakes none of them twice (decision 12): the addition's four things are the failure (one session woken twice for one reply), its input (a clear to another conversation and a resume back, before the session acts), realistic here (both are plain commands in the task's pane), and what breaks without it (criterion 2: "never again for the same reply"). The docstrings of `reply_line.py` and `replies.py` say the new rules. Files: `src/lem/app/sessions/reply_line.py`, `src/lem/addons/inbox/live.py`, `src/lem/app/sessions/listing.py`, `src/lem/addons/inbox/replies.py`, `src/lem/addons/inbox/records.py`, `src/lem/addons/inbox/delivery.py`. Tests first: the rule takes facts and gives a line, so new rows of the table that already tests it, `test_lem_session_list_names_the_agent_and_the_id_the_owners_inbox_reply_reaches` in `tests/unit/sessions/test_here_shape.py`, tell the builder what to make: a reviewer's `startup` and `compact` after the session, of Claude Code and of Codex, in the same agterm session; the session's own `compact`, its `clear` and its `resume`; and a fresh session after a hand-over, a new open in another agterm session with the old session's lines before it. No row for a fork or a line before the open: the table has both.
2. **Start again from another session reaches the task's session once.** Serves criteria 4 and 5. By the places of the second rule above:
   - **The send.** `again_ask.sent` sends the question as the task's live session (the line of task 1), else as nobody, never as the caller, and writes the recipient into `Asked.to`. The asking session gets no reply to act on.
   - **The one place a session hears it.** `lem ask show` lists each reply of his that picks Start again on any ask of `again.json`, each with its id and the line `lem task again SLUG --reply ID`, while the file holds no intent; the run of a pick on an earlier ask says the line of criterion 5 and changes nothing. A session that started before his reply hears it when the server wakes it; one that starts after it hears it at its start. A session that got the reply from Plannotator runs `lem ask show` too, as for any reply (`inbox-reply`). The session's texts say that such a listed pick goes to `lem task again`, never to `lem ask took`.
   - **The server's wake.** The look wakes the live session with `lem: SLUG inbox` when the ask's `to` is not that session, once for each session and reply, as the server's wake of its own questions does (`addons/inbox/replies.py`, `Entry.woke_to`). Its mark is in the server's own record, which only the look writes under its lock, so `again.json` gets no writer that races its other writers.
   - **His pick is heard once.** The readers of `Task.asks` and of the server's questions skip a message whose `reply_to` is an ask of `again.json`, so his pick wakes and is listed only by this path: `of_thread` and `owners_after` of `app/asks/replies.py`, and `replies_after` of the server, whose `Message` type takes `reply_to`.
   - **What counts as heard.** The run of `lem task again SLUG --reply ID` writes the intent, and from then on `lem ask show` lists the pick no more; the task then ends, so a second run of the same pick meets the refusal of an ended task or finishes the same intent. Before that run, each fresh session of the task hears it once, as criterion 2 says for the server's questions.
   - **The proof stays as it is.** The receipt stays in `again.json`, and `again_word` binds his reply to the newest ask, now the ask whose question is latest in the thread. One line changes: a reply that picks Start again on an earlier ask of the task (its `message_id` among the messages of the earlier asks of `again.json`) is refused with a line of its own that says a newer question replaced it, in place of today's "sends no answer of the owner's to Lem's question" (`app/owner/word_reply.py:81-84`). `again.started` runs this check before it reads the intent, so it holds with an intent on record too. It is a check of the start again's own, against its earlier asks, and not `reply_older.elsewhere` (`app/owner/reply_older.py:21-42`), which matches an answer on any message of the thread and speaks of a review and a merge.
   - **Two releases.** `Asked.to` and the server's mark are new keys beside the old ones. The release before drops both when it writes the file or the record; then the look wakes the live session for that ask once more, and no second act follows, by "What counts as heard".

   The docstrings of `again_ask.py`, `again.py` (the record), `show.py` and `replies.py` say it. Files: `src/lem/app/tasks/again_ask.py`, `src/lem/records/again.py`, `src/lem/app/tasks/again_word.py`, `src/lem/app/tasks/again.py`, `src/lem/app/asks/show.py`, `src/lem/app/asks/replies.py`, `src/lem/addons/inbox/replies.py`, `src/lem/addons/inbox/messages.py`, `src/lem/addons/inbox/workspace.py`, `src/lem/addons/inbox/asks.py` or a module beside it, `src/lem/addons/inbox/records.py`, `skills/lem/prompts/session.md`, `skills/lem/harness/claude-code/ask-owner.md`, `skills/lem/harness/codex.md`. Tests after, by the test rules of `AGENTS.md`: the refusal of a stale pick with an intent on record and without one; the newest ask by the thread's order, with a slow send that posts out of the order of `at`; and one table test that reads an `again.json` and a server record of the release before's form and finds each old key in what the new code writes.
3. **The check on a live Inbox, then the items go.** Serves criteria 1, 2, 3 and 4. A builder runs these cases end to end with a Plannotator Inbox of its own (a scratch home and port, never the owner's) and disposable tasks in a throwaway repository, writes what it saw into `live-check.md` in the task directory, and leaves nothing behind:
   1. a reviewer compacts and exits under the task; the server's next question names the task's session, and his reply reaches it;
   2. a question that the base's code addressed to that reviewer; his reply to it wakes the task's session once;
   3. a fresh session after a hand-over; his reply to the next question reaches it;
   4. Start again asked from a session of no task; his pick reaches the task's session once, and the asking session takes no step;
   5. his pick on an older Start again question after a newer one; Lem refuses it, and the task stays as it was.

   No code. When every case ran as the criteria say, the builder removes `docs/backlog/a-review-process-can-become-the-recipient-of-an-inbox-question.md` and `docs/backlog/an-ask-of-the-start-again-from-another-session-never-wakes-the-task-s-session.md` in one commit. When a case could not run, or ran otherwise, both items stay, and `live-check.md` says which case and why. The builders of tasks 1 and 2 remove no item.

## Decisions

- **Task 1 reads, and writes nothing new.** A key on a reviewer's line would be a change of the record's form (two releases) and would not fix the lines already in the history, which criterion 2 and the ask name. The rule of "How it works" uses keys every line already has.
- **The start again's ask stays in `again.json`, outside `Task.asks`.** The existing code keeps it there (`again_ask.py`'s docstring: "never into the task's record"), so its pick gets a path of its own, and the readers of `Task.asks` and of the server's questions skip it.
- **The server's mark of its wake is in the server's own record, not in `again.json`.** Every writer of `again.json` reads it and writes it whole with no lock (`again_file.asked`, `spent`, `intended`, `learned`, `ended`); a mark written by the look beside them could put back an older copy over a newer ask or an intent. The server's record has one writer, the look, under its lock.
- **"Once" is once for each session of the task, until the run writes the intent.** After a hand-over before the run, the fresh session hears the same pick once more, as the server's wake of its own questions does today: else a session that stopped before it acted loses his answer. The server keeps every session it woke, so none is woken twice (decision 12). After the intent, nobody hears it again.
- **The other readers of `sessions.jsonl` keep reading every line.** Usage, transcripts and the proof of his word read all sessions of the task on purpose; a reviewer's usage counts.
- **The two mockup restart cases stay two cases.** `test_a_restart_after_the_take_finds_his_answer_and_its_note` and `test_a_retry_of_the_next_version_s_send_finds_his_answer_as_it_was` in `tests/unit/asks/test_mockup_end.py` stay separate functions; no builder and no tester joins them into one table, as the ask says.

## What it will not verify

- Whether the review tool ever resumes a reviewer (`codex exec resume`) in the task's pane: such a line would count as the task's. The record of task `keep-reasons-through-compaction` (2026-12-16 to 17) shows reviewers write only `startup` and `compact`.

## Plan talk

Who argued the plan:

- The reviewer: Codex, `gpt-6.3-astra` at `high` (its pane's status line: "GPT 6.3 Astra high"), the seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`. Not a stand-in. Another family than the defender's.
- The defender: Claude Code, Opus 5.5 at `high` (its pane's status line: "Opus 5.5 high").

Six turns, ten questions (2 to 11; the say-back agreed with the criteria and the code, so there is no question 1). Turns, word for word for the first: `talk-turns.md` in the task directory.

The list, as the reviewer gave it, and how each ended:

2. **The "once" mark in `again.json` races its whole-file writers.** Settled: the mark moved to the server's own record, which only the look writes under `store.LOCK` (`addons/inbox/workspace.py:watched`); `again.json` gets only `Asked.to`, written by the existing `again_file.asked`. Reviewer: closed, at the cause. Repair 520225fe8, a changed decision. Settled by the two, not checked by the review.
3. **An unfinished intent skips the refusal of a stale pick** (`app/tasks/again.py:started` takes the intent before `proven`). Settled: the check runs in `again.started` before the intent is read; a call with no proof still finishes the intent. Reviewer: closed, layer over the recovery from an unfinished intent (existing code, `again.started`; `stages/again.md`, "Its refusals"). Repair 520225fe8. Settled by the two, not checked by the review.
4. **Send order is not receipt order.** Design choice. The plan: the newest ask is the one with the latest `at` (repair 520225fe8), and a run that reads the file before a newer ask lands acts on the newest question at his pick (criterion 5). The reviewer: with A's status call stalled, B posts first and A after; the latest `at` takes B, which the thread shows as the older question (a fake clock run of `again_ask.asked`); asks overlap when the task's session asks again after a refusal (`stages/again.md`, "Changes in the worktree"). Taken up by `stages/plan.md`, step 5; the decision it logs is below.
5. **No one place hears an older pick.** Design choice on part (a); parts (b) and (c) closed. The plan: `lem ask show` is the one place a session hears a pick, and it lists the newest ask's pick only (`app/asks/show.py:show`). The reviewer: after a hand-over, the owner's pick on an older ask never reaches `again.started`, so criterion 5's refusal line is never said. Taken up by `stages/plan.md`, step 5.
6. **The places that skip a start again's pick are wrong.** Design choice on the rule's places. The plan: the thread readers skip a message whose `reply_to` is an ask of `again.json`, named as `addons/inbox/replies.py:replies_after` and `app/asks/replies.py:owners_after`. The reviewer: `addons/inbox/messages.py:Message` keeps only `id` and `author`, and is not in task 2; `lem ask show`'s list and `inbox_thread.unhandled_of` go through `app/asks/replies.py:of_thread`, which never calls `owners_after`. Taken up by `stages/plan.md`, step 5.
7. **A, clear to B, resume A wakes A twice for one reply** (`addons/inbox/replies.py:reply`, `Entry.woke_to`). Design choice. The plan: the base's `Entry.woke_to` stays; the case needs a return to A before the act, and costs one wake and one `lem ask show`, with no second act. The reviewer: criterion 2 counts wakes, and A gets two. Taken up by `stages/plan.md`, step 5.
8. **A session can hear the same pick twice before the intent** (its start's `lem ask show`, then the server's wake). Design choice. The plan: the run's intent is what counts as heard, the same "once" as `app/asks/woken.py:fresh` gives every ask today (one wake for each session and reply, one act). The reviewer: criterion 4 names receipt and the act apart, and the same session gets the same command twice. Taken up by `stages/plan.md`, step 5.
9. **No case checks the fresh session after a hand-over, and `reached` takes only a moment.** Settled: `reached` takes the open that carries the task and matches a line's `pane` to the open's `session`; the writers it reads are listed; task 1 has a hand-over row and task 3 a live case. Reviewer: closed, at the cause. Repair 520225fe8. Settled by the two, not checked by the review.
10. **The items could go before the live check ran.** Settled: tasks 1 and 2 remove no item; task 3 removes both only when its five cases ran as the criteria say. Reviewer: closed, at the cause. Repair 520225fe8. Settled by the two, not checked by the review.
11. **No two-release test for `again.json`, and task 1's rows repeat a table.** Settled: task 2 has one table test of the release before's `again.json` and server record; task 1 adds rows only for the new break to the existing table. Reviewer: closed, at the cause. Repair 520225fe8. Settled by the two, not checked by the review.

Mechanisms the repairs added, each with the decision it sits on and the reviewer's word:

- The server's wake mark in its own record (question 2): it sits on the decision "The server's mark of its wake is in the server's own record", which the repair changed. Closed, at the cause.
- The stale-pick check before the intent (question 3): a layer over the recovery from an unfinished intent, cited to existing code (`again.started`) and `stages/again.md`, "Its refusals". Closed, layer.
- `lem ask show`'s listing of a pick, the server's wake for it, `Asked.to`, and the skip of its reply in the other readers (questions 5, 6 and 8): each sits on the decision "The start again's ask stays in `again.json`, outside `Task.asks`", cited to existing code (`again_ask.py`'s docstring: "never into the task's record"). Each ended as a design choice; three questions named that one decision.

Raised after the first turn, not argued: none.

Refused as unpriced: a set of woken sessions in the server's record (question 7): its input, a clear then a resume back to the woken conversation before the act, is not realistic here, and without it one turn is the cost.

What changed in the plan, by question and by task: `## Rules and their places` (questions 2 to 6, 8 and 9); task 1 (question 9: `reached` takes the open; question 11: new rows only); task 2 (questions 2 to 6 and 8: the send, the one place, the server's wake, the skip, what counts as heard, the newest by `at`, the check before the intent, two releases; question 11: the two-release test); task 3 (questions 9 and 10: five live cases, then the items); `## Decisions` (questions 2, 5 and 7: three new decisions).
