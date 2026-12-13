# A line of an open waits on the board

careful: no, because the owner called it not careful (decision 2, 2026-12-13), and the plan reaches no topic in a way that can go wrong without him: the one ruling it changes ("A change bends a ruling of the owner") changes by his own yes (decision 5) and his approved criteria 4 and 7 (the gate's decision 6 takes the second sentence to criterion 4's words); the new record sits outside every task folder, so no task record is written or read differently ("A task's record is lost or wrong"); the line's record holds no answer of his and decides nothing ("A decision that is the owner's is taken without him"); and Lem writes nothing into his session, no mark and no name ("Lem writes over something of the developer's").

## Acceptance criteria

Size: full, because a new kind of wait with no task reaches the board, the sidebar, the title, the phone, `lem waiting`, the board's jump, a stage text and a ruling.

1. While a session asks the open's line "Shape SLUG here or in a new session? (here/new)", the board's Waits for you shows one row for it outside the task columns, with the slug, the question and a link to that session: session S asks "Shape plan-limit-chip-fits-the-card here or in a new session? (here/new)", and the row reads "plan-limit-chip-fits-the-card: here or new?" with a link to S.
   - no test: the row of a line of an open is a view of a file of its own in .lem/state/lines/, outside every task folder, read by the board's look (app/owner/line_looks.py, board/pages/heard.py) and drawn as its own row kind (board/views/waits/lines.py); it reaches no topic: no task record is written or read differently, the line holds no answer of the owner's and decides nothing, and nothing of his is written over; what a person sees is task 3's pictures in media/, 03-waits-at-the-mac.png, 03-waits-through-the-door-390.png and 03-sidebar-count.png
2. The two other lines of an open that wait before a task exists get the same row: the order line ("Which task is export-notes? Name the task, or say no order.") and the ask in his words for a ticket in a project with no tracker (`/lem MBZ-12` where the settings name no tracker).
   - no test: the order line and the no-tracker ask are the same record of a line, written by the new lem session line outside every task folder; it reaches no topic, for the reasons of criterion 1; the row's look is plan task 3's pair of pictures in media/
3. The row counts everywhere a task's wait counts: the sidebar, the page title, the phone's icon and `lem waiting` list it with the rows of the tasks: with one task waiting and S's line, the sidebar and `lem waiting` count 2.
   - no test: the count of what waits is a view: count_of in board/counts.py, Counted in board/views/frame/counted.py and the count of lem waiting add the lines to the tasks that wait; it reaches no topic, and no form an older release reads changes: /api/workspaces, which a joined machine of another release reads, keeps its key waits as an int, and lem waiting keeps every old key and only adds lines beside them, so a wrong count costs a number on the board and nothing of a task's record
4. A click on the row at the Mac brings up the session that asks, although that session carries no task: the click on S's row selects S. On the phone, where the board has no jump, the row reads that the line waits in session S at the Mac.
   - no test: the click on a line's row only selects the session that asks, through a route of its own (board/acts/line.py), which refuses through the door and from a request that is not local, opens nothing and writes no record and no journal, and select (adapters/terminal_agterm.py) only adds the window of a session outside the command's window, and raises that window; it reaches no topic: no task record is written, no decision of the owner's is taken, and nothing of his is written over; the board's read contract (test_routes_only_read_and_each_page_opens_on_each_state[methods] in tests/unit/board/service/test_read_contract.py) holds the new route to POST alone; the phone's row with no link is 03-waits-through-the-door-390.png in media/
5. The row goes when its line no longer waits, and stays while it does:
   1. S asks "here or new?", and the row shows.
   2. He types "maybe later": no answer Lem reads, S asks the line again, and the row stays.
   3. He types `new`: the open goes on, and the row goes at the board's next look.
   4. Or S closes before he answers: the row goes at the board's next look, and nothing asks him again.
   - no test: whether a line's row shows or goes changes only a file in .lem/state/lines/: lem task open removes the caller pane's file after the task's record is made, lem session line --off and a later step's line touch only that folder, the session-start hook (hooks/open_lines.py) removes a pane's file when another conversation than the one that asked its lines starts in that pane (a /clear, the agent started again), and the board's duty (board/duties/lines.py) removes a file there only when agterm lists no such pane and the line is older than its own read, and removes nothing when agterm gives no list; a row that stays or goes wrongly costs a row of the board, and the session still asks its line in the terminal; it reaches no topic: no task record is lost or wrong, no decision of the owner's is taken, and nothing of his is written over
6. A Lem of the release before reads every task record and every board look as before while such a wait is on record: Lem 0.4.31 shows its board with S's line waiting, and only the new row is missing.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_open_line_read_by_release.py` in `tests/contract/test_open_line_read_by_release.py`
7. The board's ruling in `docs/rulings/rulings.md` says that the board shows one row for each task and one for each line of an open that waits for him, with his day 2026-12-13, and `skills/lem/stages/new.md` no longer says that nothing of the open's line goes to the board.
   - no test: a change of a ruling's words and of a stage file reaches no topic in a way a test can catch, and AGENTS.md gives a stage file no test (its test is a real task); the form of the rulings and the docs build stay held by tests/unit/guides/test_rulings.py and tests/unit/guides/test_home.py

   ```mermaid
   flowchart TD
     A["A session asks a line of an open"] --> B["Waits for you shows the row, with a link to the session"]
     B --> C{"What comes next?"}
     C -->|"he answers, and the open goes on"| D["The row goes"]
     C -->|"his words are no answer, the line comes again"| B
     C -->|"the session is gone"| D
   ```

## How it works

A line of an open is a small record of its own, one file for each pane that asks, in
`.lem/state/lines/` of the main checkout: the file's name is the agterm session's id and the
pane's stable token (`AGTERM_PANE_ID`, the token `opening_here.py` reads for a here shape), so
that the agents of the two panes of one session each keep their own line. No task folder holds it, so no reader of a task record
meets it, and Lem 0.4.31, which never lists that folder, reads every task and every board look as
it does today.

Today and after, for the line that bit him:

1. In session S, the owner types `/lem the plan-limit chip fits the card`.
2. S runs `lem session place plan-limit-chip-fits-the-card` and asks its line.
   - Today: nothing is written; the board shows nothing.
   - After: the same command writes the file of S's pane, `lines/S.P.json` (P the pane's token), with the slug, the kind `place`, the line as
     asked and the moment; the board's next look shows the row "plan-limit-chip-fits-the-card:
     here or new?" first in Waits for you, and the sidebar, the title, the phone's icon,
     `lem waiting` and a bare `/lem` count it.
3. He types "maybe later": S asks the line again and runs nothing; the file stays, the row stays.
4. He types `new`: S runs `lem task open plan-limit-chip-fits-the-card`, which removes the line
   file of its caller's pane after the record is made, and no other pane's; the row goes at the
   board's next look.
5. Or S closes first: the board's look does not find S in agterm, in any window of this Mac, so
   the row is not shown; at the next tick of its duties (every 20 seconds) the board's server
   removes the file of S's pane, with a read of agterm of its own (decision 13).
6. Or he types `/clear` in S, or quits the agent and starts it again there: the new conversation
   asks no line, and its session-start hook removes the file of S's pane, which keeps the
   conversation that asked it (`conversation`, Claude Code's session id, or `codex:` and the
   Codex thread's). A compaction, and a resume of the conversation that asked, keep it; a line
   that a new conversation writes starts the file again with none of the old lines.

```mermaid
stateDiagram-v2
  state "No line waits" as N
  state "The line waits: one row" as W
  N --> W: "lem session place, or lem session line, writes the line of S"
  W --> W: "his words are no answer: S asks again and writes nothing"
  W --> N: "lem task open from S removes the line of the caller's pane"
  W --> N: "lem session line --off from S: he dropped the request"
  W --> N: "the look does not find S in agterm"
  W --> N: "another conversation starts in S's pane: its session-start hook removes the line"
```

The three lines and their writers:

| Line | Asked at | Written by |
| --- | --- | --- |
| "Shape SLUG here or in a new session? (here/new)" | step 2 of "Open the task" | `lem session place SLUG` itself, when its `asks` is true |
| "Which task is NAME? Name the task, or say no order." | step 3, an `--auto` open whose order names no task | `lem session line SLUG --order NAME`, one for each name; it prints the line |
| the ask in his words, for a ticket with no tracker | step 1 | `lem session line TICKET --ask`; it prints the line |

A line is replaced by the next line the same pane writes for the same name and kind, and a line
of a later step of the open takes off every line of the earlier steps of the same pane (the ask
of step 1, then the place of step 2, then the order of step 3), since the session asks a later
step's line only after the earlier lines have their answer: `/lem MBZ-12 --auto` with no tracker
writes the ask's line, and the first `--order` line after his ask takes it off, though no `place`
runs for `--auto`. `lem session place` replaces every line of the pane. `lem session line SLUG --order NAME --off` takes each order line off at his answer to
it, also when it was the last name, since another question of the open may come before the open
(decision 12); `lem session line --off` takes every line of the pane off when he drops the
request, and when an open refuses for good after his answer and the session opens no task of the
request (a ticket another task holds, say); an open refused for a taken slug or branch goes on
under another slug, whose open takes the line off (question 5 of the plan talk). A caller in no agterm session, or in a pane with no stable token, writes no line and
gets `recorded: false`: there is no session to link to and none whose end could take the row
off, and no key that keeps one pane's line from another's.

The board reads the lines with the look it has: the terminal is asked once, also when no task has
a session on record but a line waits, and in every window of this Mac, so that a session in a
second window is not taken for gone. A line shows while agterm lists its session and the pane
that holds the line's token (`Node.slot`, left or right, as a here shape is found after agterm
moves its terminal) runs an agent. That read is of the tree of every window (`AgtermLooks.windowed`),
not of `everywhere`, which gives only each session's main pane and no name: the port gets one read
that gives, for each session of every window, its name and the program of the pane that holds a
token, and the row's "session NAME" and `lem waiting`'s line take the name from it. The line's
record also keeps the session's name as agterm gave it at the write (the writer reads it once, as
`opening_here.py` reads the caller's name); the row takes the live name when agterm gives the
list, else the record's. When agterm gives no list, the board already says that the sessions are
not known; the line then still shows, since it may still wait, with the record's name, so that
the phone row still says which session asks (criterion 4; decision 10).

The row is no task's row: it has its own kind beside the task rows, so that no reader of a task's
row (the pushes, the Inbox, the stacks, the task's header) gets a row with no task. At the Mac
its click selects S, in whichever window S is, and opens nothing (question 4 of the plan talk); through the tailnet door it has no click and no Inbox link,
and reads "Waits in session NAME at the Mac", NAME as agterm names S, else as the record keeps
it. On a joined machine's board at the Mac, the click on a line's row takes the joined jump, as a
task's row does (`addons/peers/origin.py`, `found`, through `jump.named`; decision 11).

## Tasks

1. **The record of a line, and its writers.** Criteria 1, 2, 5, 6. Tests first: the life of the
   record (written, kept when asked again, taken off by the open, by `--off`, by a line of a later
   step, replaced by the next `place`) is fixed by the criteria and a red test says what to make. Files:
   `src/lem/store/open_lines.py` (new: one file for each pane that asks, by the agterm session's
   id and the pane's stable token, under `.lem/state/lines/`, written whole through `store/guard.py`'s `writable` first, as every
   writer of the store is, so that a line that is the first write of a new state folder gives it
   its marker and its ignore file and Lem 0.4.31 reads the folder as its own; read, removed; a
   record that does not read is a warning, never a refusal of a board look; criterion 6's test is
   a contract case in `tests/contract/`, as `test_split_read_by_release.py` is: it writes with
   this checkout's code a state whose first write is a line, then a task beside the line, and reads
   each with the code of the tag `plugin.json` names (`tag_src`, a child Python), the survey of
   the records and the look of what waits; question 7 of the plan talk), its record type beside the others in `src/lem/records/`,
   `src/lem/app/sessions/shape_place.py` and `src/lem/cli/session/place.py` (write the line when
   `asks` is true; the result says `recorded`), a new `src/lem/cli/session/line.py` with its app
   module (`--order NAME`, `--ask`, `--off`, printing `line` and `recorded`), the session noun's
   list of verbs, and `src/lem/app/tasks/open.py` (remove the line file of the caller's pane, by
   `AGTERM_SESSION_ID` and `AGTERM_PANE_ID`, once the record is made, also when the open finds the task made already; a refused open removes
   nothing). The record keeps the session's name as agterm gave it at the write (decision 10). The
   short words of each kind ("here or new?", "which task is NAME?", "your ask in
   your words?") live with the record type, so the board and `lem waiting` say the same.
2. **The look and `lem waiting`.** Criteria 3, 5. Tests after: where the lines enter the look
   decides where their tests belong. Files: `src/lem/app/owner/looking.py` (`Looked` gets the
   lines that wait, read with their sessions' liveness), `src/lem/app/sessions/listing.py` or
   `src/lem/app/owner/sessions.py` (the terminal is asked when a line waits and no task has a
   session; liveness and the name in every window, by the pane that holds the line's token: a
   read of the port beside `everywhere`, in `src/lem/ports/terminal.py`,
   `src/lem/adapters/agterm_sessions.py` from `windowed`, and `tests/fakes/terminal.py`), `src/lem/app/owner/listing.py`
   and `src/lem/app/owner/listed.py` (a new key `lines` beside the groups; `count` counts the
   tasks that wait and the lines; `--task SLUG` lists no line), `src/lem/app/owner/said.py` (one
   line for each line of an open, before the task lines: "SLUG: here or new? In session NAME at
   the Mac."; "Nothing waits for you." only with neither), `src/lem/board/counts.py` and
   `src/lem/board/count_look.py` (the switcher's and `/api/workspaces`' `waits` count the lines),
   and the removal in a duty of its own that runs at each tick of the server's duties
   (`board/duties/`, one module in `DUTIES` of `duties/runner.py`, every `TICK`, 20 seconds; not
   the hourly keeping, `duties/prune.py`, decision 13): it reads every window itself in that duty,
   never a list a page keeps, and removes a line's file only when agterm listed no such pane and the line's moment is
   before the moment of that read, so that a line written after the read stays for the next tick;
   a read that does not give the list removes nothing.
3. **The board's row, its counts and its click.** Criteria 1, 3, 4, 5. Tests after: each of
   these criteria reaches no topic and has no test; the pictures of the row in `media/` show it.
   Files: `src/lem/board/views/world.py`
   and `src/lem/board/views/gather.py` (the world holds the lines), `src/lem/board/pages/snapshot.py`
   (the lines are read at every tick, as the records are, also in `snapshot.with_files` between
   two reads of the terminal (`pages/kept.py`, `Tick.found`), so that a file removed by an open
   takes its row off at the next tick, and a line written then shows by the liveness the kept
   read gives, or as a line of a session not yet read until the next read; the snapshot's revision
   names the lines and their liveness, so a page draws again when one shows or goes)
   (question 6 of the plan talk) and `src/lem/board/watched.py` (the folder `lines/` is watched, so a written or
   removed file moves the version), `src/lem/board/views/frame/counted.py` (`waits` counts the
   lines; the words say "N wait for you" where a line is no task), `frame/sidebar.py`,
   `frame/waiting.py`, `frame/bars.py`, `frame/views.py`, `frame/keys.py`,
   `src/lem/board/views/waits/view.py`, `src/lem/board/inputs/waits.py` and the templates
   (the rows of lines first, oldest first, before the task stacks; no task column, no card),
   and the click: a route of its own in `src/lem/board/acts/routes.py`,
   `POST /{host}/{workspace}/lines/{session}/session`, beside the task's, whose endpoint answers
   as `session.py` does (`jump.answered`): it refuses through the door (`jump.DOOR`) and a
   session that holds no line of the workspace, found in `lines/` and not in the task records
   (`jump.NONE`'s words), opens nothing, writes no journal, and selects S; `jump.named` also
   finds the session of a line of the workspace in `lines/`, so that a joined machine's board
   takes the line's row through the joined jump as it takes a task's row
   (`addons/peers/origin.py`, `found`; decision 11); and the port's
   `select` (`src/lem/adapters/terminal_agterm.py`) finds the session in the command's window,
   else in any open window of this Mac (`AgtermLooks.anywhere`), and names its window to agterm
   (`agtermctl session select --target ID --window WINDOW`), then raises that window
   (`agtermctl window select WINDOW`), since agterm's `session select` raises none, so that S in
   a second window is selected and in sight, as `tell` already reaches it there. A task row's click takes the same `select`.
   Through the door the row has no click. The first column's empty line stays "Nothing waits for you" (decision 14):
   the line shows in the sidebar's list and in the Waits for you view, never in the column; that
   line is false today beside a task with no session too, a defect from before this change, which
   this task's builder files (rule 6), and does not fix here.
4. **The documents.** Criterion 7. The writer's task. Files and what the change makes false in
   each:
   - `docs/rulings/rulings.md`, "The board and the pages for him", the bullet "Lem's board is the
     monitor": its bold sentence says one row for each task and one for each line of an open that
     waits for him; its second sentence says that a task's row links to the task's session at the
     Mac and its thread in the Inbox on the phone, and a line's row links to the session that asks
     it at the Mac and on the phone reads that the line waits in that session at the Mac (the
     gate's decision 6); his day 2026-12-13 joins the days at its end.
   - `skills/lem/stages/new.md`, "Open the task": step 2 says that `lem session place` puts the
     line on the board as a wait until the open, not that nothing of it goes to the board; step 1
     runs `lem session line TICKET --ask` for the no-tracker ask and asks its line; step 3 runs
     `lem session line SLUG --order NAME` for each name that fits no task, `--off` for each name at
     his answer to it, and says that `lem task open` takes the lines off; a request he drops
     before the open, or one whose open refuses for good, runs `lem session line --off`.
   - `docs/board.md`, `docs/phone.md`, `docs/when-lem-needs-you.md`: Waits for you shows the rows
     of tasks and the lines of an open that wait, with what the click does at the Mac and on the
     phone.
   - `skills/lem/stages/status.md` and `skills/lem/commands.md`, only where they say that what
     waits is tasks alone or that `count` counts tasks.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra at high effort, as its pane's status line showed (seat
  `codex/gpt-6.3-astra:high`, from `.lem/settings.toml` on origin's `main`); one reviewer sat, and
  no stand-in;
- the defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed.

Two families. 7 turns in all (the bound of 4 × 7 + 2 is 30). The reviewer's say-back agreed with
the criteria and with the code, so no question 1.

The list, as the reviewer gave it:

2. **One request for each session, though two panes can each ask.** Settled: the key of a line
   is the session's id and the pane's stable token (`AGTERM_PANE_ID`), and the open, `place` and
   `--off` act on the caller's pane only (5760eecc3, at the cause). Its hold, a pane with no token,
   was withdrawn: agterm gives every pane a token (the reviewer's read of agterm's source). Settled
   by the two, not checked by the review.
3. **The row needs an agent in the main pane, and the phone row needs a name.** Repaired
   (efed6bb07, at the cause): a line shows while an agent runs in the pane that holds its token,
   and the name comes from a read of every window. Held a second time: a design choice.
   - The reviewer: one window that closes between `window list` and its tree read makes
     `AgtermLooks.windowed` lose the whole list (`agterm/Control/ControlServer.swift`,
     `fastPathResponse`, "window not open"), and the plan then names no session on the phone
     row, against criterion 4; the line's file still knows S.
   - The defender: a list agterm does not give is a fault by the owner's "Agterm is never down"
     (2026-12-02), which the board shows (`app/owner/sessions.py`, `sessions_of`), and the row
     still shows the slug and the question.
   - The decision: the gate, checkable by criterion 4 (decision 10): B, the line's record keeps
     the session's name from its write, and the row takes the live name, else the record's.
4. **How the click selects S in a second window, and from a joined page.** Repaired (5d6fb02ee,
   at the cause): a route of the line's own, and the port's `select` finds S in any window. Held
   a second time, not refuted: a design choice.
   - The reviewer: a joined machine's page sends its click through the joined jump
     (`addons/peers/routes.py`, `JumpRoute`; `addons/peers/origin.py`, `found`), which checks
     `jump.named` against the task records only; the repair dropped the plan's "`named` also
     finds the session of a line of the workspace". The window's id is a detail: `windowed`
     reads it in its own `window list` loop.
   - The defender: no refutation of the joined case.
   - The decision: the gate, checkable by criterion 4 (decision 11): B, `jump.named` also finds
     the session of a line, so the joined jump takes the line's row.
5. **An answered line stays until the open.** Repaired (9a555104e, at the cause): a line of a
   later step takes off the earlier steps' lines, and an open refused for good runs `--off`. Held
   a second time: a design choice.
   - The reviewer: in "/lem new Plan only, export totals after export-notes lands --auto", his
     "no order" answers the order line, and the open's refusal of the two keys
     (`app/tasks/opening.py`, `autonomous_of`) asks another question; the row still asks which
     task he means.
   - The defender: the session waits on him then (`stages/new.md`, step 3, "open with the one key
     he names"), so the row stands for a wait that is real and goes at the open; the input joins
     two keys the open refuses together.
   - The decision: the gate, cheap (decision 12): B, the session takes each order line off at
     his answer to it; the open takes off what is left.
6. **Which look removes a gone pane's file, and on which read.** Repaired (4ccc4e575): the lines
   are read at every tick, also in `snapshot.with_files`, and the keeping duty removes a file only
   with its own read and only when the line is older than that read. A layer over the deletion,
   whose cite the reviewer took: criterion 5.4 ("nothing asks him again") with the plan's
   decision that a line shows when agterm gives no list. Held a second time: a design choice.
   - The reviewer: S closes, the watch hides its row, and a read that fails before the keeping
     duty's next run (`board/duties/prune.py`, once an hour, `HOUR`) shows the row again, since
     the file is still there (`board/life.py`, `turns_of`, runs the watch and the duties apart).
   - The defender: the moment check guards a new file; the deletion rests on criterion 5.4.
   - The decision: the gate, checkable by criterion 5, case 4 (decision 13): B, a duty at each
     tick of the server's duties removes the file, with its own read and the moment check.
7. **What proves criterion 6 on a new state folder.** Settled: the store writes through
   `store/guard.py`'s `writable`, and criterion 6's test runs the code of the release's tag in a
   child Python, as `tests/contract/test_split_read_by_release.py` does (89e4b43cb). Settled by the
   two, not checked by the review.
8. **The empty "Waits for you" column says "Nothing waits for you" while a line waits.** Open:
   what a person of the project sees is not the two agents' to settle; `stages/plan.md`, step 5,
   takes it (`board/views/tasks.py`, `COLUMNS`). The gate held it. The panel's brief check then refuted its premise:
   the board already counts rows that put no task in the first column (a task with no session, a
   stopped one: `board/views/standing.py`, `YOURS`), and the sidebar's own list of what waits,
   on every page (`templates/sidebar.html`, `#waits`), lists the line by criterion 3. So no panel
   ran, and the lead's decision 14 keeps the column's words; "No task waits for you" would be false
   for a task with no session. The words of that column beside a count of rows that are no
   column's are a defect from before this change: the builder of task 3 files it by rule 6 of its
   standing rules.

Mechanisms the repairs added, with the decision each sits on:

- the key of a pane (question 2): changes the decision "one file for each agterm session"; at the
  cause;
- the read of every window for the pane that holds the token and the session's name (question 3):
  changes the decision "an agent in its main pane", which rested on `everywhere`; at the cause;
- the line's own route and a `select` in any window (question 4): sits on criterion 4; at the
  cause;
- a later step's line takes off the earlier steps' lines (question 5): changes the decision "a
  line is replaced by the next line for the same name and kind"; at the cause;
- the read of the lines at every tick, and the moment check of the removal (question 6): a layer
  over the deletion of a gone pane's file, which sits on criterion 5.4 with "Agterm is never down".

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan: "How it works" (the key of a pane, the steps' order of lines, the read
of every window, the click in any window, the removal in a duty at each tick); task 1 (the pane's
key, a later step's line, the state guard, criterion 6's contract case); task 2 (the port's read
of every window by the pane's token, the removal in a duty of its own at each tick, decision 13); task 3 (the lines read at
every tick, the line's route and the port's `select`); task 4 (`--off` for an open refused for
good); the decisions (the pane's key, the liveness by the pane); "What it will not verify"
(criterion 6 against the tag's code).

## The decisions the plan takes

- The second sentence of the board's ruling changes to criterion 4's words: the gate, decision 6,
  on AGENTS.md "A ruling that changes a part of another changes that bullet's words".
- One file for each pane that asks in `.lem/state/lines/`, by the agterm session's id and the
  pane's stable token: an agent asks one round of lines at a time, and the two panes of one
  session can hold two agents that each ask (a shape runs in the right pane too,
  `tests/unit/sessions/test_here_open.py`), so the pane is the key, two agents never write one
  file, and Lem 0.4.31 never lists the folder (criterion 6) (question 2 of the plan talk). Rests on `store/retention/folders.py`, `PRUNED`, which prunes only its
  named folders, and on `board/watched.py`, `files`, which stamps only named files.
- A line shows while agterm lists its session, in any window, and an agent runs in the pane that
  holds its token; when agterm gives no list, it shows. Rests on `adapters/agterm_sessions.py`,
  `windowed` and `agterm_tree.Node.slot`, and on the owner's "Agterm is never down" (2026-12-02):
  an empty answer is a fault, not a close (question 3 of the plan talk).
- The rows of lines come first in Waits for you, oldest first: nothing of the request runs until
  he answers, and no task of it exists yet to wait elsewhere.
- No line for a caller in no agterm session: there is no session to link to or to see close.
- `lem waiting --task SLUG` lists no line: a line is no task's.
- `count` of `lem waiting` counts the tasks that wait and the lines (criterion 3); the key keeps
  its name, and the new key `lines` goes beside the old ones (AGENTS.md, two releases).

## What it will not verify

- A real `/lem new` in agterm with the board open, and a `/clear` in the session that asks: no
  case drives the commands, the hook or the row (criteria 1 to 5 have no test); the pictures in
  `media/` show the row from a written record, and the review's run in a throwaway state folder
  drove the commands with the worktree's code.
- A board of Lem 0.4.31 drawn beside a written line: criterion 6's test runs the code of the tag
  `v0.4.31` (the release `plugin.json` names) over a state with a line on disk, the survey and
  the look of what waits, not an installed 0.4.31 and not its page.
