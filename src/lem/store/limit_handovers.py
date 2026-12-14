"""`plan-limit-handovers.json` in Lem's home folder, beside the record of the wait for the plan
limit (`store/plan_limit.py`): each hand-over after an update of Lem that the wait refused, so
that the board's server wakes its session when the wait ends (the plan
hooks-hold-after-the-keg-of-the-old-release-is-gone, decision 12; decision 12's own undo in the
plan plan-limit-waits-and-wakes-in-place).

A session whose plugin folder an update removed hands its task over with the why `update`
(`app/sessions/handing.py`), an open that Lem starts by itself, which the wait refuses
(`app/sessions/limit_hold.py`). The session then stops, and its newest turn is that refusal and
no 429, so no try of the wait wakes it. The refused hand-over is put here, one for each task of
each checkout, with the session that asked and the moment, under the lock
`plan-limit-handovers.lock`; the server's duty (`board/duties/handovers.py`) sends that session
`lem: SLUG update` once the record of the wait lists no pane, and takes the line off. Two writers
take turns under the lock: the hand-over that adds a line, and the duty that takes one off. No
file is no hand-over to wake. A release before this one reads no such file.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files, folders, locks
from lem.kernel.errors import Refusal
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from pathlib import Path

HANDOVERS = "plan-limit-handovers.json"
LOCK = "plan-limit-handovers.lock"


class Held(Frozen, frozen=True, kw_only=True):
    """A hand-over the wait refused: the main checkout of its workspace, its task, the agterm
    session that asked for it, and when."""

    checkout: str
    task: str
    session: str
    at: Moment


class Handovers(Frozen, frozen=True, kw_only=True):
    """Every hand-over the wait refused that no wake answered yet."""

    held: tuple[Held, ...] = ()


def read(home: Path) -> tuple[Held, ...]:
    """The hand-overs on record in Lem's home folder `home`; none when there is no file.
    Refused when the file is no record of them."""
    path = home / HANDOVERS
    try:
        body = path.read_bytes()
    except FileNotFoundError:
        return ()
    try:
        return msgspec.json.decode(body, type=Handovers).held
    except msgspec.DecodeError as error:
        raise Refusal(
            "plan-limit-handovers",
            f"{path} is no record of the hand-overs the plan limit held: {error}",
            f"the owner removes {path}; each session it named runs `lem session next` again",
        ) from error


def noted(home: Path, held: Held) -> None:
    """Put the hand-over `held` on record in Lem's home folder `home`, in the place of one of
    the same task of the same checkout."""
    with locks.held(folders.home_marked(home) / LOCK):
        others = (one for one in read(home) if not same_task(one, held))
        write(home, (*others, held))


def dropped(home: Path, held: Held) -> None:
    """Take the hand-over `held` off the record in Lem's home folder `home`; a newer one of the
    same task stays."""
    with locks.held(folders.home_marked(home) / LOCK):
        before = read(home)
        if held in before:
            write(home, tuple(one for one in before if one != held))


def same_task(one: Held, other: Held) -> bool:
    """Whether two hand-overs are of one task of one checkout."""
    return one.checkout == other.checkout and one.task == other.task


def write(home: Path, held: tuple[Held, ...]) -> None:
    """Write the record whole; the caller holds its lock."""
    body = msgspec.json.encode(Handovers(held=held))
    files.write_whole(home / HANDOVERS, body)
