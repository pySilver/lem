"""Connect the board's lifespan to the owner's Inbox: its look, the problems it reports, and this
Mac's read of its idle time and its lock, which moves a talk's questions to the Inbox while the
owner is away (`addons/inbox/moves.py`)."""

from functools import partial
from typing import TYPE_CHECKING

from lem.adapters.ioreg_mac import Ioreg
from lem.addons.inbox import schedule
from lem.board.duties import runner
from lem.board.turns import Turn

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.applications import Starlette

    from lem.board.facts import Facts
    from lem.store.places import Workspace


def targets(home: Path, facts: Facts) -> tuple[schedule.Target, ...]:
    """The local workspaces, each at the board's tailnet address when the door is open, and
    with no address while it is closed: the board's own address is the Mac's, a dead link on
    the owner's phone; each with the machine's name, which the weekly digest's subject says."""
    base = facts.tailnet.rstrip("/") if facts.tailnet else None
    return tuple(
        target_of(space, name, base, facts.host)
        for name, space in runner.spaces(home, facts.host)
    )


def target_of(
    space: Workspace, name: str, base: str | None, host: str
) -> schedule.Target:
    """The workspace `space`, named `name` on the board of the machine `host`, at its address
    under the tailnet's `base`, or with none while the door is closed."""
    url = f"{base}/{host}/{name}/" if base else None
    return schedule.Target(where=space, name=name, url=url, host=host)


def reported(problems: dict[str, str], name: str, problem: str | None) -> None:
    """Keep the last failure for this workspace until a good look clears it."""
    if problem is None:
        problems.pop(name, None)
    else:
        problems[name] = problem


def bind(app: Starlette) -> None:
    """Give the server its Inbox callbacks before its lifespan starts."""
    state = app.state
    state.inbox_problems = {}
    state.inbox_turn = Turn(
        name="the look at the Inbox",
        every=schedule.INTERVAL,
        step=partial(
            schedule.cycle,
            partial(targets, state.home, state.facts),
            partial(reported, state.inbox_problems),
            mac=Ioreg(),
        ),
    )
