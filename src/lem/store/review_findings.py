"""`review/findings.json` of the state folder as its readers decode it: the review's state of each
finding the judge passed, and for a finding the owner kept, the path and the title of the item
his Keep wrote (`docs/plans/2026-12-13-periodic-review-one-message.md`).

The proposals' add-on writes the file and gives a finding the kind of the run that proposed it
(`addons/proposals/review_findings.py`); the board's backlog reads it to show the items his Keep
wrote (`board/views/backlog/read.py`), and the layers let the board import no add-on. So the
fields of a finding and the read of the file are here, once, for both.
"""

from pathlib import Path
from typing import Annotated, Final, Literal

import msgspec

from lem.kernel.errors import Fault
from lem.records.base import Day, Frozen
from lem.store.reviewer_items import FROM_CHECKOUT

FOLDER = "review"
RECORD = "findings.json"
MARKDOWN = ".md"
# The state of a finding the judge passed, until the owner's pick or the judge's read closes it.
OPEN: Final = "open"
# The state of a finding the owner kept: his Keep wrote its item.
KEPT: Final = "kept"
# The state of a finding the owner dropped, by his pick in the review or on the board.
DROPPED: Final = "dropped"

type State = Literal["open", "fixed", "kept", "dropped"]
# The judge's harm: 5 when a decision of the owner or a record goes wrong, 1 when only a reader of
# the text meets it (`prompts/proposals.md`).
type Harm = Annotated[int, msgspec.Meta(ge=1, le=5)]


class Finding(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One finding: its proposal's name, its review state, the judge's harm and line of why,
    the day of each change of its state (`open` the day of its pass), the judge's reason when
    it is `fixed`, the `MESSAGE/KEY` of the owner's pick when it is `kept` or `dropped`, the
    path and the title of the item his Keep wrote, and the kept finding it came back after."""

    name: str
    state: State
    harm: Harm
    why: str
    days: dict[State, Day]
    reason: str | None = None
    pick: str | None = None
    item_path: str | None = msgspec.field(default=None, name="item")
    title: str | None = None
    again: str | None = None

    @property
    def passed_on(self) -> Day:
        """The day the judge passed it."""
        return self.days[OPEN]


class Findings(Frozen, frozen=True, kw_only=True):
    """Every finding of the state folder, in the order the verdicts wrote them."""

    findings: tuple[Finding, ...] = ()


def path_of(state: Path) -> Path:
    """The file of the findings of the state folder `state`."""
    return state / FOLDER / RECORD


def read(state: Path) -> Findings:
    """Every entry of the file as written, none when there is no file."""
    return decoded(state, Findings, Findings())


def decoded[Shape](state: Path, shape: type[Shape], empty: Shape) -> Shape:
    """The file of the state folder `state` decoded as `shape`, `empty` when there is no file;
    a file that does not decode is a fault that names it."""
    path = path_of(state)
    try:
        return msgspec.json.decode(path.read_bytes(), type=shape)
    except FileNotFoundError:
        return empty
    except msgspec.DecodeError as error:
        raise Fault(
            f"the record of the review's findings {path} does not read"
        ) from error


def kept_items(found: Findings) -> tuple[str, ...]:
    """The path from the checkout of the file of each item that a kept finding of `found`
    names, where the owner's Keep writes it (`reviewer_items.file_of`), once each, in the
    order the verdicts wrote them. A name that is no Markdown file's is left out."""
    named = (one.item_path for one in found.findings if one.state == KEPT)
    files = (Path(path).name for path in named if path)
    kept = (FROM_CHECKOUT / name for name in files if name.endswith(MARKDOWN))
    return tuple(
        dict.fromkeys(path.as_posix() for path in kept if path.name != MARKDOWN)
    )
