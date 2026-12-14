"""The update's steps of Lem in Codex (`plan.py`), planned from what Codex lists at that moment:
Codex's three commands for the target (`hooks/versions.codex_update`), each only when its fact
needs it, when Codex lists `lem@lem` of Lem's source older than the target, or the mark of a
half-done update of Codex stands. A `lem@lem` that Codex lists at the target is no step, whatever
the mark says. No Lem in Codex is no step; a fork's Lem, or a version that cannot be read, is
left.
"""

import shlex

from lem.hooks import versions
from lem.model.update.facts import Codex, readable
from lem.model.update.steps import (
    Check,
    Left,
    Part,
    Step,
    is_behind,
    top_of,
    unreadable,
)

CODEX = "Lem in Codex"
# The command that updates a fork's Codex install by hand: its own marketplace, then the plugin.
CODEX_FORK = "codex plugin marketplace upgrade lem && codex plugin add lem@lem"
CHECKS: tuple[Check, ...] = ("exit", "exit", "codex")


def codex_step(line: str, check: Check) -> Step:
    """The Codex step of the command `line`."""
    return Step(argv=tuple(shlex.split(line)), name=CODEX, check=check)


def codex_steps(codex: Codex, target: str) -> tuple[Step, ...]:
    """Codex's three commands for `target`, the marketplace's removal only when Codex lists a
    marketplace `lem`."""
    lines = versions.codex_update(target).split(" && ")
    steps = tuple(map(codex_step, lines, CHECKS, strict=True))
    return steps if codex.market else steps[1:]


def codex_part(codex: Codex | None, target: str) -> Part:
    """The steps of Lem in Codex when it is behind `target`, or the install left."""
    if codex is None or not (codex.listed or codex.half):
        return Part()
    if codex.other is not None:
        return Part(left=(Left(name=CODEX, why=codex.other, command=CODEX_FORK),))
    reads = codex.listed and readable(codex.version) is not None
    if not reads and not codex.half:
        update = versions.codex_update(target)
        why = unreadable(codex.version)
        return Part(left=(Left(name=CODEX, why=why, command=update),))
    if reads and not is_behind(codex.version, top_of(target)):
        return Part()
    return Part(steps=codex_steps(codex, target))
