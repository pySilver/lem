"""The `tried` line of a task's session acts, which the board server's wait for the plan limit
writes before each wake line it sends (`app/sessions/limit_step.py`, `tried_act`): the readers of
Lem 0.4.29, the release before, skip it and read every other line of the file, so that a task
whose session waited for the plan limit still works under 0.4.29
(`docs/plans/2026-12-11-plan-limit-waits-and-wakes-in-place.md`, criterion 9)."""

from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import msgspec

from fakes.records import MOMENT
from lem.app.sessions import acts, limit_step, log, opening
from lem.records.base import Frozen, Moment
from lem.store import plan_limit
from lem.store.retention import activity
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

SESSION = "session-1"
LIMITED = MOMENT + timedelta(minutes=5)
TRIED = MOMENT + timedelta(minutes=20)
WOKEN = MOMENT + timedelta(minutes=25)

# The session acts as Lem 0.4.29 reads them: `app/sessions/acts.py` at v0.4.29 has the same six
# acts as today, with no `Tried`; its `log.read` is today's.
type ActOf0429 = (
    acts.Open | acts.Close | acts.Wake | acts.Stopped | acts.Worked | acts.Missed
)


class TimedOf0429(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=False):
    """`Timed` of `store/retention/activity.py` as Lem 0.4.29 reads it."""

    kind: Literal["open", "close", "wake", "stopped", "worked", "missed"]
    at: Moment


def test_the_readers_of_lem_0_4_29_skip_a_tried_line_and_read_every_other_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    made(here, status="building", lead="builder")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    folder = here.folder(SLUG)
    pane = plan_limit.Waiting(
        checkout=str(here.where.checkout), task=SLUG, session=SESSION, limit=LIMITED
    )
    log.append(folder, limit_step.tried_act(pane, TRIED))
    log.append(folder, acts.Wake(at=WOKEN, session=SESSION, why="owner"))
    path = folder / log.ACTS
    lines = [line for line in path.read_bytes().split(b"\n") if line.strip()]
    assert msgspec.json.decode(lines[1])["kind"] == "tried"
    new = log.read(folder)
    assert [type(act) for act in new] == [acts.Open, acts.Tried, acts.Wake]
    monkeypatch.setattr(log, "Act", ActOf0429)
    old = log.read(folder)
    assert old == tuple(act for act in new if not isinstance(act, acts.Tried))
    assert [type(act) for act in old] == [acts.Open, acts.Wake]
    monkeypatch.setattr(activity, "Timed", TimedOf0429)
    assert activity.decoded(lines[1]) is None
    assert activity.acted(path) == (new[0].at, WOKEN)
