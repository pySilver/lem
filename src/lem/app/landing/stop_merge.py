"""The owner's answer "merge with the findings filed" to the stop after review rounds that keep
leaving a must-fix (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 5), under
the task's step lock that `lem land answer` holds (`app/landing/stop_answer.py`).

It reads the world after a fetch, passes the gates and writes and commits one item of the backlog
folder for each must-fix of the round (`app/landing/stop_files.py`), then pushes the branch with
the lease of Lem's last push, recorded before anything else (`propose_push.pushed`). Only then
does it keep his answer, with the tip it pushed and the criteria's contract mark
(`stop_answer.merged`), which ends the stop; `propose` grants his approval from it
(`model/landing/stop_grant.py`).

When a step fails, it keeps no answer, so the stop still holds, and writes the stop's hold
again with the refusal and git's words in its `why` and a new `since` (`stop_answer.held_again`),
so that the board's server sends the owner a new message in the task's thread. What it did
before the failure stays: the next answer finds each item by its defect, writes none twice, and
pushes the commit that is there. A commit hook's refusal leaves the items written and staged,
for a builder to commit in the project's form.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import frame, propose_push, stop_files
from lem.app.landing.world import gather
from lem.app.tasks import release
from lem.kernel.errors import Refusal
from lem.model.landing import stop_answer
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.wiring import Ports
    from lem.records.base import Moment
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record
    from lem.store.places import Workspace

REFUSED = (
    "nothing merged, and the stop of {0} at round {1} waits for the owner's answer: the "
    "answer merge with the findings filed was refused: {2}"
)


def pushed(context: frame.Context, number: int, proof: OwnerWord) -> Record:
    """File, commit and push the items of round `number`'s must-fix, then keep the owner's
    answer with the tip it pushed and the proof of his word (`proof`)."""
    context = stop_files.committed(context, number)
    world = context.world
    record = propose_push.pushed(context, push=world.remote != world.tip)
    # the tip of the branch after the commit of the items, which `pushed` sent
    tip = world.tip or ""
    change = partial(
        stop_answer.merged, number=number, now=world.now, tip=tip, proof=proof
    )
    return context.write(record, change)


def held_again(context: frame.Context, number: int, refusal: Refusal) -> Refusal:
    """Write the stop's hold again with the refusal of the answer, and give the refusal the
    session says: what failed and git's words, and the stop's three answers."""
    state, slug = context.workspace.state, context.record.task.slug
    record = release.checked(state, slug)
    change = partial(stop_answer.held_again, why=refusal.why, now=context.world.now)
    tasks.update(state, slug, change, record.revision)
    answers = stop_files.ANSWER.format(slug, number, "repair|merge|drop")
    return Refusal(
        refusal.code,
        REFUSED.format(slug, number, refusal.why),
        f"{refusal.fix}; then the owner answers: {answers}; {stop_files.WORD}",
    )


def answered(
    space: Workspace,
    record: Record,
    number: int,
    given: Ports | None,
    heard: tuple[Moment, OwnerWord],
) -> Record:
    """Take the owner's "merge with the findings filed" to the stop of round `number`, for the
    task of `record`, which the caller read under the task's step lock, at the moment `heard`
    names, with the proof of his word that it names, which the caller checked; `given` are the
    ports a test holds. The record with his answer, or the refusal of the step that failed."""
    now, proof = heard
    ports = given or frame.bound(space)
    world = gather(ports, space, record, now, fetch=True)
    context = frame.Context(ports=ports, workspace=space, record=record, world=world)
    try:
        return pushed(context, number, proof)
    except Refusal as refusal:
        raise held_again(context, number, refusal) from refusal
