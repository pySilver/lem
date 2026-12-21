# Reach a task's session in another window of the Mac

careful: yes, because the shared read of the sessions decides whether the owner's Inbox reply wakes the task's session ("A decision that is the owner's is taken without him") and whether the board's server reads a running session as gone, which opens a second session beside it or takes his pick of an answered task ("A task's record is lost or wrong").

## Acceptance criteria

Size: full, because the one read of the terminal that every look and every wake uses changes, and two of the project's topics are in its reach.

1. When a task's session runs in any open agterm window of this Mac, not only the one where the board was started, `lem session list SLUG` shows it as live, and the board shows the task with its session and the same ways to answer on its Overview as for a session in the first window.
   1. The board was started in window A. The session of the task export-notes runs in window B of the same Mac.
   2. `lem session list export-notes` gives that session with `live: true`.
   3. The board does not mark export-notes as a task with no session, and its Overview offers the same ways to answer as when the session runs in window A.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_other_window.py` in `tests/unit/sessions/test_other_window.py` (row live-in-another-window)
2. When the owner answers in the Inbox a question that an earlier session of the task asked, and a new session of the task has taken over in another agterm window of this Mac, that new session gets the line `lem: export-notes inbox` once by itself, also when the board checks again, and no second session of the task opens.
   1. A session of export-notes asks a question in the Inbox.
   2. A new session of export-notes takes over in window B of the same Mac.
   3. The owner replies in the Inbox.
   4. The board checks the sessions twice.
   5. The session in window B gets the line `lem: export-notes inbox` once, and no other session of export-notes opens.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_other_window.py` in `tests/unit/sessions/test_other_window.py` (row reply-wakes-another-window-once)
3. When the task's agent runs in the right half of the owner's own split session, in any agterm window of this Mac, Lem follows the half that agent started in, also after agterm moves it to the other half: while the agent runs there, the session counts as live and gets the Inbox answer once; when that agent quits and only a shell is left there, the session no longer counts as live, also while another agent runs in the other half.
   1. The owner shaped the task export-notes in his own session in window B, and its agent runs in the right half, beside his shell.
   2. The board and `lem session list export-notes` give the session as live, and the owner's Inbox answer to a question that an earlier session of export-notes asked reaches the right half once.
   3. The agent in the right half quits, and a shell holds that half. The session no longer counts as live, also while the left half holds an agent of the owner's own.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_other_window.py` in `tests/unit/sessions/test_other_window.py` (rows right-pane-in-another-window, right-pane-ended-in-another-window)
4. When agterm cannot list its windows or read one of them, Lem treats every task's session as unknown: the board says that it could not check the sessions, no task shows as one with no session, Lem wakes and opens no session and takes no answer of the owner to a task's question, and that answer waits in his Inbox until a later check works. A session that Lem closed never counts as running again, whatever window it is in.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_other_window.py` in `tests/unit/sessions/test_other_window.py` (rows window-tree-fails, whose failed check is followed by a good one that wakes the session once, and closed-in-another-window)
5. Nothing that works today changes: a task's session that still runs gets the owner's Inbox answer itself, and the board acts on that answer for an answered task only when its session is gone from every window of this Mac; a session that has not answered its last wake gets no second wake; and an answer is never sent to the same session twice.
   - no test: caught by the rows answered-in-another-window and answered-right-pane-in-another-window in `tests/unit/asks/answered_take.py`, run with `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_inbox_wakes.py`; the tester confirms each on a break before the build ends
6. Lem changes sessions only where it does today: it closes, renames and sets the sidebar mark of a session, and opens a new session, in the window where its command runs, and it never reads or acts on a window that agterm shows from another Mac.
   - no test: the change keeps the code of each act; a window of another Mac is left out by `AgtermWindows.placed` as today, which the row live-in-another-window's stand-in holds with a mirror window
7. The pull request gives the count of agterm's calls for one check of the sessions, before and after the change, with one window, with two, and with a task whose agent runs in a right half; one check makes one call for the list of windows and one for each open window of this Mac, and no more for each task.
   - no test: a count that the pull request gives from the builder's report, which reaches no topic
8. The pull request deletes `docs/backlog/a-task-s-session-in-a-second-window-of-the-mac-reads-as-not-live-on-the-board.md`.
   - no test: a deletion of a backlog file, which the diff shows

## How it works

```mermaid
flowchart TD
  A["The board's server looks at the sessions"] --> B["agterm: the list of windows of this Mac"]
  B --> C["agterm: the tree of each open window, other Macs' windows left out"]
  C --> D{"Did every read answer?"}
  D -->|"no"| E["Every session is unknown: nothing is woken, opened or taken"]
  D -->|"yes"| F{"Does a window hold the task's session, with its agent in the pane its open names?"}
  F -->|"yes"| G["The session is live: the board shows it, a reply wakes it once"]
  F -->|"no"| H["The session is gone: the board says so"]
```

## Rules and their places

- **The terminal's sessions are read once for a look, from every open window of this Mac's own sessions, with each session's panes by their stable tokens; a window of another Mac is never read, and a failed read of any window is a failed look.** Today `Terminal.listing` reads the window of the command alone (`AgtermSessions.listing`, one `tree --json`), and `Seen.side` and `Seen.ground` for a right pane ask agterm again for that window alone (`Terminal.slot`, `Terminal.foregrounds("right")`), once for each task. Search: `listing()`, `seen.look(`, `.slot(`, `.foregrounds(`, `grounds_of(`, `side_of(` under `src/lem`; one layer up, the callers of `seen.look` (`listing.look_of`, `waking.sent`, `opening.py:89`, `waiting.py`, `guard_look.py`, `board/duties/wakes.py`, `board/duties/guard.py`, `board/acts/going.py`). Places, all task 1's:
  - `src/lem/ports/terminal.py`: `Listing` and `TerminalScreens` docstrings, and a field of `Listing` that gives each session's panes by stable token (the program of each, as `Held.tokens` gives it), so that `Seen` asks nothing more;
  - `src/lem/adapters/agterm_sessions.py`: `AgtermSessions.listing` reads `placed` (`window list --json`, then `tree --json --window ID` for each open window with no `remote`), the reads that `everywhere` and `held` make today; a failed call gives `Unreadable`;
  - `src/lem/app/sessions/seen.py`: `Seen.side`, `Seen.ground` and `side_of`'s use there answer from the listing's tokens, with no call of `Terminal.slot` or `Terminal.foregrounds`;
  - `tests/fakes/terminal.py`: `listing` gives the sessions of `panes` and of `elsewhere`, each with its tokens of `slots`, as the port now says.
- **A session counts as the task's live session when the shared read finds it in any local window with an agent in the pane its open names (`agents.live`); a session that no window holds, after every read answered, is gone; a failed read gives unknown.** Search: `elsewhere`, `windows.across`, `gone_of`, `agent_is_live`, `ended_take.waits` under `src/lem`. Places, all task 2's:
  - `src/lem/app/owner/windows.py`: goes whole, since the shared read covers each window it read; its callers in `src/lem/app/owner/sessions.py:sessions_of`;
  - `src/lem/app/sessions/listing.py`: the field `Listed.elsewhere` goes (it is in no release: it came after `v0.4.37`, with commit 5fb423d02, and no record keeps it);
  - `src/lem/app/owner/sessions.py:gone_of`: a session that is not live in the shared read is gone, with no branch for another window.
- **Lem's acts on a session keep the window they have today.** `close`, `mark` and `rename` find the session in the window of the command (`AgtermSessions.node`), and `open` opens there; `tell`, `waiting`, `text` and `select` find it in any local window, as today. No task changes them. `Pane.selected` of a session in another window is agterm's `active` mark of that window, the conservative read for any close that asks whether the owner looks at a session.

## Tasks

1. **The shared read of the sessions covers every local window.** Serves criteria 1, 2, 3, 4, 6 and 7. Tests first: a red test of the missed wake (criterion 2) and of the right pane (criterion 3) can be written now against the agterm stand-in, and it tells the builder what to make. Files: `src/lem/ports/terminal.py`, `src/lem/adapters/agterm_sessions.py`, `src/lem/app/sessions/seen.py`, `tests/fakes/terminal.py`, and each caller the search above finds that reads `Terminal.slot` or `Terminal.foregrounds` for a pane that the listing now gives. The builder counts agterm's calls of one look with the stand-in of `tests/contract/agterm_standin.py` (which records each call) on the base and on its change: one window, two windows, a task in a right pane, and writes the counts in its report, from which the pull request gives them (criterion 7).
2. **The answered task's own read of the other windows goes.** Serves criteria 4 and 5, and 8. Tests after: what stays to test is the rows of `tests/unit/asks/answered_take.py`, which must pass through the shared read with no change of what they check. Files: `src/lem/app/owner/windows.py` (removed), `src/lem/app/owner/sessions.py`, `src/lem/app/sessions/listing.py`, the rows of `tests/unit/asks/answered_take.py` that set up a session in another window through the fake (only their setup, if the fake's change asks for it), and `docs/backlog/a-task-s-session-in-a-second-window-of-the-mac-reads-as-not-live-on-the-board.md` (deleted).

## Decisions of the plan

- The cause is fixed in the adapter's one read (`AgtermSessions.listing`) and in `Seen`, not in each reader: every look and every wake already goes through `seen.look`, so one place reaches the board, `lem session list`, the Inbox's delivery (`addons/inbox/live.py`), `waking.sent` and the guard. It rests on the search above.
- The test level is the unit level with the real adapter over the agterm stand-in (as `tests/unit/sessions/test_sessions.py` binds it): the fake terminal models the port, so a test on the fake alone passes on the base once the fake lists two windows; only the adapter over the stand-in shows the one-window read.
- A failed read of any one window makes the whole look unknown, not a look of the windows that answered: a session in the window that did not answer would otherwise read as gone, and the server would open a second session or take the owner's pick (criterion 4).
- A look costs one call more than today with one window (the list of windows) and one more for each further window; the per-task calls for a right pane (`slot`, `foregrounds("right")`) go. No cache across looks is added: the count of task 1 says whether one is needed, and the report names it.

## What it does not verify

- A real second agterm window on the owner's Mac: the stand-in answers `window list` and `tree --window` as agterm's reference gives them; the journeys level is not run for this.
