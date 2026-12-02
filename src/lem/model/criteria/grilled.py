"""What the grilling found, as every reader shows it: the owner's page, the criteria's question
in his Inbox, the lead's brief and the pull request (`stages/interview.md`, steps 5 and 6).

Two agents' lists go together: two obstacles of two agents that touch the same criteria, or the
load, at the same file are one, named by both; one that only one agent names stays, with its
name. Each agent's own list stays whole on the record. Lem writes every line here: an agent's
words are only the end of a line that Lem opens, each one line, as `lem criteria grill SLUG done`
checked it.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.records.base import Frozen
from lem.records.grilling import Obstacle

if TYPE_CHECKING:
    from lem.records.grilling import Grilling


class Merged(Frozen, frozen=True, kw_only=True):
    """One obstacle of the grilling, with the agents that named it, in the order of their
    seats."""

    obstacle: Obstacle
    by: tuple[str, ...]

    def takes(self, name: str, obstacle: Obstacle) -> bool:
        """Whether the obstacle of the agent `name` is this one: another agent named one
        that shares its key."""
        return name not in self.by and key_of(self.obstacle) == key_of(obstacle)

    def also(self, name: str) -> Merged:
        """This obstacle, named by the agent `name` too."""
        return replace(self, by=(*self.by, name))


def key_of(obstacle: Obstacle) -> tuple[tuple[int, ...], bool, str]:
    """What two agents' obstacles share when they are one: the criteria, the load, and the
    file of the place."""
    path, _, _ = obstacle.place.rpartition(":")
    return tuple(sorted(obstacle.criteria)), obstacle.load, path


def joined(
    found: tuple[Merged, ...], name: str, obstacle: Obstacle
) -> tuple[Merged, ...]:
    """`found` with the obstacle of the agent `name`: beside the first one of another agent
    that shares its key, else at the end."""
    same = next(
        (index for index, one in enumerate(found) if one.takes(name, obstacle)), None
    )
    if same is None:
        return (*found, Merged(obstacle=obstacle, by=(name,)))
    kept = list(found)
    kept[same] = found[same].also(name)
    return tuple(kept)


def merged(grilling: Grilling) -> tuple[Merged, ...]:
    """The obstacles of every agent that ended, each once: one that a later agent names too
    takes its name beside the first."""
    found: tuple[Merged, ...] = ()
    for grill in grilling.grills:
        for obstacle in grill.obstacles:
            found = joined(found, grill.name, obstacle)
    return found


def touched(obstacle: Obstacle) -> str:
    """The criteria and the load an obstacle touches, in words: "Criterion 2", "Criteria 1,
    3", "The load", "Criterion 2 and the load"."""
    numbers = ", ".join(map(str, obstacle.criteria))
    noun = "Criteria" if len(obstacle.criteria) > 1 else "Criterion"
    said = f"{noun} {numbers}" if numbers else ""
    if obstacle.load:
        said = f"{said} and the load" if said else "The load"
    return said


def line_of(found: Merged) -> str:
    """One obstacle as one line: what it touches, who named it, what it means, and where."""
    obstacle = found.obstacle
    names = " and ".join(map(str.capitalize, found.by))
    where = f"(`{obstacle.place}`)"
    return f"{touched(obstacle)} ({names}): {obstacle.means} {where}"
