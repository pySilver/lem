"""Which agent programs the project's seats need, for the roles a task needs and for the
experts and the fallback, which a task can do without."""

from typing import TYPE_CHECKING

from lem.adapters.claude_checkouts import main_checkout
from lem.records.base import Frozen
from lem.settings import seats
from lem.settings.load import settings_of

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.settings.shared import Seats


class Hosts(Frozen, frozen=True, kw_only=True):
    """The lead, the interactive pair, the required agents and the optional experts or fallback."""

    session: str = ""
    interactive: frozenset[str] = frozenset()
    required: frozenset[str] = frozenset()
    optional: frozenset[str] = frozenset()


def selected(folder: Path, environ: Mapping[str, str]) -> Hosts:
    """The next task's lead, planner, role programs and optional stand-ins, as the settings
    name them: Claude Code in each seat that no file names."""
    loaded = settings_of(main_checkout(folder), environ)
    return configured(loaded.settings.seats)


def configured(given: Seats) -> Hosts:
    """Read the roles supplied by the resolved settings."""
    lead = seats.split(given.session).agent
    pair = frozenset((lead, seats.split(given.planner).agent))
    roles = (given.builder, given.tester, given.writer, given.reviewer, given.merger)
    extras = (*given.experts, given.fallback)
    return Hosts(
        session=lead,
        interactive=pair,
        required=pair.union(seats.split(role).agent for role in roles),
        optional=frozenset(
            seats.split(role).agent for role in extras if isinstance(role, str)
        ),
    )
