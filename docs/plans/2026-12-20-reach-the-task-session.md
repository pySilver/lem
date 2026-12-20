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

**The session a reply reaches is the task's own session, by the rule of "How it works".** Searched as `reply_line`, `reached(`, `session_of`, `live_of`, `agent_session`, and one layer up and down: its callers and the readers of `sessions.jsonl`.

- `src/lem/app/sessions/reply_line.py:reached`: the rule itself (task 1).
- `src/lem/addons/inbox/live.py:session_of` and `live_of`: the recipient of the server's questions, and the live session of the reply check (`addons/inbox/replies.py:gone`); they call `reached` and change with it (task 1).
- `src/lem/app/sessions/listing.py:entry`: `harness` and `agent_session` of `lem session list`; calls `reached` and changes with it (task 1).
- Left as they are, because they answer another question: `app/owner/word_typed.py` (which tasks a session holds, the proof of his word), `app/sessions/signs.py`, `app/sessions/limit_look.py`, `addons/cast/setup.py`, `adapters/claude_task_map.py`, `adapters/harness_codex.py`, `addons/scan/transcripts.py` (usage and transcripts of every session of the task, reviewers too).

**A start again asked from another session goes to the task's own session.** Searched as `again_ask`, `inboxes.bound`, `send(`, `again.json`, `asks` of `records/again.py`.

- `src/lem/app/tasks/again_ask.py:sent`: names the task's own session as the recipient when the caller is not that session (task 2).
- The reply check of the server (`addons/inbox/replies.py`) or `lem ask show` (`app/asks/show.py`): the task's session hears a Start again that came while no session of the task took it, once (task 2; the builder picks the one place).

## Tasks

1. **The reply reaches the task's own session.** Serves criteria 1, 2 and 3. `reply_line.reached` takes the open's session and its own later lines by the rule above, and no other line; `live.session_of`, `live_of` and `listing.entry` follow it. The docstring of `reply_line.py` says the new rule. The builder removes `docs/backlog/a-review-process-can-become-the-recipient-of-an-inbox-question.md`. Files: `src/lem/app/sessions/reply_line.py`, perhaps `src/lem/addons/inbox/live.py` and `src/lem/app/sessions/listing.py`. Tests first: the rule takes facts and gives a line, so a table of `reached` cases (a reviewer's startup and compact after the session, the session's own compact, its clear, its resume, a fork, a line before the open) tells the builder what to make.
2. **Start again from another session reaches the task's session once.** Serves criteria 4 and 5. `again_ask.sent` sends the question as the task's own session (the line of task 1) when the caller is another session; when the task has no live session at the ask, or the session it named is gone at his answer, the next live session of the task hears his reply once through the server's reply check or `lem ask show`. The "once" takes a mark of what a session heard beside the ask in `again.json` (`records/again.py:Asked`), under the two-release rule of `AGENTS.md`: a new key beside the old ones, which the release before may drop, so that at worst a session hears the same answer twice and its `--reply` run of it refuses the second time. The proof stays as it is: the receipt stays in `again.json`, and `again_word` binds his reply to the newest ask. One line changes: a reply that picks Start again on an earlier ask of the task (its `message_id` among the earlier `Asked` of `again.json`) is refused with a line of its own that says a newer question replaced it, in place of today's "sends no answer of the owner's to Lem's question" (`app/owner/word_reply.py:81-84`). It is a check of the start again's own, against its earlier asks, and not `reply_older.elsewhere` (`app/owner/reply_older.py:21-42`), which matches an answer on any message of the thread and speaks of a review and a merge. The asking session gets nothing to act on. The docstring of `again_ask.py` says it. The builder removes `docs/backlog/an-ask-of-the-start-again-from-another-session-never-wakes-the-task-s-session.md`. Files: `src/lem/app/tasks/again_ask.py`, `src/lem/records/again.py`, `src/lem/app/tasks/again_word.py`, one of `src/lem/addons/inbox/replies.py` or `src/lem/app/asks/show.py`. Tests after: where the hearing goes decides where its test belongs.
3. **The check on a live Inbox.** Serves criteria 1, 2, 3 and 4. A builder runs the two cases end to end with a Plannotator Inbox of its own (a scratch home and port, never the owner's) and disposable tasks in a throwaway repository, writes what it saw into `live-check.md` in the task directory, and leaves nothing behind. It checks a normal restart of a task session too. No code; it reports each case as seen, or the reason it could not run.

## Decisions

- **Task 1 reads, and writes nothing new.** A key on a reviewer's line would be a change of the record's form (two releases) and would not fix the lines already in the history, which criterion 2 and the ask name. The rule of "How it works" uses keys every line already has.
- **The other readers of `sessions.jsonl` keep reading every line.** Usage, transcripts and the proof of his word read all sessions of the task on purpose; a reviewer's usage counts.
- **The two mockup restart cases stay two cases.** `test_a_restart_after_the_take_finds_his_answer_and_its_note` and `test_a_retry_of_the_next_version_s_send_finds_his_answer_as_it_was` in `tests/unit/asks/test_mockup_end.py` stay separate functions; no builder and no tester joins them into one table, as the ask says.

## What it will not verify

- Whether the review tool ever resumes a reviewer (`codex exec resume`) in the task's pane: such a line would count as the task's. The record of task `keep-reasons-through-compaction` (2026-12-16 to 17) shows reviewers write only `startup` and `compact`.
