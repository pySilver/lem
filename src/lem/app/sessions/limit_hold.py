"""The hold of the wait for the plan limit on each open of a session that Lem starts by itself.

`opening.opened_held` and `opening_unread.unread_held` call `checked` just before their launch,
so every path to a launch passes it: a wake of a task with no live session (`waking.opened`), a
queued task's turn, the night's `lem session open --why night`, and the hand-over of a session
whose plugin folder an update removed, with the why `update` (`handing.py`), which Lem 0.4.32
and before wrote too; such a hand-over that this refuses is put on record, and the board's server
wakes its session when the wait ends (`limit_handed.py`). An open whose why is one of
AUTOMATIC is refused with the code `plan-limit` while the record of the wait
(`store/plan_limit.py`) lists a pane, whatever its age, or while the open's own read finds a
waiting pane. That read is the look of the server's step (`limit_look.look`) at each live task
session of the open's own workspace and of every workspace on the board's list, since the
record is written only at the server's look and the wait starts at the 429. The whys of the
owner and of a hand-over (`new`, `owner`, `dead`, `stopped`, `handoff`, `record`) pass. The
guard's restart opens with `stopped`, as the owner's open over a stop does, so the guard's duty
holds it itself (`board/duties/guard.py`). A record the server wrote more than STALE_SECONDS
ago names the server's last look in the refusal, so that a stopped server is a loud refusal and
never a silent open.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.app import binding
from lem.app.sessions import limit_look
from lem.app.sessions.here import Here
from lem.kernel import clock, paths
from lem.kernel.errors import Refusal
from lem.store import places, plan_limit

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.base import Moment

CODE = "plan-limit"
AUTOMATIC = frozenset(
    ("queue", "merged", "conflict", "refused", "sync", "night", "update", "lifted")
)
# The age of the record past which the refusal names the server's last look: six looks of 20
# seconds, a guess.
STALE_SECONDS = 120
# The board's list of workspaces in Lem's home folder, which `board/workspaces.py` keeps; this
# read writes nothing.
WORKSPACES = "workspaces.json"
DEMO = "demo"
LATER = (
    "run this again after the wait ends: the board's row of the waiting task shows its "
    "next try"
)


def checked(here: Here, why: str, now: datetime) -> None:
    """Refuse the open for `why` while a task's session waits for the plan limit, when `why`
    is one of an open that Lem starts by itself; refused also when the record of the wait does
    not read."""
    if why not in AUTOMATIC:
        return
    home = home_of(here)
    wait = plan_limit.read(home)
    if wait.holds():
        raise refusal(wait.since() or now, wait.at, now)
    since = read_since(here, home, wait, now)
    if since is not None:
        raise refusal(since, None, now)


def holds(here: Here) -> bool:
    """Whether the record of the wait lists a pane; refused when it does not read."""
    return plan_limit.read(home_of(here)).holds()


def home_of(here: Here) -> Path:
    """Lem's home folder of the open: its workspace's, else the process's own."""
    return here.home or paths.home(os.environ)


def read_since(
    here: Here, home: Path, wait: plan_limit.Wait, now: datetime
) -> Moment | None:
    """The oldest 429 of a live task session whose newest turn is the plan limit now, as the
    open reads it itself; None when none waits."""
    sight = limit_look.look(heres_of(here, home), wait, frozenset(), now)
    found = [pane.limit or now for pane in sight.looked if pane.state == "limit"]
    return min(found, default=None)


def heres_of(here: Here, home: Path) -> tuple[Here, ...]:
    """The open's own workspace, and each other workspace of the board's list where Lem is
    set up, with its ports bound for this process's environment."""
    own = here.where.checkout.resolve()
    others = (path for path in listed(home) if path.resolve() != own)
    return (here, *(bound(path, home) for path in others if set_up(path)))


def listed(home: Path) -> tuple[Path, ...]:
    """The main checkouts on the board's list; none when there is no list."""
    path = home / WORKSPACES
    try:
        body = path.read_bytes()
    except FileNotFoundError:
        return ()
    try:
        found = msgspec.json.decode(body, type=tuple[str, ...])
    except msgspec.DecodeError as error:
        raise Refusal(
            "workspaces",
            f"{path} is no list of workspaces: {error}",
            f"remove {path}, and run lem board in each repository",
        ) from error
    return tuple(map(Path, found))


def set_up(checkout: Path) -> bool:
    """Whether Lem is set up in the checkout, with no example tasks in its state folder."""
    lem = (checkout / ".lem").is_dir()
    return lem and not (checkout / places.STATE / DEMO).exists()


def bound(checkout: Path, home: Path) -> Here:
    """The workspace of `checkout`, with its ports bound for this process's environment."""
    where = places.workspace(checkout)
    ports = binding.bound_for(where.checkout, os.environ)
    return Here(where=where, ports=ports, home=home)


def refusal(since: Moment, written: Moment | None, now: datetime) -> Refusal:
    """The refusal of an open while a session waits since `since`, which names the server's
    last look when it wrote the record at `written` more than STALE_SECONDS before `now`."""
    why = (
        f"a task's session waits for the plan limit since {clock.minute(since)}; Lem "
        "opens no session by itself until a try works"
    )
    if written is None or (now - written).total_seconds() <= STALE_SECONDS:
        return Refusal(CODE, why, LATER)
    return Refusal(
        CODE,
        f"{why}, and the board's server has not looked since {clock.minute(written)}",
        "the owner runs lem serve ensure, so that the board's server looks again and tries "
        "the waiting session",
    )
