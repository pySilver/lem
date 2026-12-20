"""The forge's merge call: the intent written first, the call pinned to the proposed tip, and
its answer written down (`main:land.merge_locked`).

The intent stays when the call ends with no answer (a lost reply raises `Unanswered`, a fault):
only what the forge shows replaces it, under the merge lock, before any new call.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app import publication
from lem.app.landing import (
    changes,
    merge_behind,
    merge_count,
    merge_reply,
    merge_text,
    pull_identity,
    reconcile,
)
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.ports import forge_facts

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.model.landing.merge_asked import Asked
    from lem.model.landing.merge_call import Merging
    from lem.records.landing import merge as facts
    from lem.records.record import Record


def answered(
    context: Context,
    record: Record,
    call: tuple[facts.MergeIntent, Asked],
    said: tuple[int, forge_facts.MergeOutcome],
) -> object:
    """Write what the forge answered the merge `call` (its intent, and the merge asked for;
    `said`: the pull request's number and the answer): the merge, with the line of who gave it
    its word in the pull request's text (`merge_text.merged_shown`), the queue that took it,
    GitHub's refusal of a head behind its base, or GitHub's refusal."""
    intent, asked = call
    number, outcome = said
    if not isinstance(outcome, forge_facts.MergeDone):
        pull_identity.checked(record, context.ports.forge.pull(number))
    if isinstance(outcome, forge_facts.MergeBehind):
        raise merge_behind.behind(context, record, (outcome, asked))
    if not isinstance(outcome, forge_facts.MergeDone):
        return reconcile.written(
            context, record, merge_reply.held(intent, outcome, context), intent.by
        )
    merged = reconcile.adopted(
        context, record, merge_reply.merged_pull(context, number, outcome)
    )
    return merge_text.merged_shown(context, merged)


def called(
    context: Context,
    record: Record,
    merging: Merging,
    say: merge_count.Say,
    *,
    asked: Asked,
) -> object:
    """Write the intent of `merging`, the call of the merge `asked` for, call the forge's merge
    pinned to its tip, which counts the approved tasks that wait right before its request
    (`merge_count.py`, said by `say` when the count fails), and write its answer. A call that
    ends with no answer raises and leaves the intent for the reconcile."""
    text = forge_facts.MergeText(
        subject=merging.subject, body=publication.masked(merging.body)
    )
    publication.check("merge message", f"{text.subject}\n{text.body}")
    intent = replace(merging.intent, at=clock.now())
    number = record.landing.pull.number if record.landing and record.landing.pull else 0
    written = context.write(
        record, lambda before: changes.landing(before, intent=intent)
    )
    outcome = context.ports.forge.merge(
        number,
        intent.tip,
        merging.method,
        text,
        at_call=partial(counted, context, intent, say),
    )
    return answered(context, written, (intent, asked), (number, outcome))


def counted(context: Context, intent: facts.MergeIntent, say: merge_count.Say) -> None:
    """Record how many approved tasks wait at this call of the forge's merge."""
    here = Here(where=context.workspace, ports=context.ports)
    merge_count.at_call(here, context.record.task.slug, intent, say)
