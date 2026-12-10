"""The seats a task's roles take, from `[seats]` of the settings: one string `agent/model:effort`
for each, from the first of three files that names it, else Lem's own (`project.seat_of` on
`main`).

The three files are this machine's own for the repository (`.lem/settings.local.toml`), the
team's (`.lem/settings.toml`), and the developer's for all his repositories (`settings.toml` in
Lem's home folder). The reviewer's, the planner's and the brainstorm's seat, and the fallback,
are written whole; a part the merge agent's, the session's or a worker's seat (the builder's,
the tester's, the writer's) leaves out is that agent's own default. The fallback stands in for
the reviewer, the planner, the merge agent or a worker whose agent gives an error and for an
expert of the grilling (`lem.app.criteria.grill_seats`), and opens a brainstorm whose seat cannot
start; `false` turns it off. The settings read the files and give each seat with its place
(`lem.settings.load.settings_of`); this module reads a seat's line into the parts a stage opens,
by the one rule of each seat in `lem.settings.seats`.
"""

from typing import TYPE_CHECKING, Literal

from lem.kernel.errors import Fault
from lem.ports.harness import Seat
from lem.records.base import Frozen
from lem.settings import seats as rules
from lem.settings.load import settings_of

if TYPE_CHECKING:
    from pathlib import Path

type Role = Literal[
    "reviewer",
    "planner",
    "merger",
    "session",
    "builder",
    "tester",
    "writer",
    "fallback",
    "brainstorm",
]


class Shown(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A seat as a stage opens it: its agent, model and effort, the line as written, and the
    place it came from; `seat` is false for a fallback that is off."""

    agent: str | None
    model: str | None
    effort: str | None
    seat: str | Literal[False]
    source: str

    def selected(self) -> Seat:
        """The seat to launch. Only the fallback can be off."""
        if self.agent is None:
            raise Fault("a disabled fallback has no agent to launch")
        return Seat(agent=self.agent, model=self.model, effort=self.effort)


def parsed(text: str, role: Role, where: str, source: str) -> Shown:
    """The settings parser also checks a seat taken from the task's record."""
    seat = rules.parsed(text, role, where)
    return Shown(
        agent=seat.agent, model=seat.model, effort=seat.effort, seat=text, source=source
    )


def seat_of(role: Role, checkout: Path, home: Path | None) -> Shown:
    """The seat of `role` from the nearest file that names it, else Lem's, as the settings
    read them (Lem's home folder `home`); the fallback as `seat: false` when a file turns it
    off."""
    found = settings_of(checkout, home=home)
    given = getattr(found.settings.seats, role)
    source = found.sources[f"seats.{role}"]
    if given is False:
        return Shown(agent=None, model=None, effort=None, seat=False, source=source)
    return parsed(given, role, f"{source}: seats.{role}", source)
