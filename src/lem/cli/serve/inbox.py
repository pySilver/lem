"""Connect the board's lifespan to the owner's Inbox: its look, and the problems it reports."""

from functools import partial
from typing import TYPE_CHECKING

from lem.addons.inbox import schedule
from lem.board.duties import runner
from lem.board.turns import Turn

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.applications import Starlette

    from lem.board.facts import Facts


def targets(home: Path, facts: Facts) -> tuple[schedule.Target, ...]:
    """The local workspaces, each at the board's tailnet address when the door is open, and
    with no address while it is closed: the board's own address is the Mac's, a dead link on
    the owner's phone."""
    base = facts.tailnet.rstrip("/") if facts.tailnet else None
    found = []
    for name, space in runner.spaces(home, facts.host):
        url = f"{base}/{facts.host}/{name}/" if base else None
        found.append(schedule.Target(where=space, name=name, url=url))
    return tuple(found)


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
        ),
    )
