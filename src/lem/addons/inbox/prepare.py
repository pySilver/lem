"""Attach the task's plan, or to a merge the merge agent's review and the document of each pick
by time, each named in one line above the question; show the criteria or the breaker's document
that waits for the owner above its question, the criteria as their own Markdown with their
grilling after them and their copy attached (`criteria.py`); and add the task's board link: the
Criteria tab for the criteria, and no link while the board's door is closed."""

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
    link: str | None,
    facts: tuple[RowFacts, ...],
    wait: Wait,
) -> Entry:
    """Find the task's row and any plan it attaches; `link` is the workspace on the board's
    tailnet address, None while the door is closed."""
    found = next(fact for fact in facts if fact.row.key == wait.key)
    merge = wait.kind == "merge" and bool(wait.session)
    shown = criteria_of(called, found, wait)
    written = payload.Material(
        plan=plan(called, found) if wait.kind == "plan" else None,
        breaker=document(called, found)
        if wait.kind == "breaker" and wait.session
        else None,
        files=files_of(called, found) if merge else (),
        criteria=shown.text,
        copy=shown.copy,
        grilled=shown.grilled,
    )
    target = link and f"{link.rstrip('/')}/tasks/{wait.task}"
    if target and wait.kind == CRITERIA:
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
    """Read the held breaker's document inside the task folder, if it reads and is not
    empty."""
    breaker = stops.current(found)
    if breaker is None:
        return None
    text = read_document(called.folder(found.row.task), breaker.document)
    return (text or "").strip() or None


def criteria_of(called: Here, found: RowFacts, wait: Wait) -> criteria.Shown:
    """The criteria that wait for his yes, as `criteria.md` in the task's folder has them, from
    one read with no strip, so that the message and the copy take the same lines, a blank first
    line too, with their grilling; nothing for another wait, or one no session answers."""
    if wait.kind != CRITERIA or not wait.session:
        return criteria.Shown()
    folder = called.folder(wait.task)
    text = read_document(folder, criteria.NAME)
    return criteria.shown(text, folder, found.look.record.task)


def files_of(called: Here, found: RowFacts) -> tuple[tuple[str, str], ...]:
    """The documents of a merge (`merges.documents`), each with what it is: its path when it is
    a file of the task's folder, else its name alone, which the message says is missing."""
    folder = called.folder(found.row.task)
    named = []
    for what, name in merges.documents(found):
        path = inside(folder, name)
        named.append((what, name if path is None else str(path)))
    return tuple(named)


def inside(folder: Path, name: str) -> Path | None:
    """The file `name` of the task's folder, when it is there and inside it."""
    root = folder.resolve()
    path = (root / name).resolve()
    return path if path.is_relative_to(root) and path.is_file() else None


def read_document(folder: Path, name: str) -> str | None:
    """A document in the task's folder as it is, or None when it is outside it or does not
    read."""
    root = folder.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        return None
    try:
        return path.read_text(encoding="utf-8")
    except OSError, UnicodeError:
        return None
