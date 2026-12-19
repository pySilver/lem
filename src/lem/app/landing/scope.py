"""`lem land scope SLUG --round N --why REASON`: the end of review round N as out of scope,
under the task's step lock (`model/landing/scope_end.py`).

The session runs it when the fix builder of the round replies that it made no edit, since the
fix of one of the round's must-fix would change an approved criterion, bring a new risk that
needs the owner's consent, or take a step that cannot be undone. The request then goes on to
`propose`, not green, with that reason, and the merge agent's call names it.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import say
from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.envelope import Envelope, Next
from lem.model.landing import phases, scope_end
from lem.records.landing.record import Landing
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

# The step's name on the task's step lock, which names its command.
STEP = "land scope"


def checked(record: Record, number: int) -> None:
    """Refused when the task of `record` is not in its landing, or round `number` cannot end
    as out of scope (`scope_end.refused`)."""
    early = phases.settled(record)
    if early is not None:
        raise say.not_due(record.task.slug, "scope", early)
    refusal = scope_end.refused(record, number)
    if refusal is not None:
        raise refusal


def run(folder: Path, slug: str, number: int, why: str) -> Envelope:
    """End round `number` of the task `slug` as out of scope for the reason `why`; refused
    when the task is not in its landing or the round cannot end so."""
    state = places.workspace(folder).state
    tasks.read(state, slug)
    now = clock.now()
    with steps.step(state, slug, STEP, now):
        record = release.checked(state, slug)
        checked(record, number)
        updated = tasks.update(
            state,
            slug,
            lambda current: scope_end.ended(current, number, why, now),
            record.revision,
        )
    made = (updated.landing or Landing()).scope_ends[-1]
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(made)),
        following=Next(
            act="run",
            command=f"lem land next {slug}",
            why=(
                f"round {number} goes to the owner, not green: its fix needs him ({why}); "
                "no further round reads it"
            ),
        ),
    )
