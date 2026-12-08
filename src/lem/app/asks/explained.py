"""The explainer page an ask names (`--explainer NAME` of `lem ask put` or `lem decisions
criterion`, the name `lem task explainer` printed), in the ask's stored question and its write
(`model/asks/explaining.py`).

Its line goes under the question's title before the ask is stored, with the link of the place
the task stands in then (decision 19 of `docs/plans/2026-12-07-explainer-at-each-approval.md`),
or, for the ask of a change of a criterion, of the place his help decides (`shown_in`). The write
that places the ask checks the page, and a write it refuses leaves no stored question behind
(`explainer_checks.py`; the ask of a change of a criterion is checked before its file is stored,
`change_ask.py`), so the session puts the ask again once the page is made.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.tasks import alone_read
from lem.model.asks import explaining, place
from lem.model.task import explainer_address, explainers

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask
    from lem.records.record import Record


@dataclass(frozen=True, kw_only=True, slots=True)
class Named:
    """The explainer page an ask names, none for an ask that names none, and the board's base
    addresses its link is made of, none while no board server runs."""

    name: str | None = None
    bases: explainer_address.Bases | None = None


# An ask that names no explainer.
NONE = Named()


def on(ask: Ask, named: Named) -> Ask:
    """`ask` with the explainer `named` names."""
    return replace(ask, explainer=named.name)


def found(folder: Path, name: str | None) -> bool:
    """Whether `name` is the name of an approval's page whose file is in the task's
    `folder`."""
    if name is None or explainers.parsed(name) is None:
        return False
    return (folder / explainers.relative(name)).is_file()


def shown(text: str, record: Record, folder: Path, named: Named) -> str:
    """The ask `text` of the task `record` holds, with the line of its explainer under its title
    and the link of the place the task stands in now; as it is when it names none."""
    inbox = not place.talk(record.task, alone_read.word())
    return shown_in(text, (record.task.slug, folder), named, inbox=inbox)


def shown_in(text: str, task: tuple[str, Path], named: Named, *, inbox: bool) -> str:
    """The ask `text` of the task `task` (its slug and its folder), with the line of its
    explainer under its title and the link of the Inbox (`inbox`) or of the session; as it is
    when it names none."""
    name = named.name
    if name is None:
        return text
    slug, folder = task
    path = str(folder / explainers.relative(name))
    link = explaining.link_of(addresses_of(named, slug), inbox=inbox)
    return explaining.under_title(text, explaining.line_of(name, path, link))


def addresses_of(named: Named, slug: str) -> explainer_address.Addresses | None:
    """The board's addresses of the page `named` names, of the task `slug`; None with no
    board's base addresses or no page."""
    if named.bases is None or named.name is None:
        return None
    return explainer_address.addresses(named.bases, slug, named.name)
