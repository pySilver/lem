"""`lem ask close SLUG ID --why WHY`: an ask whose wait left another way (the task was dropped, a
breaker replaced the question) withdrawn, with no answer of the owner
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One question, one record").

Each question that still waits is marked withdrawn, in the same write as the withdrawal of those
questions in the Inbox, with `No longer asked: WHY` as its message, and the stop of each page of
the ask that runs; then those run. An ask of the Inbox that the Inbox has not taken yet keeps the
withdrawal's words until its receipt, which puts it due (`model/asks/held.py`); a line or the
criteria of a talk, which nothing sends, owe no withdrawal, and a talk's page in the Inbox
(`Ask.at_mac`) owes it as any ask of the Inbox. A session at its start closes
no ask before it read his replies with `lem ask show`.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import taking
from lem.app.asks.took_out import Took
from lem.app.tasks import release
from lem.kernel import clock
from lem.model.asks import answering, owed
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Ask


class Closed(Frozen, frozen=True, kw_only=True):
    """The ask closed: the task, the ask, and the questions it withdrew."""

    task: str
    ask: str
    withdrawn: tuple[str, ...]


def closing(why: str, ask: Ask) -> answering.Applied:
    """The ask with each question that waits withdrawn, for the reason `why`."""
    done = owed.settled(
        ask, "withdrawn", (f"No longer asked: {why}", "withdrawn"), clock.now()
    )
    changed = answering.recorded_of(ask, done)
    return answering.Applied(ask=done, recorded=changed)


def close(
    folder: Path, slug: str, asked: tuple[str, str], plannotator: Plannotator
) -> Closed:
    """Withdraw the ask `asked` names, for the reason it gives."""
    ask_id, why = asked
    state = places.workspace(folder).state
    release.checked(state, slug)
    reason = " ".join(why.split())
    done = taking.wrote(state, slug, ask_id, partial(closing, reason))
    taking.settled(state, slug, plannotator, Took(task=slug))
    return Closed(
        task=slug, ask=ask_id, withdrawn=tuple(one.question for one in done.recorded)
    )
