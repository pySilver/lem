"""The `missed` line of a task's session acts, which only Lem 0.4.26 wrote, for a wake for the
owner's word that the terminal did not take: this release reads it so that a file of acts of
0.4.26 still reads, the readers of Lem 0.4.24 skip it, and the guard and the feed read it as no
work of the session (`app/sessions/acts.py`, `Missed`;
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 4)."""

from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest

from fakes.records import MOMENT
from lem.app.sessions import acts, guard_look, log, opening
from lem.app.sessions.guard_rule import Timeline
from lem.board.views.activity import tell_sessions
from lem.records.base import Frozen, Moment
from lem.store.retention import activity
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

SESSION = "session-1"
LATER = MOMENT + timedelta(minutes=5)
FAULT = "agtermctl: msg send to session-1:left got no answer"

# The session acts as Lem 0.4.24 reads them: `app/sessions/acts.py` at v0.4.24 has the
# same five acts as today, with no `Missed`.
type ActOf0424 = acts.Open | acts.Close | acts.Wake | acts.Stopped | acts.Worked


class TimedOf0424(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=False):
    """`Timed` of `store/retention/activity.py` as Lem 0.4.24 reads it."""

    kind: Literal["open", "close", "wake", "stopped", "worked"]
    at: Moment


def live(tmp_path: Path) -> Here:
    """A task in its build with its live session, `session-1`."""
    here = here_of(tmp_path)
    made(here, status="building", lead="builder")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    return here


def test_a_missed_line_of_lem_0_4_26_reads_and_the_readers_of_lem_0_4_24_skip_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = live(tmp_path)
    missed = acts.Missed(at=LATER, session=SESSION, why="owner", said=FAULT)
    log.append(here.folder(SLUG), missed)
    log.append(here.folder(SLUG), acts.Wake(at=LATER, session=SESSION, why="owner"))
    path = here.folder(SLUG) / log.ACTS
    lines = [line for line in path.read_bytes().split(b"\n") if line.strip()]
    assert msgspec.json.decode(lines[1])["kind"] == "missed"
    with pytest.raises(msgspec.ValidationError):
        msgspec.json.decode(lines[1], type=TimedOf0424)
    assert activity.decoded(lines[1]) == LATER
    new = log.read(here.folder(SLUG))
    assert missed in new
    monkeypatch.setattr(log, "Act", ActOf0424)
    old = log.read(here.folder(SLUG))
    assert old == tuple(act for act in new if not isinstance(act, acts.Missed))
    assert [type(act) for act in old] == [acts.Open, acts.Wake]


def test_the_guard_and_the_feed_read_a_miss_as_no_work_of_the_session() -> None:
    act = acts.Missed(at=LATER, session=SESSION, why="owner", said=FAULT)
    assert guard_look.event_of(act) is None
    told = tell_sessions.act(act, Timeline(events=()))
    assert told.head == "The wake for the owner’s word did not reach the task’s session"
    assert FAULT in told.text
