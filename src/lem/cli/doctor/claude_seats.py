"""The Claude Code rows when a seat names Claude: the program and Lem's agents for a task's session
on it, the program alone for another job on it, and the program as a recommendation for an
expert or the fallback.

Lem picks no agent by itself: on a Mac with no `claude` on the PATH, a job whose seat no file
names still sits on Claude Code, Lem's default. Its row says so, with the line that names a Codex
seat for each such job in the developer's own settings, which the owner runs or not. A `claude`
that is there but too old is no such case: its row says it is too old and gives the update line.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.init.template import reviewer_of
from lem.cli.doctor import agents, seat_needs, tool_words
from lem.cli.doctor.row import RECOMMENDED, Need, Row
from lem.cli.doctor.tools import tool_row
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

# The Codex seat the line names: the one `lem init` writes for a Codex reviewer.
CODEX_SEAT = reviewer_of("yes")


def by_default(row: Row, jobs: tuple[str, ...]) -> Row:
    """The words of a missing `claude` that the seats of Lem's default name."""
    named = ", ".join(jobs)
    line = " && ".join(
        f"lem settings set seats.{job} {CODEX_SEAT} --home" for job in jobs
    )
    return msgspec.structs.replace(
        row,
        detail=f"Lem's default seats name Claude Code ({named}), and claude is not on PATH",
        without_it=(
            "Lem picks no agent by itself: the owner installs Claude Code, or names a Codex "
            "seat for each of these jobs in the settings with the line of this row"
        ),
        line=line,
    )


def session_rows(look: Look) -> tuple[Row, ...]:
    """Claude Code with Lem's agents, for a task's session on it: the part of `main`, whose
    `claude` names the jobs at Lem's default when it is not on the PATH. A `claude` on the PATH
    that is too old keeps the row of `agents.claude_dated`, with its update line and no Codex
    line: the owner updates the Claude Code he has."""
    first, *rest = agents.claude_rows(look)
    if first.found or look.which(tool_words.CLAUDE.program) is not None:
        return (first, *rest)
    try:
        defaults = seat_needs.needs(look).by_default(seat_needs.CLAUDE)
    except Refusal:
        defaults = ()
    return (by_default(first, defaults) if defaults else first, *rest)


def program_row(look: Look, need: Need, defaults: tuple[str, ...]) -> Row:
    """Claude Code for a job other than the session."""
    row = msgspec.structs.replace(tool_row(look, tool_words.CLAUDE), need=need)
    if not row.found and defaults:
        return by_default(row, defaults)
    return row


def optional_row(look: Look, agent: str) -> Row:
    """An expert's or the fallback's agent: its absence stops no task."""
    row = tool_row(look, tool_words.CLAUDE if agent == "claude" else tool_words.CODEX)
    return msgspec.structs.replace(
        row,
        need=RECOMMENDED,
        used_for="a configured expert or fallback seat",
        without_it="the owner can select an available expert or fallback",
    )
