"""What `propose` reads besides the record and the world: facts of the branch that only git
shows, and the notes the agent wrote. `app/landing/propose.py` gathers them; the rules of
`propose`, green and the pull request's text read them."""

from typing import TYPE_CHECKING

from lem.model.landing.items import BacklogItem
from lem.model.landing.propose_runs import Runs
from lem.model.landing.repair_list import Repair
from lem.records.base import Frozen
from lem.records.landing.explainer import Page

if TYPE_CHECKING:
    from lem.records.record import Record

# The backlog folder, relative to the root of the repository: its one place.
BACKLOG = "docs/backlog"


class Filing(Frozen, frozen=True, kw_only=True):
    """An item the branch adds to the backlog folder: its path, its title (the first line
    after its head) and its `worth` as the tip's file says them; for an item another open
    task's branch adds, as the tip of that branch says them, and that task."""

    path: str
    title: str | None = None
    worth: str | None = None
    task: str | None = None


class Settings(Frozen, frozen=True, kw_only=True):
    """Lem's own settings files as the branch changes them: the team's file at the branch's
    merge base and at its tip (None where it is not), and whether one machine's own file is
    tracked at each."""

    before: str | None = None
    after: str | None = None
    local: tuple[bool, bool] = (False, False)


class FileDiff(Frozen, frozen=True, kw_only=True):
    """One file of a criterion's test that the base broke, and its diff from the base the
    request lands on to its tip (`git diff BASE...TIP -- PATH`, `model/landing/repaired.py`):
    empty when the tip holds the file as that base does."""

    path: str
    diff: str = ""


class Facts(Frozen, frozen=True, kw_only=True):
    """One proposal's view of the branch against its merge base. Keep edits of Lem's settings and
    backlog items with the facts of the change, and repair lists with their commits in order so
    the pull request can name each repair (`model/landing/repair_list.py`).
    """

    changed: tuple[str, ...] = ()
    settings: Settings = Settings()
    added: tuple[Filing, ...] = ()
    under: tuple[BacklogItem, ...] = ()
    in_tip: frozenset[str] = frozenset()
    elsewhere: frozenset[str] = frozenset()
    heads: tuple[Filing, ...] = ()
    heads_elsewhere: tuple[Filing, ...] = ()
    notes: str = ""
    parts: tuple[str, ...] = ()
    runs: Runs = Runs()
    events: tuple[tuple[int, str], ...] = ()
    approved_onto: bool = False
    explainers: tuple[str, ...] = ()
    part: str = ""
    repaired: tuple[FileDiff, ...] = ()
    merge_page: Page | None = None
    repairs: tuple[Repair, ...] = ()


def small(record: Record) -> bool:
    """Whether the task is on the fast track: its criteria's size, else its shape's track."""
    size = record.task.criteria.size
    if size is not None:
        return size == "small"
    shape = record.task.shape
    return shape is not None and shape.track == "small"
