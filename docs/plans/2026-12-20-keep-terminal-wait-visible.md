# A terminal line keeps its waiting mark

careful: no, because the change only sets agterm's sidebar status from the plugin's existing async Stop hook and reads records the store already writes; it writes no record or file, pushes nothing, and touches neither the correction hook nor the landing (each topic of `flow.topics` was read against the two tasks).

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the fix reaches two kinds of line and the page path beside them.

1. When Lem asks you a short question in a session's terminal, for example "Fast track? (y/n)", or "here or new?" before the task exists, the sidebar shows that session as waiting for you within a few seconds after its turn ends, even when another hook marked it working or done.
   1. The session of task gift-note asks "Fast track? (y/n)" in its terminal and shows as waiting.
   2. Its turn ends, and another hook marks the session working.
   3. Within a few seconds the sidebar shows the session as waiting again.
   4. The same holds for "here or new?" of `/lem new` before its task exists.
   - no test: the sidebar mark reaches no topic of `flow.topics` and no compatibility rule, and is no main journey; the builder shows it with disposable fixtures and a fake agterm, and reports the runs. No picture: the mark is drawn in agterm's sidebar, and the ask forbids any use of the owner's terminal, so the fake `agtermctl` run stands in, as "What it will not verify" says.
2. Once that question is answered, withdrawn, or moved to your Inbox, the end of the session's next turn leaves the sidebar mark as the other hooks set it, as today.
   1. You answer "y" to "Fast track? (y/n)"; or the session takes the question back; or, while you are away from the Mac, the question moves to your Inbox.
   2. The session's next turn ends, and another hook marks it working or done.
   3. The sidebar shows that mark, as it does today.
   - no test: as for criterion 1; the builder's fixture runs cover the answered, withdrawn and moved questions. No picture: as for criterion 1.
3. A line of another session, another pane or another conversation, or a question that waits in the Inbox, never marks this session.
   1. A `/lem new` request waits on "here or new?" in the left pane of session A.
   2. Session B ends a turn, and a turn ends in the right pane of session A.
   3. You type `/clear` in A's left pane, and the new conversation ends a turn.
   4. A question of task gift-note waits in your Inbox, and session A ends a turn.
   5. None of these turns shows session B, the right pane of A or the new conversation in A as waiting.
   - no test: as for criterion 1; the builder's fixture runs cover each case. No picture: as for criterion 1.
4. When you select a session that is waiting for you, the sidebar shows it idle, and the end of a turn leaves that idle mark; a later turn that another hook marks working or done shows it waiting again while the question is still open.
   1. Session A waits on "Fast track? (y/n)" and shows as waiting.
   2. You select session A; the sidebar shows it idle, and the turn that was ending leaves it idle.
   3. Later a message starts a new turn of A, another hook marks it working, and the question is still open: the sidebar shows A as waiting again.
   - no test: as for criterion 1. No picture: as for criterion 1.
5. While Lem shows you a page to answer, the sidebar keeps showing that session as waiting for you, as it does today.
   - no test: the page path does not change; the builder's fixture run shows it unchanged. No picture: as for criterion 1.

## How it works

```mermaid
flowchart TD
  A["The session's turn ends"] --> B{"A page of lem ask page runs over it?"}
  B -->|"yes"| P["The page path, as today"]
  B -->|"no"| C{"This session, pane and conversation own an open terminal line?"}
  C -->|"no"| N["Nothing: the sidebar shows what the other hooks set"]
  C -->|"yes"| D["A few checks over six seconds"]
  D --> E{"The mark is active or completed, and the line still waits?"}
  E -->|"yes"| F["Set the mark to waiting again"]
  E -->|"no, idle or the line left"| N
```

## Rules and their places

- **A session owns an open terminal line when its agterm session, its pane and its conversation are the ones that asked it, and the line still waits there.** Search: `open_lines`, `place.*session`, `IN_SESSION`, `kind == "line"`, `hold.*place`, `moved_from`, `took_effect`, one layer up (`app/asks/put.py`, `model/asks/place.py`, `model/asks/moved.py`, `model/asks/moved_receipt.py`) and down (`records/asks.py`, `records/open_lines.py`, `records/holds.py`, `records/sessions.py`). Places, all owned by task 1:
  - the line of an open: `.lem/state/lines/SESSION.PANE.json` (`store/open_lines.py`, `records/open_lines.py`), found as `hooks/open_lines.file_of` finds it, owned when its `conversation` is the hook's conversation (`hooks/open_lines.conversation_of`, or `CLAUDE_CODE_SESSION_ID`) and it holds a line;
  - the task's line: an ask of the task's `task.json` with `place` `session`, `kind` `line` and an `open` question (`records/asks.py`; a move's receipt withdraws such a question, `model/asks/moved_receipt.py`), or an owner's hold on `request` or `order` with `place` `session` that no moved ask with a receipt carries (`model/asks/moved.py`, `HOLDS`);
  - the task of the session: `LEM_TASK`, else a here shape (`hooks/here.marked` and `hooks/here.slug_in`); the task's carrier is this agterm session and pane by the carrier rule the here hook already reads, and its newest `sessions.jsonl` line of this agterm session names this conversation.
- **The line path sets the mark only over `active` or `completed`, never over `idle`.** Places: `hooks/stop_agterm.py`, task 1. The page path keeps its own rule (`!= blocked`) unchanged.

## Tasks

1. **The Stop hook restores the mark of an open terminal line.** Criteria 1 to 5. Files: `src/lem/hooks/stop_agterm.py`, `src/lem/hooks/stop.py` (it may read the Stop event for its `session_id`, with the bounded read of `hooks/raw.py`), and a new hook module beside them for the read of the line when `stop_agterm.py` would pass the gates' size, which reuses `hooks/open_lines.py`, `hooks/here.py`, `hooks/where.py` and `hooks/raw.py` and imports the standard library alone. Read the line once before the rechecks and again at each recheck, so a line answered in those six seconds stops the restore. A session with no page file, no open-line file and no task pays only file checks; nothing new is written, started or polled. Prove criteria 1 to 5 with disposable fixtures under a temporary folder and a fake `agtermctl` (as `agterm_process` lets a test name it), never the owner's agterm, settings or live questions, and give each run in the report. Then remove `docs/backlog/a-session-s-waiting-mark-in-the-sidebar-goes-back-to-active-when-its-turn-ends.md` in a commit of its own. No mark of tests: every criterion says no test.
2. **The documents** (the writer). `skills/lem/harness/claude-code.md`, "mark-waiting": the sentence "A question asked in the terminal, a line of `ask-owner` too, loses its mark." becomes false; say that the Stop hook also restores the mark while a line of the session's own waits (a line of an open, or a task's line in its session), not over an idle mark. The docstrings of the changed hook modules are task 1's.

## Decisions

- The fix lives in the existing async Stop hook and its rechecks (0.5, 1.5, 3 and 6 s), which the ask named; no new marker, process or loop. It rests on `src/lem/hooks/stop_agterm.py` already doing this for a page.
- The line path restores only over `active` or `completed`: those are the marks the other Stop hooks set (the item's log: `active` from the Stop hooks at 11:49:57Z), and `idle` is the owner's visit (`--auto-reset`), which the ask keeps.
- A hold of a request or an order in the session counts as a line: it is asked in the terminal with no ask of its own (`model/asks/moved.py`, `HOLDS`).
- The criteria's page and a talk's page stay on the page path; an ask of kind `page` never counts as a line.

## What it will not verify

- The real agterm with the owner's other Stop hooks: the ask forbids touching his terminal and settings, so a fake `agtermctl` stands in. The timing of other hooks beyond six seconds is not measured.
- Codex sessions: the ask names Claude Code.
