"""The part of the pull request that lists each repair's places
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, criterion 2, rule C and task 3), in two
places: one line for each block of a repair's list in the messages of the branch's commits
(`Facts.repairs`, `model/landing/repair_list.py`), its rule, its search and its places.

The body holds the lines in a closed fold, one of the body's parts (`pr_text.parts`), so a body
over GitHub's limit names it (`pr_size.py`); the details, which the merge agent reads, hold the
same lines under a heading of their own. A branch with no block has neither (criterion 5).
"""

import re
from typing import TYPE_CHECKING

from lem.app.landing import pr_folds
from lem.app.landing.pr_inputs import Block, block

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.model.landing.propose_facts import Facts
    from lem.model.landing.repair_list import Place, Repair

SHORT = 9
# The name of the part, as the body's fold says it and as a refusal of the body's size names it.
REPAIRS = "Repairs"
HEADING = f"## {REPAIRS}"
# The runs of backticks inside a text that a code span around it has to be longer than.
TICKS = re.compile(r"`+")
TICK = "`"
UNREAD = "not in the form of a repair's list, as written: {0}"
WHOLE = '{0}: rule "{1}"; search {2}; {3}'


def code(text: str) -> str:
    """`text` as a code span that no backtick inside it closes."""
    runs = map(len, TICKS.findall(text))
    longest = max(runs, default=0)
    fence = TICK * (longest + 1)
    padded = f" {text} " if longest else text
    return f"{fence}{padded}{fence}"


def lead_of(repair: Repair) -> str:
    """The opening of a block's line: what it repairs, and its commit."""
    what = repair.of or "a repair"
    if repair.commit is None:
        return f"- {what}"
    short = repair.commit[:SHORT]
    return f"- {what} ({short})"


def line_of(repair: Repair) -> str:
    """One block's line: what it repairs and its commit, then its rule, its search and each
    place with what the repair did there; a block out of the form by its lines as written."""
    lead = lead_of(repair)
    if not repair.in_form:
        written = " / ".join(repair.text.splitlines())
        return f"{lead}: {UNREAD.format(code(written))}"
    places = ", ".join(map(place_line, repair.places))
    return WHOLE.format(lead, repair.rule, code(repair.search), places)


def place_line(place: Place) -> str:
    """One place of a block, and what the repair did there."""
    return f"{code(place.where)} {place.state}"


def lines(facts: Facts) -> Lines:
    """The line of each block, in the order of the branch's commits; none with no block."""
    return tuple(map(line_of, facts.repairs))


def folded_repairs(facts: Facts) -> tuple[Block, ...]:
    """The body's part: the lines in a closed fold, or nothing."""
    shown = lines(facts)
    return (pr_folds.fold(REPAIRS, shown),) if shown else ()


def headed_repairs(facts: Facts) -> tuple[Block, ...]:
    """The details' part: the lines under their heading, or nothing."""
    return block(HEADING, lines(facts))
