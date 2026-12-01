"""What the cases of the board's server share: a task of the board's workspace, and the task's
session opened as Lem opens it."""

import dataclasses
from typing import TYPE_CHECKING

from fakes.records import record
from lem.app.sessions import here, opening
from lem.kernel import clock
from lem.store import tasks
from unit.sessions.terminal import CALLER

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.record import Record
    from unit.board.acts.conftest import Board

SLUG = "gift-note"


def made(board: Board, slug: str = SLUG, **fields: object) -> Record:
    """A task of the board's workspace, with `fields` over a queued one."""
    return tasks.create(board.state, record(slug, **fields))


def read(board: Board, slug: str = SLUG) -> Record:
    """The task's record now."""
    return tasks.read(board.state, slug)


def opened(board: Board, slug: str = SLUG, at: datetime | None = None) -> str:
    """Open the task's session as Lem opens it, now or at `at`, and give its id."""
    mine = dataclasses.replace(here.bound(board.checkout), caller=CALLER.id)
    moment = clock.now() if at is None else at
    made_now = opening.open_session(mine, slug, "owner", None, moment)
    return made_now.session
