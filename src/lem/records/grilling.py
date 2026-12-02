"""The grilling of a task's criteria before the owner's yes: one agent, or two each alone, read
the criteria against the code for obstacles and write no plan (`stages/interview.md`, step 5;
the owner's ruling of 2026-12-02).

The record keeps each agent's own list whole, as `lem criteria grill SLUG done` checked it: the
page, the Inbox, the lead and the pull request read this one home, and the merge of two lists is
only how they show it (`model/criteria/grilled.py`). A record of Lem 0.4.8 has no grilling.
"""

from lem.records.base import Frozen, Moment


class Obstacle(Frozen, frozen=True, kw_only=True):
    """One obstacle as an agent named it: the criteria it touches by their numbers, or the
    load, the place in the code that shows it (`path:line`), and what it means for the owner,
    in one line."""

    criteria: tuple[int, ...] = ()
    load: bool = False
    place: str
    means: str


class Grill(Frozen, frozen=True, kw_only=True):
    """One agent's grilling: its name and seat, the seat it stood in for, when it started and
    ended, why it failed, the obstacles it named and its short view of how the work can be
    built, five lines at most, as its guess."""

    name: str
    seat: str
    agent: str
    stood_in_for: str | None = None
    started: Moment
    ended: Moment | None = None
    failed: str | None = None
    obstacles: tuple[Obstacle, ...] = ()
    view: tuple[str, ...] = ()


class Grilling(Frozen, frozen=True, kw_only=True):
    """The newest grilling of the criteria: when it started, the mark of the criteria it read
    and their load, how many criteria there were, each agent's grilling, and the moment the
    owner's page stopped waiting for an agent that had not ended (`cut`)."""

    started: Moment
    digest: str
    load: str | None = None
    criteria: int
    grills: tuple[Grill, ...] = ()
    cut: Moment | None = None
