"""Whether one test file of a commit only trims the tests a review named out of reach
(`Reviewed.out_of_reach`), by the file's text before and after it (`app/landing/trim_carry.py`).

The file keeps every line but those `trim_tests.py` allows: each named test whole with the
blank lines around it, or only the named check of a case under two criteria. It goes whole only
when it holds no test the review did not name; a file that is not UTF-8 Python is never
trimmed. The plan's part is `trim_plan.py`.

A deletion is proven by one alignment of the two texts (`difflib`): when it removes no other
line and adds none, the newer text is the older with only allowed lines removed, whatever lines
a person meant to delete.
"""

import ast
from difflib import SequenceMatcher
from typing import TYPE_CHECKING, NamedTuple

from lem.model.landing import trim_tests

if TYPE_CHECKING:
    from lem.records.landing.review import OutOfReach

type Rows = trim_tests.Rows
type Block = trim_tests.Block

EQUAL = "equal"
REPLACE = "replace"


class Step(NamedTuple):
    """One step of an alignment of two texts (`SequenceMatcher.get_opcodes`): its kind, the
    lines of the older text and those of the newer, each counted from 0, the last left out."""

    tag: str
    first: int
    last: int
    start: int
    stop: int


def rows_of(text: bytes | None) -> Rows | None:
    """The lines of a file with their ends; None for a file that is not there or not UTF-8."""
    if text is None:
        return None
    try:
        return tuple(text.decode().splitlines(keepends=True))
    except UnicodeDecodeError:
        return None


def steps_of(old: Rows, new: Rows) -> tuple[Step, ...]:
    """One alignment of the older text with the newer."""
    matcher = SequenceMatcher(None, old, new, autojunk=False)
    return tuple(Step._make(code) for code in matcher.get_opcodes())


def removed(old: Rows, new: Rows) -> Block | None:
    """The lines of `old` that the alignment removes to make `new`; None when it adds or
    changes a line."""
    gone: set[int] = set()
    for step in steps_of(old, new):
        if step.tag == EQUAL:
            continue
        if step.start != step.stop:
            return None
        gone.update(range(step.first, step.last))
    return frozenset(gone)


def parsed(rows: Rows) -> list[trim_tests.Place] | None:
    """The tests of a Python file; None when it is no Python."""
    try:
        tree = ast.parse("".join(rows))
    except SyntaxError, ValueError:
        return None
    return trim_tests.tests_in(tree)


def whole_or_none(block: Block, gone: Block) -> bool:
    """Whether a block went whole, or kept every line."""
    return block <= gone or not block & gone


def cut_only(gone: Block, blocks: trim_tests.Blocks) -> bool:
    """Whether every removed line is allowed, and each block went whole or not at all."""
    whole, loose = blocks
    outside = gone - loose - frozenset[int]().union(*whole)
    return not outside and all(whole_or_none(block, gone) for block in whole)


def tests_trimmed(
    old_text: bytes | None, new_text: bytes | None, named: tuple[OutOfReach, ...]
) -> bool:
    """Whether the newer file is the older with only the named tests or checks removed, or
    is gone when the entries name every test of the older whole."""
    old = rows_of(old_text)
    places = None if old is None else parsed(old)
    if old is None or places is None:
        return False
    if new_text is None:
        return trim_tests.all_named(places, named)
    new = rows_of(new_text)
    gone = None if new is None else removed(old, new)
    blocks = trim_tests.blocks_of(old, places, named)
    if not gone or blocks is None:
        return False
    return cut_only(gone, blocks)
