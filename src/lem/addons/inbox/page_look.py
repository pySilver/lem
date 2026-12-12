"""The owner's look at a merge page, written at the Inbox's receipt of his merge question
(criteria 3 and 4 of `docs/plans/2026-12-09-second-look-opens-with-what-changed.md`).

A merge question that a session answers, and whose message still attaches the page of its tip
(`explaining.py`), writes his look once, with the base of the proposal of that tip and a copy of
the page he got (`app/landing/explainer_looks.py`): the page of a later tip opens with what changed
since it. A note (a wait with no session), a message that went without the page
(`refused.without`), and a proposal on record of another tip write no look. The receipt of a retry
under the same key writes it too, as the Inbox gives back the first message. A pending message
whose wait changed before any receipt came is forgotten (`rules.pending`) and writes no look, so
the next page is a whole first look (decision 19 of the plan).
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import explainer_files, explainer_looks
from lem.model.landing import explainer
from lem.records.landing.explainer import Look
from lem.store import places, tasks

if TYPE_CHECKING:
    from lem.addons.inbox.records import Entry, Wait
    from lem.records.base import Moment, Sha


def looked(state: Path, entry: Entry, now: Moment) -> Path | None:
    """Write the owner's look at the page of the merge question `entry`, which the Inbox took
    `now`, in the folder of its task in the state's folder `state`, and give its path; None for
    any other message, and for a question whose tip is not the proposal's on record."""
    wait = entry.wait
    page = carried(state, entry)
    if page is None or wait.tip is None:
        return None
    base = proposed_base(state, wait.task, wait.tip)
    if base is None:
        return None
    look = Look(tip=wait.tip, base=base, at=now)
    return explainer_looks.written(places.task_folder(state, wait.task), look, page)


def carried(state: Path, entry: Entry) -> Path | None:
    """The page of the tip of the merge question `entry` that its message attaches, when a
    session answers it and the page is there; None for any other message."""
    wait, sent = entry.wait, entry.payload
    if sent is None or not asked(wait) or wait.tip is None:
        return None
    named = explainer_files.named(wait.tip, explainer.PAGE)
    page = (places.task_folder(state, wait.task) / named).resolve()
    attached = {Path(one).resolve() for one in sent.attachments}
    return page if page in attached and page.is_file() else None


def asked(wait: Wait) -> bool:
    """Whether `wait` is a merge question that a session answers, not a note."""
    return wait.kind == "merge" and bool(wait.session)


def proposed_base(state: Path, slug: str, tip: Sha) -> Sha | None:
    """The base the checks of the proposal of `tip` ran on, from the task's record; None when
    the proposal on record is of another tip, or none is."""
    landing = tasks.read(state, slug).landing
    proposed = landing.proposed if landing else None
    if proposed is None or proposed.tip != tip:
        return None
    return proposed.base
