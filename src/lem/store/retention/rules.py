"""What an ended task keeps after `state.keep_days` with nothing new (the design's part 3,
"Retention"; `project.task_calls` and `artifacts.SMALL_RECORD` on `main`).

A task is `open` until it landed, was answered or was dropped; an ended one is `young` while
its newest moment is after the cutoff, and `old` after it. An old task keeps its small record:
`task.json`, whose journal becomes one summary entry (`fold.py`) and whose citations of the
files that go are cleared, its sessions (`sessions.jsonl`, so that Done and the token totals
still count, and Lem's acts on them, so that no duty wakes it again), its request (`task.md`;
the owner's words are the record's `ask`), its criteria (`criteria.md`) and its merge review
(`merge-review.md`), which its Artifacts page reads, its locks, and its explainer pages: each
`.html` and `explainer.json` under `explainer/`, so the board's list and the paths in a pull
request still open (the owner, 2026-12-07: "Visual explainer documents should be preserved in
tasks"). Every other file of its folder goes.

A young ended task is cut before that, one hour after its cleanup with nothing new, to its
permitted files (`model/retention/permitted.py`, which `app/retention/` applies): a longer list
than this small record, which keeps the reports, the reviews and the failed check logs a later
step reads. The two cuts stack: the fold of an old task removes what the first cut kept and the
small record does not.

`task.json` keeps the approved criteria (their size and its reason, the parsed criteria, their
chart and digest, and the approvals) and each criterion change recorded after an approval, so
that the criteria the board shows and the contract's mark (`model/criteria/contract.py`) are the
same before and after the fold.
"""

from functools import partial
from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.records.criteria import Criteria
from lem.records.decisions import CriterionChanged
from lem.records.journal.task import Summary

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.landing.record import Landing
    from lem.records.record import Record

type Call = Literal["open", "young", "old"]

ENDED = frozenset(("landed", "answered", "dropped"))
KEPT = frozenset(
    (
        "task.json",
        "sessions.jsonl",
        "session-acts.jsonl",
        "task.md",
        "criteria.md",
        "merge-review.md",
    )
)
LOCKS = ".lock"
EXPLAINERS = "explainer/"
EXPLAINER_KEPT = (".html", "/explainer.json")


def kept(name: str) -> bool:
    """Whether a file of the task's folder, by its path inside it, is of the small record."""
    if name.startswith(EXPLAINERS):
        return name.endswith(EXPLAINER_KEPT)
    return name in KEPT or (name.endswith(LOCKS) and "/" not in name)


def newest(record: Record) -> datetime:
    """The task's newest moment: its last change of status, and its journal's newest entry,
    whose summary counts by the newest moment it folded."""
    moments = [
        entry.last if isinstance(entry, Summary) else entry.at
        for entry in record.journal
    ]
    return max((record.task.since, *moments))


def call_of(record: Record, cutoff: datetime) -> Call:
    """What retention does with the task: nothing while it is open or young."""
    if record.task.status not in ENDED:
        return "open"
    return "old" if newest(record) <= cutoff else "young"


def folded_already(record: Record) -> bool:
    """Whether the journal is its one summary and nothing newer."""
    journal = record.journal
    return len(journal) == 1 and isinstance(journal[0], Summary)


def folded_into(record: Record, *, summary: Summary) -> Record:
    """The record with its journal as the one summary, and no citation of a file that goes."""
    return cleared(replace(record, journal=(summary,)))


def cleared(record: Record) -> Record:
    """The record with no citation of a file that goes: the landing's evidence, the
    decisions but each criterion change (the merge commit's text lists them), the criteria's
    reads, grilling, red runs and changes but the approved criteria, and the investigation's
    report."""
    task = record.task
    found = task.investigation
    investigation = replace(found, report=None) if found else None
    task = replace(
        task,
        criteria=approved(task.criteria),
        decisions=tuple(
            one for one in task.decisions if isinstance(one, CriterionChanged)
        ),
        investigation=investigation,
    )
    landing = cleared_landing(record.landing) if record.landing else None
    return replace(record, task=task, landing=landing)


def approved(criteria: Criteria) -> Criteria:
    """The criteria as the contract holds them: the size and its reason, the parsed criteria,
    their chart and digest, and the approvals."""
    return Criteria(
        size=criteria.size,
        why=criteria.why,
        criteria=criteria.criteria,
        how=criteria.how,
        digest=criteria.digest,
        approvals=criteria.approvals,
    )


def cleared_landing(landing: Landing) -> Landing:
    """The landing with only what cites no file of the task's folder."""
    proposed = landing.proposed
    if proposed is not None:
        proposed = replace(
            proposed, notes_path=None, text=None, text_waits=None, details=None
        )
    polished = landing.polished
    if polished is not None:
        polished = replace(polished, filed=(), report=None)
    unnamed = partial(replace, brief=None, review=None)
    reads = tuple(map(unnamed, landing.reads))
    return replace(
        landing,
        proposed=proposed,
        polished=polished,
        reads=reads,
        checked=None,
        reviews=(),
        archived=(),
        filed=(),
        resolution=None,
        jev=(),
    )
