"""The explainer page of a breaker's or a plan's stop in its Inbox message (task 3 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 3): the page the stop's command
accepted, by the name its record keeps (`stops.explainer_of`), never the newest file of the folder,
so that a page of a retry that no command took never goes with a stop.

The message opens with the line an ask carries too (`model/asks/explaining.py`): "Explainer:", the
page's board address under the workspace's address on the tailnet, and its absolute path; with the
door closed, the path alone. The page is attached; a page the Inbox would refuse gets its
`Missing:` line under that line, and the question goes all the same. A stop of the release before
names no page, and its message goes as that release sent it.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.addons.inbox import framed, shown, stops
from lem.model.asks import explaining
from lem.model.landing.explainer import WHAT
from lem.model.task import explainer_address, explainers

if TYPE_CHECKING:
    from lem.addons.inbox.payload import Material
    from lem.addons.inbox.records import Wait
    from lem.addons.inbox.source import RowFacts
    from lem.app.sessions.here import Here


def with_page(
    called: Here, found: RowFacts, wait: Wait, link: str | None, written: Material
) -> Material:
    """`written` with the explainer page of the stop of `wait`, attached, and the lines that
    open its message; as it is for a wait whose stop names no page. `link` is the workspace on
    the board's tailnet address, None while the door is closed."""
    name = stops.explainer_of(found, wait.kind)
    if name is None:
        return written
    folder = called.folder(found.row.task)
    relative = explainers.relative(name)
    page = shown.attached(folder, WHAT, relative)
    address = None if link is None else explainer_address.within(link, wait.task, name)
    line = explaining.line_of(name, str(folder / relative), address)
    missing = () if page.part.path else (framed.named(page),)
    return replace(written, page=page, opening=(line, *missing))
