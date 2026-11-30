"""A stop of `base`'s rebase whose files are all built files, rebuilt by the commands the
settings name (`[built]`, read from the main checkout as the base has it, never from the task's
branch): which commands a stop runs, what they may change, and what the landing keeps of each
rebuild.

A command that two files share runs once. What it may change is each path the settings name with
a command that ran at the stop (`bundle.js.map` beside `bundle.js`); any other change (a lock
file, a source the replay staged, a new untracked file git does not ignore) fails the rebuild, and
the conflict goes to a builder as one that is not built does.
"""

from typing import TYPE_CHECKING

from lem.records.base import Frozen
from lem.records.landing.start import Rebuilt

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable, Mapping

type Paths = tuple[str, ...]
# Each built file of the settings with the command that writes it.
type Built = Mapping[str, str]


class Ran(Frozen, frozen=True, kw_only=True):
    """One command of a rebuild and its exit; None for a command stopped at its time limit."""

    command: str
    exit: int | None


def commands_of(files: Paths, built: Built) -> Paths | None:
    """The commands that rebuild the files of a stop, each once, in the order of the files;
    None when a file of it is not built, or it has none."""
    found = [built.get(path) for path in files]
    if not found or None in found:
        return None
    return tuple(dict.fromkeys(command for command in found if command))


def allowed(built: Built, ran: Iterable[str]) -> frozenset[str]:
    """Each path the settings name with a command that ran: what a rebuild may change."""
    commands = frozenset(ran)
    return frozenset(path for path, command in built.items() if command in commands)


def outside(changed: Collection[str], may: Collection[str]) -> Paths:
    """The changed paths a rebuild may not change, sorted."""
    return tuple(sorted(path for path in changed if path not in may))


def rebuilt_of(paths: Iterable[str], built: Built) -> tuple[Rebuilt, ...]:
    """The record of each path a rebuild wrote, with the command that wrote it, sorted by
    path."""
    ordered = sorted(paths)
    return tuple(Rebuilt(path=path, command=built[path]) for path in ordered)


def summed(kept: Iterable[Rebuilt], new: Iterable[Rebuilt]) -> tuple[Rebuilt, ...]:
    """The rebuilds of `kept` and then `new`, one for each path, with the latest command."""
    each = (*kept, *new)
    found = {one.path: one for one in each}
    return tuple(found.values())
