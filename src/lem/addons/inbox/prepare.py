"""Attach the task's plan, or to a merge the merge agent's review, the event document of each
pick by time that its question names (`merges.documents`) and the explainer page
(`explaining.py`), each named in one line above the question, and show the pictures of the task's
`media/` folder in a merge's text, its Before and After pairs inside the question; show the
breaker's document that waits for the owner around its question, and the lead's summary around the
plan's (`plan-summary.md`, which `lem task plan-waits` checked and copied), whose digest the saved
entry's wait names as the message carried it, so that a file that changed after the look read it
makes the next look replace the message (`summary.identity`); open the message of a breaker or a
plan with the "Explainer:" line of the page its stop accepted, and attach that page
(`stop_page.py`); attach to the review's stop the diff of the commit its round reviewed
(`stop_parts.diff`); and add the task's board link, with no link while the board's door is
closed. A merge with no live session gets the same parts around its note, as the board server
sends it either way. A part that does not go has its `Missing:` line with why (`shown.py`). The
criteria that wait for his yes are the session's ask (`lem ask put --criteria`), not a message of
the server's (`source.shaped`). A merge on a second look opens with the line that says its page
opens with what changed since his last look (`second_look.py`)."""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import (
    documents,
    explaining,
    merges,
    payload,
    shown,
    stop_page,
    stops,
    summary,
)
from lem.addons.inbox.second_look import opening_of
from lem.addons.inbox.stop_parts import diff as stopped_diff
from lem.addons.inbox.stop_parts import report as stopped_report
from lem.app.tasks import lineage, plans

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.parts import Attached
    from lem.addons.inbox.records import Entry, Wait
    from lem.addons.inbox.source import RowFacts
    from lem.app.sessions.here import Here


def prepare(
    called: Here,
    link: str | None,
    facts: tuple[RowFacts, ...],
    wait: Wait,
) -> Entry:
    """Find the task's row and any plan it attaches; `link` is the workspace on the board's
    tailnet address, None while the door is closed."""
    found = next(fact for fact in facts if fact.row.key == wait.key)
    written = stop_page.with_page(
        called, found, wait, link, material(called, found, wait)
    )
    carried = wait
    if wait.kind == "plan":
        named = summary.identity(written.summary)
        carried = msgspec.structs.replace(wait, summary_digest=named)
    target = link and f"{link.rstrip('/')}/tasks/{wait.task}"
    return payload.message(carried, found, str(called.where.checkout), target, written)


def material(called: Here, found: RowFacts, wait: Wait) -> payload.Material:
    """What the message of `wait` shows and attaches: of a merge, its files, pictures and
    explainer page; of a plan, the plan and the lead's summary of it; of the breaker, its
    document. The question of what to repair, of the kind `merge`, carries none of a merge's
    parts (`merges.repairs`)."""
    if wait.kind == "merge" and not merges.repairs(found):
        return merged(called, found)
    planned = wait.kind == "plan"
    folder = called.folder(found.row.task)
    return payload.Material(
        plan=plan(called, found) if planned else None,
        summary=documents.summary_of(folder) if planned else None,
        breaker=document(called, found)
        if wait.kind == "breaker" and wait.session
        else None,
        stop_report=stopped_report(folder, found),
        stop_diff=stopped_diff(folder, found),
    )


def merged(called: Here, found: RowFacts) -> payload.Material:
    """A merge's files, its explainer page or the line that says why it is missing, the
    pictures of its `media/` folder, and the lines that open its message on a second look
    (`second_look.py`)."""
    folder = called.folder(found.row.task)
    page, missing = explaining.part(folder, found, explaining.skill_of(called))
    return payload.Material(
        files=(*files_of(folder, found), *filter(None, (page,))),
        missing=tuple(filter(None, (missing,))),
        pictures=shown.pictures(folder),
        opening=opening_of(folder, found, page),
    )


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
    text = documents.read(called.folder(found.row.task), breaker.document)
    return (text or "").strip() or None


def files_of(folder: Path, found: RowFacts) -> tuple[Attached, ...]:
    """The documents of a merge (`merges.documents`), each with what it is, checked as the
    Inbox checks an attachment in the task's folder `folder`."""
    return tuple(
        shown.attached(folder, what, name) for what, name in merges.documents(found)
    )
