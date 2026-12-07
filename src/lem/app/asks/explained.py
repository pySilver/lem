"""The explainer page `lem ask put` names (`--explainer NAME`, the name `lem task explainer`
printed), in the ask's stored question and its write (`model/asks/explaining.py`).

Its line goes under the question's title before the ask is stored, with the link of the place
the task stands in then (decision 19 of `docs/plans/2026-12-07-explainer-at-each-approval.md`).
The write that places the ask checks the page, and a write it refuses leaves no stored question
behind (`explainer_checks.py`), so the session puts the ask again once the page is made.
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
    name = named.name
    if name is None:
        return text
    inbox = not place.talk(record.task, alone_read.word())
    addresses = None
    if named.bases is not None:
        addresses = explainer_address.addresses(named.bases, record.task.slug, name)
    path = str(folder / explainers.relative(name))
    line = explaining.line_of(name, path, explaining.link_of(addresses, inbox=inbox))
    return explaining.under_title(text, line)
