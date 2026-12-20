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

**The session a reply reaches is the task's own session, by the rule of "How it works".** Searched as `reply_line`, `reached(`, `session_of`, `live_of`, `agent_session`, `pane`, `hand_on`, `put_on_record`, and one layer up and down: its callers, the writers of `sessions.jsonl` and the readers of it.

- `src/lem/app/sessions/reply_line.py:reached`: the rule itself. It takes the open that carries the task, its moment and its agterm session, in place of the moment alone: a line is in "the open's agterm pane" when its `pane` is the open's `session` (task 1).
- `src/lem/addons/inbox/live.py:session_of` and `live_of`: the recipient of the server's questions, and the live session of the reply check (`addons/inbox/replies.py:gone`); they pass the open of `log.carrier` to `reached` and change with it. With no carrier open, they keep today's moment, `look.session.since`, and match no pane (task 1).
- `src/lem/app/sessions/listing.py:entry`: `harness` and `agent_session` of `lem session list`; passes its open to `reached` and changes with it (task 1).
- The writers the rule reads, left as they are: `src/lem/hooks/session.py:framed` writes `AGTERM_SESSION_ID` as a line's `pane`, which is the `session` of the open that started it; `src/lem/app/sessions/opening_here.py:put_on_record` writes the line of a here open; `src/lem/app/sessions/handing.py:hand_on` opens the fresh session of a hand-over, a new open in a new agterm session, whose first line is that session's own.
- Left as they are, because they answer another question: `app/owner/word_typed.py` (which tasks a session holds, the proof of his word), `app/sessions/signs.py`, `app/sessions/limit_look.py`, `addons/cast/setup.py`, `adapters/claude_task_map.py`, `adapters/harness_codex.py`, `addons/scan/transcripts.py` (usage and transcripts of every session of the task, reviewers too).

**A start again asked from another session goes to the task's own session, and the session hears his pick in one place.** Searched as `again_ask`, `inboxes.bound`, `send(`, `again.json`, `asks` of `records/again.py`, `again_file.`, `newest(`, `pending(`, `needs(`, `replies_after`, `owners_after`, `fresh(`, `reply_to`, `lem ask took`, and one layer up and down: the writers of `again.json`, the server's look, and the session's texts on an Inbox reply.

- `src/lem/app/tasks/again_ask.py:sent`: sends the question as the task's own session (the line of task 1, named by `identity.named`, as the server's `addons/inbox/client.py:send` names a session) while one is live, else as nobody (`adapters/plannotator_inbox.py:callerless`), never as the caller; it writes that recipient into the ask (task 2).
- `src/lem/records/again.py:Asked`: a new key `to`, the recipient the question went to, beside the old keys; written once, by the existing write of the ask (`again_file.asked`). No other new writer of `again.json` (task 2).
- `src/lem/app/asks/show.py:show`: the one place a session hears his pick. It lists the owner's reply that picks Start again on the newest ask of `again.json` while the file holds no intent, with its reply id and the line `lem task again SLUG --reply ID` (task 2).
- The server's look, `src/lem/addons/inbox/workspace.py:watched` and a step beside `addons/inbox/asks.py:acted`: a task whose `again.json` holds such a reply makes the look needed; the look wakes the live session of the task with `lem: SLUG inbox` when the ask's `to` is not that session, or the ask has no `to`, once for each session and reply. The mark of that wake is a new key of the server's own record (`addons/inbox/records.py:Record`), which only the look writes, under its lock (`store.LOCK`) (task 2).
- `src/lem/addons/inbox/replies.py:replies_after` and `src/lem/app/asks/replies.py:owners_after` (and so `woken.fresh` and the replies `lem ask show` lists for `Task.asks`): skip an owner message whose `reply_to` is the message of an ask of `again.json`, so that only the start again's own path carries his pick (task 2).
- `src/lem/app/tasks/again_word.py:newest`: the ask with the latest `at`, the moment `again_ask.asked` takes before its send, not the last in the file (task 2).
- `src/lem/app/tasks/again.py:started`: the refusal of a `--reply` that answers an earlier ask, before `again_file.pending` is read, so that it holds with an intent on record too; a call with no proof finishes an intent as today (`skills/lem/stages/again.md`, "Its refusals") (task 2).
- `skills/lem/prompts/session.md`, the wake `inbox`, `skills/lem/harness/claude-code/ask-owner.md`, "inbox-reply", and the part of `skills/lem/harness/codex.md` that says the same: a Start again pick that `lem ask show` lists is the proof of `lem task again SLUG --reply ID`, never of `lem ask took` (task 2).

## Tasks

1. **The reply reaches the task's own session.** Serves criteria 1, 2 and 3. `reply_line.reached` takes the open that carries the task (its moment and its agterm session) and returns the open's session and its own later lines by the rule above, and no other line; `live.session_of`, `live_of` and `listing.entry` pass it that open. The docstring of `reply_line.py` says the new rule. Files: `src/lem/app/sessions/reply_line.py`, `src/lem/addons/inbox/live.py`, `src/lem/app/sessions/listing.py`. Tests first: the rule takes facts and gives a line, so new rows of the table that already tests it, `test_lem_session_list_names_the_agent_and_the_id_the_owners_inbox_reply_reaches` in `tests/unit/sessions/test_here_shape.py`, tell the builder what to make: a reviewer's `startup` and `compact` after the session, of Claude Code and of Codex, in the same agterm session; the session's own `compact`, its `clear` and its `resume`; and a fresh session after a hand-over, a new open in another agterm session with the old session's lines before it. No row for a fork or a line before the open: the table has both.
2. **Start again from another session reaches the task's session once.** Serves criteria 4 and 5. By the places of the second rule above:
   - **The send.** `again_ask.sent` sends the question as the task's live session (the line of task 1), else as nobody, never as the caller, and writes the recipient into `Asked.to`. The asking session gets no reply to act on.
   - **The one place a session hears it.** `lem ask show` lists his reply that picks Start again on the newest ask, with its id and the line `lem task again SLUG --reply ID`, while `again.json` holds no intent. A session that started before his reply hears it when the server wakes it; one that starts after it hears it at its start. A session that got the reply from Plannotator runs `lem ask show` too, as for any reply (`inbox-reply`). The session's texts say that such a listed pick goes to `lem task again`, never to `lem ask took`.
   - **The server's wake.** The look wakes the live session with `lem: SLUG inbox` when the ask's `to` is not that session, once for each session and reply, as the server's wake of its own questions does (`addons/inbox/replies.py`, `Entry.woke_to`). Its mark is in the server's own record, which only the look writes under its lock, so `again.json` gets no writer that races its other writers.
   - **His pick is heard once.** The readers of `Task.asks` and of the server's questions skip a message whose `reply_to` is an ask of `again.json`, so his pick wakes and is listed only by this path.
   - **What counts as heard.** The run of `lem task again SLUG --reply ID` writes the intent, and from then on `lem ask show` lists the pick no more; the task then ends, so a second run of the same pick meets the refusal of an ended task or finishes the same intent. Before that run, each fresh session of the task hears it once, as criterion 2 says for the server's questions.
   - **The proof stays as it is.** The receipt stays in `again.json`, and `again_word` binds his reply to the newest ask, now the one with the latest `at`. One line changes: a reply that picks Start again on an earlier ask of the task (its `message_id` among the messages of the earlier asks of `again.json`) is refused with a line of its own that says a newer question replaced it, in place of today's "sends no answer of the owner's to Lem's question" (`app/owner/word_reply.py:81-84`). `again.started` runs this check before it reads the intent, so it holds with an intent on record too. It is a check of the start again's own, against its earlier asks, and not `reply_older.elsewhere` (`app/owner/reply_older.py:21-42`), which matches an answer on any message of the thread and speaks of a review and a merge.
   - **Two releases.** `Asked.to` and the server's mark are new keys beside the old ones. The release before drops both when it writes the file or the record; then the look wakes the live session for that ask once more, and no second act follows, by "What counts as heard".

   The docstrings of `again_ask.py`, `again.py` (the record), `show.py` and `replies.py` say it. Files: `src/lem/app/tasks/again_ask.py`, `src/lem/records/again.py`, `src/lem/app/tasks/again_word.py`, `src/lem/app/tasks/again.py`, `src/lem/app/asks/show.py`, `src/lem/app/asks/replies.py`, `src/lem/addons/inbox/replies.py`, `src/lem/addons/inbox/workspace.py`, `src/lem/addons/inbox/asks.py` or a module beside it, `src/lem/addons/inbox/records.py`, `skills/lem/prompts/session.md`, `skills/lem/harness/claude-code/ask-owner.md`, `skills/lem/harness/codex.md`. Tests after, by the test rules of `AGENTS.md`: the refusal of a stale pick with an intent on record and without one; the newest ask by `at`; and one table test that reads an `again.json` and a server record of the release before's form and finds each old key in what the new code writes.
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
- **"Once" is once for each session of the task, until the run writes the intent.** After a hand-over before the run, the fresh session hears the same pick once more, as the server's wake of its own questions does today (`Entry.woke_to`): else a session that stopped before it acted loses his answer. After the intent, nobody hears it again.
- **The other readers of `sessions.jsonl` keep reading every line.** Usage, transcripts and the proof of his word read all sessions of the task on purpose; a reviewer's usage counts.
- **The two mockup restart cases stay two cases.** `test_a_restart_after_the_take_finds_his_answer_and_its_note` and `test_a_retry_of_the_next_version_s_send_finds_his_answer_as_it_was` in `tests/unit/asks/test_mockup_end.py` stay separate functions; no builder and no tester joins them into one table, as the ask says.

## What it will not verify

- Whether the review tool ever resumes a reviewer (`codex exec resume`) in the task's pane: such a line would count as the task's. The record of task `keep-reasons-through-compaction` (2026-12-16 to 17) shows reviewers write only `startup` and `compact`.
