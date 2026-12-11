"""The session of a task whose record this Lem cannot read (`docs/plans/2026-12-08-a-release-
stops-no-task.md`, question 4 of the plan talk): `lem session open` opens the task's own
session, which repairs the record, with no read of the record beyond its slug; and after an
update of Lem, the hand-over of the session that met the version guard opens it (review 1,
must-fix 1)."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec

from fakes.records import MOMENT
from lem.app.sessions import brief, guarded, handing, log, opening_unread
from lem.app.sessions.acts import Open
from lem.app.sessions.handoff import HANDOFF
from lem.store import tasks
from unit.sessions.terminal import CALLER
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

LATER = MOMENT + timedelta(hours=2)


def unread(here: Here) -> None:
    """Make the task's record one this Lem cannot read: a mode it does not know."""
    made(here, status="building")
    path = here.folder(SLUG) / tasks.RECORD
    body = msgspec.json.decode(path.read_bytes())
    body["task"]["mode"] = "together"
    path.write_bytes(msgspec.json.encode(body))


def test_an_unread_record_gets_its_session_in_the_phase_of_its_newest_open(
    tmp_path: Path,
) -> None:
    """The log names the landing, so the session opens in the landing, in the workspace of
    that open, with the stage of the repair and the refusal's words in its brief."""
    here = here_of(tmp_path / "shop")
    unread(here)
    folder = here.folder(SLUG)
    gone = Open(
        at=MOMENT,
        session="S-GONE",
        name=SLUG,
        phase="land",
        why="owner",
        workspace="W-1",
    )
    log.append(folder, gone)
    found = opening_unread.opened(here, SLUG, "record", LATER)
    assert (found.phase, found.already, found.workspace) == ("land", False, "W-1")
    newest = log.newest_open(log.read(folder))
    assert newest is not None
    assert (newest.session, newest.why, newest.phase, newest.after_end) == (
        found.session,
        "record",
        "land",
        False,
    )
    text = (folder / brief.BRIEF).read_text(encoding="utf-8")
    assert "`skills/lem/stages/record.md`" in text
    assert "Invalid enum value 'together' - at `$.task.mode`" in text


def test_an_unread_record_with_no_open_on_record_opens_in_the_build(
    tmp_path: Path,
) -> None:
    """With no open in its log, the session opens in the build, in the caller's workspace."""
    here = here_of(tmp_path / "shop")
    unread(here)
    found = opening_unread.opened(here, SLUG, "record", LATER)
    assert (found.phase, found.workspace) == ("build", "W-1")
    again = opening_unread.opened(here, SLUG, "record", LATER + timedelta(seconds=5))
    assert (again.already, again.session) == (True, found.session)


HANDED_OFF = f"""task: {SLUG} · from land · written: 2026-11-25T11:00Z

## Settled
- the landing's checks ran

## Open
- none

## Next step
- repair the record

## Failed
- none

## Changed files
- none
"""


def test_after_an_update_the_hand_over_of_an_unread_record_opens_its_repair(
    tmp_path: Path,
) -> None:
    """The old session, still alive, meets the version guard: the guard gives it the phase of
    its open, and its `lem session next --update` opens the fresh session that repairs the
    record in place of it."""
    here = here_of(tmp_path / "shop")
    unread(here)
    folder = here.folder(SLUG)
    old = Open(
        at=MOMENT,
        session=CALLER.id,
        name=SLUG,
        phase="land",
        why="owner",
        workspace="W-1",
    )
    log.append(folder, old)
    seen = guarded.seen(here.where.checkout, SLUG, CALLER.id)
    assert seen is not None
    assert (seen.phase, seen.unread, seen.carried_by) == ("land", True, None)
    (folder / HANDOFF).write_text(HANDED_OFF, encoding="utf-8")
    made_now = handing.hand_on(here, SLUG, same=False, now=LATER, why="update")
    assert (made_now.phase, made_now.old, made_now.ended) == ("land", CALLER.id, "land")
    assert made_now.session != CALLER.id
    newest = log.newest_open(log.read(folder))
    assert newest is not None
    assert (newest.session, newest.why) == (made_now.session, "update")
    text = (folder / brief.BRIEF).read_text(encoding="utf-8")
    assert "`skills/lem/stages/record.md`" in text
    assert str(folder / HANDOFF) in text
