"""Whether one test file of a commit only trims the tests a review named out of reach
(`Reviewed.out_of_reach`), by the file's text before and after it (`app/landing/trim_carry.py`).

The file keeps every line but those `trim_tests.py` allows: each named test whole with the
blank lines around it, only the named check of a case under two criteria, or only the named row
of a table test (`test_x[ID]`, `trim_rows.py`); and beside them what only they used
(`trim_names.py`), each text read with its imports one name a line (`trim_imports.py`). It goes
whole only when it holds no test the review did not name; a file that is not UTF-8 Python,
before or after, is never trimmed. The plan's part is `trim_plan.py`.

A deletion is proven against the allowed lines, not by one alignment of the two texts
(`difflib`): the alignment may add no line, and one place of each run it removes
(`trim_runs.py`) must remove only allowed lines.
"""

import ast
from difflib import SequenceMatcher
from typing import TYPE_CHECKING, NamedTuple

from lem.model.landing import (
    trim_added,
    trim_imports,
    trim_names,
    trim_rows,
    trim_runs,
    trim_tests,
)

if TYPE_CHECKING:
    from lem.records.landing.review import OutOfReach

type Rows = trim_tests.Rows
type Block = trim_tests.Block
type Lined = trim_imports.Lined
type Beside = trim_names.Beside
type Places = list[trim_tests.Place]
type Named = tuple[OutOfReach, ...]
type Gone = trim_runs.Gone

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


def removed(old: Rows, new: Rows) -> Gone | None:
    """The runs of `old` that the alignment removes to make `new`, each by its places
    (`trim_runs.py`); None when it adds or changes a line."""
    runs: list[range] = []
    for step in steps_of(old, new):
        if step.tag == EQUAL:
            continue
        if step.start != step.stop:
            return None
        runs.append(range(step.first, step.last))
    return trim_runs.gone_of(old, tuple(runs))


def whole_or_none(block: Block, gone: Block) -> bool:
    """Whether a block went whole, or kept every line."""
    return block <= gone or not block & gone


def cut_only(gone: Block, blocks: trim_tests.Blocks) -> bool:
    """Whether every removed line is allowed, and each block went whole or not at all."""
    whole, loose = blocks
    outside = gone - loose - frozenset[int]().union(*whole)
    return not outside and all(whole_or_none(block, gone) for block in whole)


def beside_of(old: Lined, new: Lined, places: Places, named: Named) -> Beside:
    """The names that went with the trim, and the tests it names whole: a row entry names
    none, so neither its test nor a class the test is in goes with its row."""
    dropped = trim_names.used(old.tree) - trim_names.named_in(new.tree)
    entire = [one.test for one in named if trim_rows.whole(one)]
    tests = [trim_tests.found(places, test) for test in entire]
    return trim_names.Beside(
        dropped=frozenset(dropped), named=frozenset(filter(None, tests))
    )


def checked(places: Places, named: Named) -> list[trim_tests.Test]:
    """The cases of the named checks."""
    cases = [
        trim_tests.found(places, one.test) for one in named if one.check is not None
    ]
    return [case for case in cases if case is not None]


def locals_of(cases: list[trim_tests.Test], beside: Beside) -> tuple[Block, ...]:
    """The assignments in a case whose names went with its removed check (ruff's F841)."""
    return tuple(
        frozenset(trim_tests.span(statement))
        for case in cases
        for statement in ast.walk(case)
        if isinstance(statement, trim_names.ASSIGNS)
        and trim_names.goes(beside, statement)
    )


def beside_blocks(
    old: Lined, beside: Beside, cases: list[trim_tests.Test]
) -> trim_tests.Blocks:
    """The statements outside the named tests that may go whole, with the blank lines around
    each, and the locals of the named checks in their cases."""
    going = [
        trim_tests.span(node)
        for node in trim_names.walked(old.tree.body)
        if node not in beside.named and trim_names.goes(beside, node)
    ]
    near = (trim_tests.blanks_around(old.rows, one) for one in going)
    loose = frozenset[int]().union(*near)
    whole = tuple(frozenset(one) for one in going)
    return (*whole, *locals_of(cases, beside)), loose


def joined(one: trim_tests.Blocks, two: trim_tests.Blocks) -> trim_tests.Blocks:
    """The blocks of both, and the blank lines of both."""
    whole = (*one[0], *two[0])
    return whole, one[1] | two[1]


def gone_allowed(old: Lined, new: Lined, gone: Gone, named: Named) -> bool:
    """Whether each removed run has a place that takes only the named tests or checks, and
    what only they used."""
    places = trim_tests.tests_in(old.tree)
    blocks = trim_tests.blocks_of(old.rows, places, named)
    if blocks is None:
        return False
    beside = beside_of(old, new, places, named)
    allowed = joined(blocks, beside_blocks(old, beside, checked(places, named)))
    return all(run_allowed(run, allowed) for run in gone)


def run_allowed(run: tuple[Block, ...], allowed: trim_tests.Blocks) -> bool:
    """Whether one place of a removed run removes only allowed lines."""
    return any(cut_only(place, allowed) for place in run)


def tests_trimmed(
    old_text: bytes | None, new_text: bytes | None, named: Named, *, base: bytes | None
) -> bool:
    """Only entries the branch added and what only they used may go. A new file
    may go whole when the entries name every test in it whole."""
    old = trim_imports.lined(old_text)
    if old is None:
        return False
    if new_text is None:
        return base is None and trim_tests.all_named(old.tree, named)
    if not trim_added.added(base, named):
        return False
    new = trim_imports.lined(new_text)
    gone = None if new is None else removed(old.rows, new.rows)
    if new is None or not gone:
        return False
    return gone_allowed(old, new, gone, named)
