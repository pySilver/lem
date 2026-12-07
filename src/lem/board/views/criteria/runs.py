"""A case as the tab Criteria and decisions draws it: its lines cut into runs at each label, and
each step with the one number its file gives it.

A criterion's case and a decision's story keep each step whole, its number in it (`1. Order
1042 ...`), and a label between two runs ("After:") as a line of its own. The tab shows that number
once, as written, and adds none of its own: a run that starts again at `1.` after a label shows
`1.`, and numbers out of order show as written. A label is a line with no number that ends in
`:`; a line that starts with a number is a step, also when it ends in `:`.
"""

import re
from typing import TYPE_CHECKING

from lem.board.inputs.task.criteria import Case, Step

if TYPE_CHECKING:
    from collections.abc import Iterable

NUMBERED = re.compile(r"^(\d+[.)])\s+(.*)$", re.DOTALL)


def step_of(said: str) -> Step:
    """A step with its number cut off its words, or a step written with no number."""
    numbered = NUMBERED.match(said)
    if numbered is None:
        return Step(text=said)
    return Step(number=numbered[1], text=numbered[2])


def is_label(said: str) -> bool:
    """Whether a line is a label between two runs: no number, and it ends in `:`."""
    return said.endswith(":") and NUMBERED.match(said) is None


def joined(runs: tuple[Case, ...], said: str) -> tuple[Case, ...]:
    """The runs with one more line: a label opens a run, a step goes in the last one."""
    if is_label(said):
        return (*runs, Case(label=said))
    last = runs[-1] if runs else Case()
    steps = (*last.steps, step_of(said))
    run = Case(label=last.label, steps=steps)
    before = runs[:-1]
    return (*before, run)


def cases_of(lines: Iterable[str]) -> tuple[Case, ...]:
    """The runs of a case, from its lines in order."""
    runs: tuple[Case, ...] = ()
    for line in lines:
        if line.strip():
            runs = joined(runs, line.strip())
    return runs
