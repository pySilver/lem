"""The board the server keeps of a workspace: its version moves when a missed look starts to
starve a pull request, with no file changed, so an open page redraws its status bar while the
server's duties do not run."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.owner import forge
from lem.board.pages.kept import Kept, Tick
from lem.kernel import clock
from lem.store import tasks
from unit.board.duties.world import PULL
from unit.owner import looked
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.app.sessions.here import Here

MOVED = datetime(2026, 11, 30, 15, 27, tzinfo=UTC)
MORNING = datetime(2026, 11, 30, 6, 46, tzinfo=UTC)


def kept_at(
    monkeypatch: pytest.MonkeyPatch,
    here: Here,
    second: tuple[int, int],
    before: Kept | None = None,
) -> Kept:
    """The workspace `here` as one tick of the watch reads it, after the board `before`, with
    the wall clock at 15:`second`, half a second of the watch's clock after it."""
    minute, rest = second
    moment = datetime(2026, 11, 30, 15, minute, rest, tzinfo=UTC)
    monkeypatch.setattr(clock, "now", lambda: moment)
    now = before.live_at + 0.5 if before else 0
    tick = Tick(
        before=before, here=here, home=here.where.checkout / "home", environ={}, now=now
    )
    return tick.kept("")


def test_the_kept_version_moves_at_the_warnings_time_with_no_file_changed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Task 117 is in `open` since 15:27 and the last look was at 06:46: the board's version
    at 15:32:59 is one, at 15:33:00 another, and at 15:33:01 the same as at 15:33:00."""
    here = here_of(tmp_path)
    found = looked.opened("starved", pull=replace(PULL, number=117)).record
    moved = replace(found, task=replace(found.task, since=MOVED))
    tasks.create(here.where.state, moved)
    look = forge.Look(looked=MORNING)
    (here.where.state / forge.LOOK).write_bytes(msgspec.json.encode(look))
    before = kept_at(monkeypatch, here, (32, 59))
    after = kept_at(monkeypatch, here, (33, 0), before)
    assert before.files == after.files
    assert before.version != after.version
    assert kept_at(monkeypatch, here, (33, 1), after).version == after.version
