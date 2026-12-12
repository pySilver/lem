"""Lem 0.4.29 reads what this release writes for a hold that only the owner clears, and this
release reads each hold that 0.4.29 wrote (`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`,
criterion 9; the two-release rule of AGENTS.md).

The hold of a release and the hold of the owner's step are each a `Blocked` with the old keys
only (the owner's O17a), with a state entry of the old form: each decodes as the struct of
0.4.29, which forbids a key it does not know, and so does the state entry of the lift. The new
wake `lem: SLUG lifted` is a line of `session-acts.jsonl` that 0.4.29's reader skips, as it
skips any line it cannot decode (`app/sessions/log.read` of 0.4.29), while it still reads the
lines beside it. The structs below are 0.4.29's, read with `git show v0.4.29:PATH`."""

import contextlib
from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import msgspec

from fakes.records import MOMENT, record
from lem.app.sessions import log
from lem.app.sessions.acts import Wake
from lem.kernel import release
from lem.model.landing import explainer_block, waits_for
from lem.records.base import Moment, Sha, Tagged
from lem.records.holds import Blocked
from lem.store import places, tasks
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.records.record import Record

SLUG = "lem-proposes-the-split"
SESSION = "6F1C2D3E-0000-4000-8000-00000000A1B2"


class BlockedBefore(
    Tagged, tag="blocked", frozen=True, kw_only=True, forbid_unknown_fields=True
):
    """`records/holds.py:Blocked` of Lem 0.4.29."""

    why: str
    fix: str
    after: str | None = None
    seat: str | None = None
    since: Moment
    repaired: bool = False


class StateNotedBefore(
    Tagged, tag="state", frozen=True, kw_only=True, forbid_unknown_fields=True
):
    """`records/journal/task.py:StateNoted` of Lem 0.4.29."""

    at: Moment
    status: str
    hold: str | None = None
    line: str | None = None
    opening: str | None = None
    branch: str | None = None
    head: Sha | None = None
    subject: str | None = None


type WakeWhyBefore = Literal[
    "merged",
    "conflict",
    "refused",
    "queue",
    "sync",
    "owner",
    "inbox",
    "status",
    "replaced",
]


class WakeBefore(Tagged, tag="wake", frozen=True, kw_only=True):
    """`app/sessions/acts.py:Wake` of Lem 0.4.29."""

    at: Moment
    session: str
    why: WakeWhyBefore
    head: str | None = None
    base: str | None = None
    unread: bool = False
    after_end: bool = False


def read_before(found: Record) -> tuple[BlockedBefore | None, StateNotedBefore]:
    """The task's hold and the newest state entry of the record as written, decoded as Lem
    0.4.29 decodes them."""
    raw = msgspec.json.decode(msgspec.json.encode(found))
    hold = raw["task"].get("hold")
    old = None
    if hold is not None:
        old = msgspec.json.decode(msgspec.json.encode(hold), type=BlockedBefore)
    entry = msgspec.json.encode(raw["journal"][-1])
    return old, msgspec.json.decode(entry, type=StateNotedBefore)


def acts_before(folder: Path) -> list[str]:
    """The why of each wake of the task folder's acts that 0.4.29's reader keeps: it skips a
    line it cannot decode."""
    found: list[str] = []
    for raw in filter(bytes.strip, (folder / log.ACTS).read_bytes().split(b"\n")):
        with contextlib.suppress(msgspec.DecodeError):
            found.append(msgspec.json.decode(raw, type=WakeBefore).why)
    return found


def test_lem_0_4_29_reads_the_new_holds_and_skips_the_lifted_wake(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    space = workspace(tmp_path)
    landing = record(SLUG, status="landing")
    # each form as this release writes it, and the record after the lift of the first
    release_hold = waits_for.released(
        landing, running="0.4.29", why="the body is over GitHub's limit", now=MOMENT
    )
    step_hold = waits_for.stepped(
        landing,
        why="the reviews could not move into their archive",
        fix="put the reviews folder right, then say go on",
        now=MOMENT,
    )
    tasks.create(space.state, release_hold)
    monkeypatch.setattr(release, "running", lambda: "0.4.30")
    lifted = tasks.read(space.state, SLUG)
    for written in (release_hold, step_hold):
        hold, entry = read_before(written)
        assert hold is not None
        assert written.task.hold == Blocked(**msgspec.structs.asdict(hold))
        assert (entry.status, entry.hold) == ("landing", "blocked")
    hold, entry = read_before(lifted)
    assert hold is None
    assert (entry.at, entry.status, entry.hold) == (MOMENT, "landing", None)
    # a hold 0.4.29 wrote, the block of the explainer page, reads on this release as it was
    # written, and is no hold of a release or of the owner's step
    old = explainer_block.blocked(
        record("export-notes", status="landing"),
        tip="1" * 40,
        why="no browser",
        now=MOMENT,
    )
    tasks.create(space.state, old)
    kept = tasks.read(space.state, "export-notes")
    assert kept.task.hold == old.task.hold
    assert waits_for.held(kept.task) is None
    # the lifted wake beside a status wake: this release reads both, 0.4.29 the status one
    folder = places.task_folder(space.state, SLUG)
    later = MOMENT + timedelta(minutes=5)
    log.append(folder, Wake(at=later, session=SESSION, why="status"))
    log.append(folder, Wake(at=later, session=SESSION, why="lifted"))
    wakes = [act.why for act in log.read(folder) if isinstance(act, Wake)]
    assert wakes == ["status", "lifted"]
    assert acts_before(folder) == ["status"]
