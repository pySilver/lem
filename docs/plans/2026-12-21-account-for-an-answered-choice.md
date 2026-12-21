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

- **The board's server puts the owner's own Inbox answer on an answered task's record only when no session of the task is live, by the same take as `lem ask took`, and decides nothing from it.** The rule "only a session records an answer" changes for this one case. Search: `only a session`, `records no answer`, `records an answer`, `decides nothing` under `src/lem`, and one layer up, the callers of `carried.owed` and `asks.one` (`src/lem/addons/inbox/asks.py`). Places, all task 1's:
  - `src/lem/addons/inbox/asks.py`: `needs` (an ended task counts only for its asks that owe an effect today), `one` and `alone` (an ended task goes to `alone` also with a live session: the new take must test the session itself);
  - `src/lem/app/asks/carried.py`: module docstring, line 13, and the new take beside `owed`;
  - `src/lem/app/asks/woken.py`: docstring, line 12;
  - `src/lem/app/asks/old_listed.py`: docstring, line 11.

## Tasks

1. **The server takes an answered task's pick when no session of it is live, and sends its one note** (criteria 2, 3, 4, 5, 6, 7). Tests after: the shape of the take decides where its cases belong in `tests/unit/asks/test_inbox_wakes.py`.
   - In the server's look (`src/lem/addons/inbox/asks.py`), an answered task with an Inbox ask that has a receipt and a waiting question, and no live session (`look.session` is None or not live), gets the new step after its owed effects: read the thread's replies that no take handled (`src/lem/app/asks/replies.py`, `replies.unhandled`, as `lem ask show` reads them), and take them with the code of `lem ask took SLUG --inbox REPLY_ID` (`src/lem/app/asks/took_inbox.py`), which sets the answer from the Inbox's record of each question, adds the reply to `Ask.handled`, and owes the usual withdrawal of the answered questions. Reuse that code; write no second reader of answers.
   - Then the note of criterion 3, sent as the server, with an idempotency key made from the ask's id and the reply's id, so that a retry is the same message. Send the note before the record is written: a failed write takes the reply again at the next look, and the Inbox gives back the same message.
   - No new key in a record and no new value of `Effect` (the two-release rule of `AGENTS.md`): the take writes only fields that the release before reads.
   - A read or a send that fails is one problem line of `asks.acted`, as today, which reaches the board's status bar (`src/lem/addons/inbox/delivery.py:123-125`, `src/lem/board/templates/status.html:7`), and changes no record.
   - Change the four docstrings of "Rules and their places".
   - Remove the backlog item `docs/backlog/a-pick-an-option-in-your-inbox-row-with-no-live-session-never-clears.md`, with a commit message that says the fix closes it.
   - Files: `src/lem/addons/inbox/asks.py`, `src/lem/app/asks/carried.py`, `src/lem/app/asks/woken.py`, `src/lem/app/asks/old_listed.py`, maybe a new module under `src/lem/app/asks/` for the take and its note, the backlog item.
2. **The row's words when no session of the task runs** (criterion 1). Tests after: a text of the board, whose place the code decides.
   - `src/lem/board/views/where.py`: `CHOICE` keeps its first sentence; its second sentence names the task's session only when `seen.session` is live, and otherwise says that the task's session ended, that Lem keeps his answer on the task and tells him in the thread how to start the work, and that his answer starts no work by itself. `fixed_where` and `fixed_of` give the same words for both kinds of task where they lack the `Seen`; read their callers, and give the session's words only where the session is known to run.
   - `lem waiting` (`src/lem/app/owner/said.py`) names no session for the choice row today; check it, and change nothing there that already holds.
   - Files: `src/lem/board/views/where.py`, perhaps its callers in `src/lem/board/views/`.
3. **Documentation**: `skills/lem/stages/investigate.md`, step 4, the paragraph "A put ask waits in his Inbox, and the session stays open": add that when the session ends before his pick, the board's server keeps his answer on the task and tells him in the thread how to start the work, and that nothing acts on it. The writer checks `skills/lem/harness/claude-code/ask-owner.md` and `docs/phone.md` for a sentence that says only a session records an answer from the Inbox, and corrects each one that the change makes false.

## Decisions of the plan

- The server takes his pick, instead of a row that stays until he clears it. It rests on the ask ("Show what still needs the owner's action ... show how to continue from it"), on the ruling that the server "brings it his Inbox reply" and never decides (a take of his own words decides nothing), and on the cost: a row that waits for a clear asks the owner for one more act on each such task.
- His answer goes on the record of an ended task, which stays answered: the decided choice "A task that ended stays ended" (`docs/rulings/rulings.md`) forbids a move of its state, not a record of his answer.
- The note goes in the task's thread, where he answered, and the board shows no row after the take: what still needs his act is the start of a new task, which only he can give.
- No new record key: the existing `Answer`, `handled` and the server's send with an idempotency key carry the take and the note.

## What it will not verify

- A real Plannotator Inbox: the cases use the test Inbox (`tests/fakes/plannotator.py`) and disposable records, as the ask asks.
- A free-text answer with no option: the take of `lem ask took` reads it today, and this task reuses that take as it is.
