---
worth: later
where: src/lem/board/acts/going.py:opened
added: 2026-11-24
---
# A click on the board opens a session of a task begun on a newer Lem, then says it refused

`with_stops` (`app/owner/releases.py`) applies the release rule (`model/task/release.py:stops`)
to each open task at each look, and puts the hold `release` on a task only when it began before
`BEFORE`. A task begun on a release newer than the board's own changes nothing on the board: its
row and its header offer "Open the session" as on any task (`views/panel/go.py`).

The run, read in the code at 63d145287:

1. The board server runs Lem 0.4.3. A session of the project loads 0.4.4 and opens
   `refund-rounding`, whose record says `release: 0.4.4`.
2. `release.stops(record, "0.4.3", "0.4.2")` gives False, so the board puts no hold on the task.
3. While a session carries the task, the click selects it and writes nothing
   (`going.gone_to`, `carried`): nothing goes wrong.
4. When no session carries it, `going.opened` opens one first (`opening.open_session`, which
   writes the session's log and no task record), then puts his act in the task's journal
   (`writing.updated`, through `store/tasks.update`). The store's `writable` refuses that write
   with `newer-release`: "refund-rounding began on Lem 0.4.4, which is newer than this Lem,
   0.4.3", and the fix "the owner updates Lem, then runs the command again". The page shows that
   refusal beside the button (`acts/session.py:endpoint`), although the session opened.

The case needs a board server older than the session that opened the task. The SessionStart hook
starts `lem serve ensure`, which replaces a server of another install only at a higher release
and one of the same install whose code is older (`board/install.py:replaces`), so the window is
from an update of Lem to the next hook or `lem serve ensure`. Whether `/reload-plugins` runs
the hook was not tried.

The task is not blocked: its own sessions run it. The board is behind, and the way on is the
board's restart.

- (a) Nothing now. Cost: in the window only, a click that opens a session and says it refused.
- (b) `going.opened` writes his act before it opens the session, so that the refusal comes first
  and nothing opens. Cost: a journal act of an open that may then fail in agterm.
- (c) A task begun on a newer release gets no "Open the session" and one line on its page: "This
  board runs Lem 0.4.3, and this task began on 0.4.4: `lem serve ensure` in a session of the
  project brings the board to it". Cost: one field of the model, the line, and a unit case.

Recommendation: (a), until a task begun on a newer release is seen on a real board.

Seen by a builder of 2026-11-24 beside 3fdd5d1d; the run above was read again on 2026-12-02,
after the board became a view.
