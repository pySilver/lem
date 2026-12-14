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
    """The facts of one proposal: the paths the branch changes against its merge base with
    the base, Lem's settings as it changes them, the items it adds to the backlog, which of
    the paths `propose` asked about the tip holds, the items other open tasks' branches add,
    each keyed `SLUG:PATH` (`elsewhere`), the head of each of the tip's that is an item, the
    head of each item another open task's branch adds, with that task (`heads_elsewhere`), the
    notes, a feature's parts, each a line, where the checks ran as the text is written
    (`propose_runs.Runs`), and the text of each pick by time's event document by the pick's
    number, "" when its file is not there (`events`); and whether git's merge of the tip the
    owner approved, proposed before, onto origin's base as it is now is the tree of the tip
    now, which holds that base (`approved_onto`, `carry.proposed_carries`), False where it was
    not asked; and the name inside the task's `explainer/` folder of each explainer page the
    text names (`explainers`, `app/landing/pr_explainers.py`); for a part of a feature, the
    line that names the feature, the part's place and the other parts (`part`,
    `app/landing/pr_feature.py`); each file of a criterion's test that the base broke, with
    its diff from the base the request lands on (`repaired`, `app/landing/pr_repaired.py`); and
    the page record of the merge page of the tip (`merge_page`, None while none is there), whose
    keys say whether the page stood through a clean rebase or why a new one came, or which
    parts a builder made again after a repair of a conflict (`app/landing/pr_page.py`); and each
    block of a repair's list in the messages of the branch's commits, oldest first, with its
    commit (`repairs`, `model/landing/repair_list.py`, `app/landing/pr_repair_lists.py`). The
    items under the bar carry their text and any reason."""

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
