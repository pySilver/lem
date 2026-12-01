"""Attach the task's plan, show the criteria or the breaker's document that waits for the owner
above its question, and add the task's board link: the Criteria tab for the criteria."""

from typing import TYPE_CHECKING

from lem.addons.inbox import criteria, merges, payload, stops
from lem.app.tasks import lineage, plans

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Entry, Wait
    from lem.addons.inbox.source import RowFacts
    from lem.app.sessions.here import Here

CRITERIA = "criteria"


def prepare(
    called: Here,
    link: str,
    facts: tuple[RowFacts, ...],
    wait: Wait,
) -> Entry:
    """Find the task's row and any plan it attaches."""
    found = next(fact for fact in facts if fact.row.key == wait.key)
    written = payload.Material(
        plan=plan(called, found) if wait.kind == "plan" else None,
        breaker=document(called, found)
        if wait.kind == "breaker" and wait.session
        else None,
        review=review(called, found) if wait.kind == "merge" and wait.session else None,
        criteria=criteria_of(called, found)
        if wait.kind == CRITERIA and wait.session
        else None,
    )
    target = f"{link.rstrip('/')}/tasks/{wait.task}"
    if wait.kind == CRITERIA:
        target = f"{target}/{CRITERIA}"
    return payload.message(wait, found, str(called.where.checkout), target, written)


def plan(called: Here, found: RowFacts) -> str | None:
    """The plan path is relative to the task's worktree, or the checkout."""
    workspace = called.where
    record = found.look.record
    named = plans.found(workspace, record, lineage.lineage(workspace.state, record))
    cwd = called.worktree(found.row.task) or workspace.checkout
    return str(cwd / named) if named else None


def document(called: Here, found: RowFacts) -> str | None:
    """Read the held breaker's document inside the task folder, if it reads."""
    breaker = stops.current(found)
    if breaker is None:
        return None
    try:
        return read_document(called.folder(found.row.task), breaker.document)
    except OSError, UnicodeError:
        return None


def criteria_of(called: Here, found: RowFacts) -> criteria.Shown | None:
    """The criteria that wait for his yes, as `criteria.md` in the task's folder has them;
    None when it does not read."""
    folder = called.folder(found.row.task)
    try:
        text = read_document(folder, criteria.NAME)
    except OSError, UnicodeError:
        return None
    return criteria.shown(text, str(folder / criteria.NAME)) if text else None


def review(called: Here, found: RowFacts) -> str | None:
    """The first lines of the merge agent's review that calls the owner, up to its first blank
    line: its verdict and what it found; None when the read names no review file or it does
    not read."""
    read = merges.review_of(found)
    if read is None or read.review is None:
        return None
    try:
        text = read_document(called.folder(found.row.task), read.review)
    except OSError, UnicodeError:
        return None
    return text.split("\n\n", 1)[0].strip() if text else None


def read_document(folder: Path, name: str) -> str | None:
    """Use only a document in the task's folder."""
    root = folder.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        return None
    return path.read_text(encoding="utf-8").strip() or None
