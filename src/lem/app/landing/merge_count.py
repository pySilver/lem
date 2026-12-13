"""The approved tasks that wait when a merge calls the forge, at each call, wherever the word to
merge came from: the board server's merge, or the owner's in a session or by his Inbox reply
(`merge_called.called` counts each call once). The forge's look is the board server's last one
(`forge.json`, `app/owner/forge.py`): a conflict it saw takes a task out of the line.
"""

import sys
from typing import TYPE_CHECKING

from lem.app.landing import merge_line
from lem.app.owner import forge, merge_look
from lem.kernel import errors
from lem.model.landing import merge_front, phases
from lem.records.holds import Parked, ReleaseHold
from lem.store import survey

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.sessions.here import Here
    from lem.records.landing import merge
    from lem.records.record import Record


type Records = tuple[Record, ...]
type Say = Callable[[str], None]


def eligible(record: Record, look: forge.Look, basis: merge_look.MergeBasis) -> bool:
    """Whether an authority (the owner's approval, or the merge agent's read that says merge)
    is still in the merge line."""
    if (
        isinstance(record.task.hold, Parked | ReleaseHold)
        or phases.settled(record) is not None
    ):
        return False
    if merge_front.waits(record, land=basis.land):
        return True
    approved = merge_look.server_merges(record, basis)
    return approved and not forge.conflicts(look, record)


def waited(
    here: Here, slug: str, intent: merge.MergeIntent, say: Say
) -> merge_line.Waited:
    """The count and names of the other approved tasks at this call; `unread` names each
    record that did not read, and `forge.json` when the server's look at the forge is missing
    or damaged, since a conflict it would show cannot take a task out of the count then."""
    records, unread = survey.records(here.where.state)
    for warning in survey.warnings(here.where.state, unread):
        say(warning)
    look = forge.read(here.where.state)
    behind = behind_at(here, slug, records, look)
    return merge_line.Waited(
        at=intent.at,
        task=slug,
        tip=intent.tip,
        by=intent.by,
        waiting=len(behind),
        behind=behind,
        unread=(*unread, *missing(look)),
    )


def missing(look: forge.Look) -> tuple[str, ...]:
    """`forge.json` when the server's look at the forge is missing or did not read."""
    return (forge.LOOK,) if look.looked is None else ()


def behind_at(
    here: Here, slug: str, records: Records, look: forge.Look
) -> tuple[str, ...]:
    """The approved tasks besides the one at the forge."""
    bases = merge_look.bases_of(here, records)
    return tuple(
        one.task.slug
        for one in records
        if one.task.slug != slug and eligible(one, look, bases.for_task(one))
    )


def at_call(here: Here, slug: str, intent: merge.MergeIntent, say: Say) -> None:
    """Record the current line while the landing still holds both merge locks; a count that
    cannot be recorded is said, and the merge goes on."""
    try:
        merge_line.noted(here.where.state, waited(here, slug, intent, say))
    except (OSError, errors.Refusal, errors.Fault) as error:
        say(f"the merge count for {slug} could not be recorded: {error}")


def on_stderr(line: str) -> None:
    """Say `line` to the owner on standard error, beside the command's JSON."""
    sys.stderr.write(f"{line}\n")
