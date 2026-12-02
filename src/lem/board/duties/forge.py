"""A duty of the board server: the look at the forge, and the bookkeeping of each pull request
the forge calls merged or closed (`serve.forge_once` on `main`).

For a pull request merged or closed on the forge the server runs what `lem land merged` runs
(`app/landing/merged.py`): a merge is written down and the task lands, a close drops it and the
branch keeps its commits. It also looks at the pull request on record of a task in a new round
(`landing`), and books only its merge on GitHub: a close or a queue there is the round's own.
Never for a task whose merge this server runs, when the look begins or when its pull request's
turn comes: the merge's own step records the landing. A bookkeeping that
fails is the board's problem and is tried again after `memory.RETRY`; one that ran is not run
again for that pull request. Each pull request is looked at for its own task: a record that
does not read keeps what the board knew of it, its last look and its problem, and stops no
other (decision 30); the workspace page names it.
"""

from typing import TYPE_CHECKING

from lem.app.landing.pull_identity import seen
from lem.app.owner import forge_open
from lem.board.duties import forge_book, forge_look
from lem.model.landing import phases, queue_evidence
from lem.store import survey, tasks

if TYPE_CHECKING:
    from lem.board.duties.context import Duty
    from lem.ports.forge_facts import Pull
    from lem.records.record import Record


def tick(duty: Duty) -> None:
    """Look at the forge when it is due, and do the bookkeeping of each pull request that
    ended there. The merges this server runs are read before the look and again at each pull
    request: a merge that ends during the look is still left to itself."""
    running = duty.kept.running()
    records, unread = survey.records(duty.state)
    numbers = forge_open.watched(records)
    forge_book.forgotten(duty, {*numbers.keys(), *unread})
    recorded(duty, records, numbers, running)
    if not numbers:
        duty.kept.problems.pop(forge_look.PROBLEM, None)
        return
    pulls = forge_look.looked(duty, numbers) if forge_look.due(duty) else None
    if pulls is None:
        return
    forge_look.written(duty, pulls, unread)
    observed(duty, pulls, running)


def recorded(
    duty: Duty,
    records: tuple[Record, ...],
    numbers: dict[str, int],
    running: frozenset[str],
) -> None:
    """Finish a merge the record already knows about, without waiting for the next poll."""
    for record in records:
        slug = record.task.slug
        due = phases.settled(record)
        if slug in numbers and due is not None and due.step == phases.MERGED:
            number = numbers.pop(slug)
            if not merging(duty, slug, running):
                forge_book.run(duty, slug, number, phases.MERGED)


def observed(duty: Duty, pulls: forge_look.Pulls, running: frozenset[str]) -> None:
    """Send a forge close, merge or confirmed dequeue to landing for bookkeeping."""
    for slug, pull in pulls.items():
        if merging(duty, slug, running):
            continue
        state = reconcile_state(duty, slug, pull)
        if state is not None:
            forge_book.run(duty, slug, pull.number, state)


def reconcile_state(duty: Duty, slug: str, pull: Pull) -> str | None:
    """The forge result to pass to the landing, if any: of a task in a new round (`landing`),
    the merge alone, which `lem land merged` takes as its due step; a close or a queue there is
    the round's own."""
    if pull.state == "merged":
        return pull.state
    record = tasks.read(duty.state, slug)
    if record.task.status == "landing":
        return None
    if pull.state != "open":
        return pull.state
    if not pull.queued and not pull.dequeued:
        return None
    landing = record.landing
    return None if landing is None else queue_evidence.action(landing, seen(pull))


def merging(duty: Duty, slug: str, running: frozenset[str]) -> bool:
    """Whether this server runs the task's merge, or ran it when the look began."""
    return slug in running or slug in duty.kept.running()
