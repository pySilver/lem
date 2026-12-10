"""The rows of the agents this project's seats name (`app/seat_host.py`).

A project that sets no seat gets the rows of `main`: Claude Code leads every task, and the parts
come as `tool_parts.py` and `machine_parts.py` list them. A seat on Codex adds the Codex program
and, for a session or a planner on Codex, Lem's plugin for Codex, its Inbox tools and its skills;
the rows of a Claude Code session go when no task's session runs on Claude Code. A settings file
whose seats do not read is a row of its own, and every other row still comes.
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app import seat_host
from lem.cli.doctor import codex, tool_words
from lem.cli.doctor.plannotator_rows import plannotator_rows
from lem.cli.doctor.row import RECOMMENDED, REQUIRED, Row
from lem.cli.doctor.tools import tool_row
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Part


# The rows that only a task's session on Claude Code needs.
CLAUDE_SESSION = frozenset(
    (
        "permission mode",
        "lem plugin scope",
        "correction hook",
        "hook modules",
        "reads of Lem's files",
        "installed Lem",
        "Lem's versions",
        "hooks/run finds lem-hook",
    )
)
CODEX = "codex"
CLAUDE = "claude"


def parts(look: Look, common: tuple[Part, ...]) -> Iterator[Part]:
    """The parts of the agents the seats name, in the order of `common`."""
    try:
        hosts = seat_host.selected(look.folder, look.environ)
    except Refusal as refused:
        yield ("configured seats", REQUIRED, partial(failed_seats, error=refused))
        hosts = seat_host.Hosts(session=CLAUDE)
    for part in common:
        yield from role_parts(part, hosts)


def role_parts(part: Part, hosts: seat_host.Hosts) -> Iterator[Part]:
    """One part as the seats need it."""
    name, need, _ = part
    if name in {CLAUDE, CODEX}:
        yield from agent_parts(part, hosts)
        return
    if name == "plannotator" and hosts.session != CLAUDE:
        yield (name, need, partial(plannotator_rows, session=hosts.session))
        return
    if hosts.session == CODEX and name.endswith(" skill"):
        skill = name.removesuffix(" skill")
        yield (name, need, partial(codex.skill, name=skill, need=need))
        return
    if hosts.session == CLAUDE or name not in CLAUDE_SESSION:
        yield part


def agent_parts(part: Part, hosts: seat_host.Hosts) -> Iterator[Part]:
    """The session's agent with its plugin, and the program of every other seat's agent."""
    if part[0] == CODEX:
        yield from codex_parts(part, hosts)
    elif hosts.session == CLAUDE:
        yield part
    elif CLAUDE in hosts.required:
        yield (CLAUDE, REQUIRED, partial(tool_row, tool=tool_words.CLAUDE))
    elif CLAUDE in hosts.optional:
        yield (CLAUDE, RECOMMENDED, partial(optional_agent, agent=CLAUDE))


def codex_parts(part: Part, hosts: seat_host.Hosts) -> Iterator[Part]:
    """Codex with Lem's plugin for a session or a planner on it, the program alone for
    another seat on it, and the row of `main` while no seat needs it."""
    if CODEX in hosts.interactive:
        yield (CODEX, REQUIRED, codex.program)
        yield ("Lem for Codex", REQUIRED, codex.plugin)
    elif CODEX in hosts.required:
        yield (CODEX, REQUIRED, codex.program)
    else:
        yield part


def optional_agent(look: Look, agent: str) -> Row:
    """An expert's or the fallback's agent: its absence stops no task."""
    row = tool_row(look, tool_words.CLAUDE if agent == CLAUDE else tool_words.CODEX)
    return msgspec.structs.replace(
        row,
        need=RECOMMENDED,
        used_for="a configured expert or fallback seat",
        without_it="the owner can select an available expert or fallback",
    )


def failed_seats(look: Look, error: Refusal) -> Row:
    """The settings' refusal, beside the rows that do not need the seats."""
    return Row(
        name="configured seats",
        need=REQUIRED,
        found=False,
        detail=error.why,
        used_for="select the agents the owner's project requires",
        without_it=error.fix,
    )
