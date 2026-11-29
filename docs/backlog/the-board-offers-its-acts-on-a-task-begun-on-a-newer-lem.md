---
worth: later
where: src/lem/app/owner/releases.py:with_stops
added: 2026-11-24
---
# The board offers its acts on a task begun on a newer Lem

`with_stops` applies the release rule (`model/task/release.py:stops`) to each open task at each
look, and puts the hold `release` on a task only when it began before `BEFORE`. A task begun on a
release newer than the board's own changes nothing on the board: `board/views/offers.py` offers
approve, merge and park as on any task, since it holds back only a task with that hold.

The run, read in the code at b179e9b0, with `release.stops` and `tasks.writable` called once:

1. The board server runs Lem 0.4.3. A session of the project loads 0.4.4 and opens
   `refund-rounding`, whose record says `release: 0.4.4`.
2. `release.stops(record, "0.4.3", "0.4.2")` gives False, so the board puts no hold on the task.
3. The board shows the task in its lane with its buttons. Each act runs in the server's own
   process and writes the task's record through the store, whose `tasks.writable` refuses with
   `newer-release`: "refund-rounding began on Lem 0.4.4, which is newer than this Lem, 0.4.3",
   and the fix "the owner updates Lem, then runs the command again". The board shows it as the
   act's answer. This holds for Merge, Park and the yes on the criteria, and for the answer of a
   row or a card (`board/acts/answer.py`, `recording.py`).

The sentence "the task still gets the owner's acts" is right for the offer, not for the effect:
no act does anything, and each says why.

The case needs a board server older than the session that opened the task. The SessionStart hook
starts `lem serve ensure`, which replaces a server of another install only at a higher release
and one of the same install whose code is older (`board/install.py:replaces`), so the window is
from an update of Lem to the next hook or `lem serve ensure`. Whether `/reload-plugins` runs
the hook was not tried.

A reader could take the case for the old one and put the hold `release` on the task. The task is
not blocked: its own sessions run it. The board is behind, and the way on is the board's restart.

- (a) Nothing now. Each refused act names the update. Cost: a press that does nothing, once for
  each act, in the window only.
- (b) A task begun on a newer release gets no acts (`offers.py`) and one line on its card: "This
  board runs Lem 0.4.3, and this task began on 0.4.4: `lem serve ensure` in a session of the
  project brings the board to it". It stays in its lane and is not in "Waits for you". Cost: one
  field of the model beside the hold `release`, the line in the task's page, and a unit case.
- (c) The board server restarts itself when it sees a task newer than its release. Cost: a server
  that replaces its own code in the middle of a look, which only `lem serve ensure` does today.

Recommendation: (a), until a task begun on a newer release is seen on a real board. The run needs
a board that missed an update, and each act already refuses with the fix.

Seen by a builder of 2026-11-24 beside 3fdd5d1d; the run above is of this item.
