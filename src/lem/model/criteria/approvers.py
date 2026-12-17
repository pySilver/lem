"""Who may approve a task's criteria, and when (`criteria.approve_held` on `main`).

The owner's own yes is always allowed and always makes a new number, but not while his No to
the wait that stands is on record. Lem's approval in his name (the fast track) and the lead's
after a clear read (the standard track from a complete request) are only a task's first
contract. An approval without him (`alone`) is for a night's task by its own rule (`by_night`), or
for any other task that runs without him by the rule of `alone_approval.py`: one the key `--auto`
opened, or one that went alone by his word on Lem 0.4.26; it is never his yes.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import alone_approval, clear, digest, waits
from lem.model.owner import alone

if TYPE_CHECKING:
    from lem.model.criteria.read import Sheet
    from lem.records.approvals import Approval
    from lem.records.task import Task

APPROVED = "approved"
CHANGES = "a criterion changes through its record: lem decisions criterion SLUG ..."


def no_on_record(task: Task, by: str) -> Refusal | None:
    """His No to the wait that stands refuses his yes (`by` `owner`), and an approval without
    him on the night's path: the first answer counts, and the No changes the criteria first. Any
    other task that runs without him is approved over it (criterion 2 of
    `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`)."""
    owner = by == "owner"
    night = by == "alone" and alone.night_path(task)
    said = waits.said_no(task)
    if said is None or not (owner or night):
        return None
    note = f", with the words {said.note!r}" if said.note else ""
    then = "his yes to that text approves it" if owner else "--alone approves that text"
    return Refusal(
        "said-no",
        f"the owner said No to the criteria of this wait ({said.source}, at {said.at}"
        f"{note}), and the first answer counts: nothing was approved",
        f"check each source in board_answer.recover of lem task show {task.slug} first. "
        f'lem criteria change {task.slug} --file FILE --words "HIS NOTE" writes the changed '
        f"text and a new wait, or lem criteria change {task.slug} --unchanged a new wait "
        f"of the same text; then {then}",
    )


def first_contract(task: Task, by: str) -> Refusal | None:
    """An automatic approval, Lem's or a read's, is only the task's first contract."""
    approvals = task.criteria.approvals
    if not approvals:
        return None
    kept = approvals[-1]
    return Refusal(
        APPROVED,
        f"{task.slug} has approval {kept.number} of its criteria already (by {kept.by}): "
        f"an approval by {by} is only the first contract",
        f"{CHANGES}; the track changes only by the owner's own approval, lem criteria "
        f"approve {task.slug} --file FILE",
    )


def by_lem(task: Task, sheet: Sheet, other: str | None) -> Refusal | None:
    """Lem approves the fast track's one criterion in his name only when the request is his
    own sentence, in a night's task too, and never in any other task that runs without him: its
    criterion takes the personas' read and an approval without him."""
    if sheet.size != "small":
        return Refusal(
            "not-small",
            f"--small approves the one criterion of a fast-track task, and these criteria "
            f"say Size: {sheet.size}",
            "the standard track waits for the owner's own yes",
        )
    rule = alone.alone(task)
    night = alone.night_path(task)
    if not night and rule.alone:
        return alone_approval.in_his_name(task)
    if other is None:
        return first_contract(task, "lem")
    if not night:
        return alone_approval.not_alone(task, other)
    return Refusal(
        "not-his",
        f"{task.slug} is not the owner's own request ({other}), so Lem does not approve its "
        "criterion in his name",
        f"lem criteria approve {task.slug} --file FILE --alone approves it without him in a "
        "night's task, and its pull request is not green for it",
    )


def grew(kept: Approval, sheet: Sheet) -> bool:
    """Whether a fast-track task approved without him grew into a full change, which needs that
    track's approval: in a night's task, or in any other task that runs without him."""
    return kept.by == "alone" and kept.size == "small" and sheet.size == "full"


def by_alone(task: Task, sheet: Sheet, other: str | None) -> Refusal | None:
    """An approval without him: a night's task on its own path, or a task off it that runs
    without him (`alone_approval.py`). A night's task of Lem 0.4.26 after his first word on it,
    "with me" or "go alone", is off the night's path."""
    if not alone.night_path(task):
        rule = alone.alone(task)
        approvals = task.criteria.approvals
        grown = bool(approvals) and grew(approvals[-1], sheet)
        return alone_approval.of_the_day(task, sheet, other, rule, grown=grown)
    return by_night(task, sheet, other)


def by_night(task: Task, sheet: Sheet, other: str | None) -> Refusal | None:
    """An approval without him in a night's task: never over his own approval or a read's,
    and for a fast track only of a request that is not his."""
    if sheet.size == "small" and other is None:
        return Refusal(
            "his-request",
            "the criteria say Size: small, and the request is the owner's own",
            f"lem criteria approve {task.slug} --small approves it in his name, in a night's "
            "task too",
        )
    approvals = task.criteria.approvals
    kept = approvals[-1] if approvals else None
    if kept is None or kept.by == "lem" or grew(kept, sheet):
        return None
    return Refusal(
        APPROVED,
        f"{task.slug} has approval {kept.number} of its criteria already (by {kept.by})",
        CHANGES,
    )


def by_read(task: Task, sheet: Sheet) -> Refusal | None:
    """The lead's freeze after a clear read: only the task's first contract, of the criteria
    the newest read read (`clear.py`)."""
    marked = digest.of_texts(sheet.size, sheet.criteria)
    return first_contract(task, "read") or clear.clear(task, marked)
