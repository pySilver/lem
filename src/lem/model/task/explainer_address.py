"""The board's address of a task's explainer page, made in one pure function (`within`), so that
the app and the add-on make the same address: the app from the base addresses the command line
reads (the board's local `url` of `serve.json`, and its tailnet address while the door is open),
the add-on from the workspace's address that the board server's Inbox look has (question 10 of
the plan talk of `docs/plans/2026-12-07-explainer-at-each-approval.md`).

The address is `BASE/HOST/WORKSPACE/tasks/SLUG/explainer/NAME`, NAME the page's path inside the
task's `explainer/` folder (`criteria-1.html`, or `TIP/explainer.html` of a merge), each part
quoted; the board serves it (task 6 of that plan).
"""

from urllib.parse import quote

from lem.model.landing.explainer import FOLDER
from lem.records.base import Frozen

TASKS = "tasks"


class Bases(Frozen, frozen=True, kw_only=True):
    """The board's base addresses as the command line reads them: its local address, its
    address on the tailnet (None while the door is closed), the machine's name in its
    addresses, and the workspace's name there."""

    local: str
    tailnet: str | None = None
    host: str
    workspace: str


class Addresses(Frozen, frozen=True, kw_only=True):
    """The board's addresses of one page: at the Mac, and on the tailnet while the door is
    open."""

    local: str
    tailnet: str | None = None


def address(base: str, host: str, workspace: str, slug: str, name: str) -> str:
    """The board's address of the page `name`, its path inside the task's `explainer/` folder,
    on the board whose base address is `base`."""
    quoted = (quote(part, safe="") for part in (host, workspace))
    space = "/".join((base.rstrip("/"), *quoted))
    return within(space, slug, name)


def within(space: str, slug: str, name: str) -> str:
    """The board's address of the page `name` of the task `slug`, under the address `space` of
    its workspace on the board (`BASE/HOST/WORKSPACE`, as the board server's Inbox look has
    it)."""
    parts = (TASKS, slug, FOLDER, *name.split("/"))
    quoted = (quote(part, safe="") for part in parts)
    return "/".join((space.rstrip("/"), *quoted))


def addresses(bases: Bases, slug: str, name: str) -> Addresses:
    """The board's addresses of the page `name` of the task `slug`."""
    shown = (bases.host, bases.workspace, slug, name)
    tailnet = None
    if bases.tailnet is not None:
        tailnet = address(bases.tailnet, *shown)
    return Addresses(local=address(bases.local, *shown), tailnet=tailnet)
