"""The options of a breaker's document and the one it recommends, as the owner's question names
them (criteria 13 and 14 of `docs/plans/2026-12-07-explainer-at-each-approval.md`).

`templates/breaker.md` writes each option as `A: LABEL`: a column head of the table of the part
"The options", and a bold label of the list under it, which may be shorter (`**B: Keep it as a
measure**` under the head `B: Keep it as a measure that never fails`, safety stop 20 of
flaky-checks-fixed-not-rerun). The heads of the table are the labels; a part with no such head
takes the bold labels of its list. The part "The recommendation" names its option in bold, `**A:
LABEL.**`, and its reason after it on the same line; the option it names is found by its letter,
so the question's `Recommended:` line is the label exactly as its choice writes it. The Inbox cuts
a choice's label at its first dash (`model/asks/choices.py:choice_of`), so a label that holds one
is the words before it: `A: Keep the test — report its time` is the option `A: Keep the test`. A
recommendation whose letter names no option is none: no card names a recommendation that the
document does not hold.
"""

import re
from typing import TYPE_CHECKING

from lem.model.asks.choices import choice_of
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Iterable

# An option's label: one capital letter, a colon, then its words.
LABEL = re.compile(r"[A-Z]:\s+\S.*")
# A bold label at the start of a line of the list, or of the recommendation's callout.
BOLD = re.compile(
    r"^(?:\s*(?:[-*]|>)\s+)?\*\*(?P<label>[A-Z]:\s+[^*]+?)\.?\*\*(?P<rest>.*)$"
)
CELL = "|"

type Texts = tuple[str, ...]


class Recommended(Frozen, frozen=True, kw_only=True):
    """The option the document recommends, by its label as the question writes it, and its
    reason in one line."""

    label: str
    why: str


def labelled(cell: str) -> str | None:
    """The label of a cell of the table's head, its bold left out and cut where the Inbox cuts a
    choice, or None when it is none."""
    bare = cell.strip().strip("*")
    words = choice_of(" ".join(bare.split())).label.rstrip(".")
    if LABEL.fullmatch(words) is None:
        return None
    return words


def heads(rows: list[str]) -> tuple[str, ...]:
    """The labels of the first row of the table of `rows`, the part's lines that open with
    `|`."""
    if not rows:
        return ()
    cells = rows[0].strip().strip(CELL).split(CELL)
    return tuple(label for label in map(labelled, cells) if label)


def bold_labels(lines: Iterable[str]) -> tuple[str, ...]:
    """The bold labels that open the lines of a list of `lines`."""
    found = (BOLD.match(line) for line in lines)
    named = (labelled(each["label"]) for each in found if each)
    return tuple(label for label in named if label)


def options_of(lines: tuple[str, ...]) -> tuple[str, ...]:
    """The labels of the options of the part "The options", its lines `lines`, each letter once,
    in their order; none when it names none."""
    rows = [line for line in lines if line.strip().startswith(CELL)]
    labels = heads(rows) or bold_labels(lines)
    letters: dict[str, str] = {}
    for label in labels:
        letters.setdefault(label[0], label)
    return tuple(letters.values())


def recommended(lines: Texts, options: Texts) -> Recommended | None:
    """The option of `options` that the part "The recommendation", its lines `lines`, names
    first in bold, and the reason after it; None when it names none of them."""
    matches = filter(None, map(BOLD.match, lines))
    found = next(matches, None)
    if found is None:
        return None
    letter = found["label"][0]
    label = next((one for one in options if one[0] == letter), None)
    if label is None:
        return None
    return Recommended(label=label, why=" ".join(found["rest"].split()))
