"""The criteria's ask written before its send (`docs/plans/2026-12-04-questions-on-plannotator.md`,
"The criteria answer"): drafted from the task's `criteria.md` (`criteria_draft.py`), stored once as
`ask/ID/question.md` with the copy of the criteria beside it, bound to the wait that stands, and
kept in the record, where each older criteria's ask that still waits is withdrawn in the same
write.

Its place is read in that write, from the record it changes (`model/asks/placed.py`,
`criteria_kept`): in a talk it waits in the session and attaches nothing, and otherwise it goes to
the Inbox with the copy attached. The check of a task that runs without the owner runs again
there (`criteria_put.asked_of_him`): it refuses the ask in the write, and nothing
of it goes on record but its stored file. The standard track's page carries the explainer the
session names, whose line its stored file holds under its title, and which an ask of the Inbox
attaches (`explained.py`); a write that refuses it for its explainer leaves no stored file. When
the owner approved a version of the mockup, the ask keeps its name (`Ask.mockup`), which its page
opens after the explainer and an ask of the Inbox attaches beside it
(`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, task 3)."""

from dataclasses import dataclass
from functools import partial
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import (
    criteria_draft,
    explained,
    explainer_checks,
    placing,
    stored,
    taking,
)
from lem.app.decisions.writing import updated
from lem.kernel import clock, files
from lem.model.asks import criteria_text, made, reading

if TYPE_CHECKING:
    from lem.app.criteria.where import Here
    from lem.model.asks.criteria_cards import Cards
    from lem.records.asks import Ask
    from lem.records.record import Record


@dataclass(frozen=True, kw_only=True, slots=True)
class Given:
    """What the session gives beside the criteria: the file of its cards, the explainer page of
    the standard track's set, and the version of the mockup the owner approved, none when he
    tried none."""

    cards: Path | None = None
    explainer: explained.Named = explained.NONE
    mockup: str | None = None


# A call that gives no cards and names no explainer.
NOTHING = Given()


def copy_of(ask: Ask) -> str:
    """The path of the copy of the criteria in the ask's folder."""
    return str(PurePosixPath(ask.path).with_name(criteria_draft.COPY))


def stored_ask(
    here: Here, record: Record, draft: criteria_draft.Drafted, named: explained.Named
) -> tuple[Ask, str]:
    """The task's next ask of the draft, with the explainer `named` names, its file with the
    explainer's line under its title and the copy stored once; and its digest."""
    number = len(record.task.asks) + 1
    parsed = reading.read(draft.markdown, str(here.sheet))
    ask = explained.on(
        made.made(here.slug, number, parsed, draft.kind, clock.now()), named
    )
    shown = explained.shown(draft.markdown, record, here.folder, named)
    digested = stored.stored(shown, here.sheet, here.folder, ask)
    files.write_whole(here.folder / copy_of(ask), draft.copy.encode())
    return ask, digested


def written(
    here: Here,
    record: Record,
    raw: bytes,
    cards: Cards | None = None,
    given: Given = NOTHING,
) -> Ask:
    """The criteria's ask on record with its stored file and its copy, in its place, before
    any send; the session's checked cards `cards` after the criteria, and the explainer and
    the approved version of the mockup that `given` names."""
    draft = criteria_draft.drafted(here, record, raw, cards)
    wait = criteria_text.wait_of(record.task, draft.shown)
    ask, digested = stored_ask(here, record, draft, given.explainer)
    bound = made.bound(ask, digested, replaces=None, criteria=wait)
    return kept_in_place(here, replace(bound, mockup=given.mockup))


def kept_in_place(here: Here, ask: Ask) -> Ask:
    """The criteria's ask `ask` as its write kept it in its place."""
    change = partial(
        placing.criteria_placing,
        ask=ask,
        copy=copy_of(ask),
        found=explained.found(here.folder, ask.explainer),
    )
    with explainer_checks.kept_or_removed(here.folder, ask):
        saved = updated(here.workspace.state, here.slug, change)
    return taking.found(saved, ask.id)
