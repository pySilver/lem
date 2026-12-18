"""The explainer page an ask carries.

Require an explainer for an approval asked on a page: the criteria's (`placed.criteria_kept`) or
a change that takes a page (`app/asks/change_ask.py`). An ask of a line needs none, and other
questions may name one. When the owner asks for one, the
session makes it, keeps it with `lem task explainer`, and puts the ask again with it.

An ask that names an explainer names the page's file (`Ask.explainer`), its stored question
holds one line under its title with the board's link and the page's absolute path, and an ask of
the Inbox attaches the page. Every write refuses an ask that names a page whose file is not
there.

Choose the local board link for criteria at the Mac and the tailnet link for the Inbox, since
the owner may read there by phone. With no address give the path alone.
"""

import re
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.asks import place
from lem.model.task import explainers

if TYPE_CHECKING:
    from lem.model.task.explainer_address import Addresses
    from lem.records.asks import Ask
    from lem.records.holds import HoldPlace

CODE = "explainer-missing"
PREFIX = "Explainer:"
# The first heading of an ask, its title.
HEADING = re.compile(r"^# .*$", re.MULTILINE)
FIX = (
    "make the page with the skill plannotator-visual-explainer, keep it with lem task "
    "explainer {0} --kind KIND --page HTML --markdown MD, and put the ask again with "
    "--explainer NAME, the name that command prints; when the skill is not installed, run "
    "lem doctor, which names its install line"
)


def refused(ask: Ask, slug: str, *, found: bool, approval: bool) -> Refusal | None:
    """The refusal of `ask` of the task `slug` in a place that reaches the owner: a page that
    asks his approval (`approval`) with no explainer, or an explainer whose file is not in the
    task's folder (`found` False); None when it may go."""
    name = ask.explainer
    if name is None and approval and ask.kind == "page":
        why = f"the ask {ask.id} of {slug} is a page for the owner, and it names no explainer page"
        return Refusal(CODE, why, FIX.format(slug))
    if name is not None and not found:
        why = (
            f"the ask {ask.id} of {slug} names the explainer {explainers.relative(name)}, "
            "which is not in the task's folder"
        )
        return Refusal(CODE, why, FIX.format(slug))
    return None


def checked(ask: Ask, slug: str, *, found: bool, approval: bool) -> None:
    """Refuse `ask` of the task `slug` when it may not reach the owner as it is (`refused`);
    `approval` whether it asks his approval, which needs its explainer."""
    refusal = refused(ask, slug, found=found, approval=approval)
    if refusal is not None:
        raise refusal


def attached(ask: Ask) -> tuple[str, ...]:
    """The path of the ask's explainer in the task's folder, as its Inbox message attaches it;
    none when it names none."""
    if ask.explainer is None:
        return ()
    return (explainers.relative(ask.explainer),)


def placed_in(
    ask: Ask, slug: str, where: HoldPlace, *, found: bool, approval: bool
) -> Ask:
    """`ask` of the task `slug` in `where`, the session or the Inbox, which reach the owner,
    with its explainer attached in the Inbox; refused when it may not reach him as it is
    (`refused`, `found` whether the file of the explainer it names is there, `approval`
    whether it asks his approval)."""
    checked(ask, slug, found=found, approval=approval)
    files = attached(ask) if where == place.IN_INBOX else ()
    return replace(ask, place=where, attachments=files)


def link_of(addresses: Addresses | None, *, inbox: bool) -> str | None:
    """The board's address of the page as the owner reads it: on the tailnet for the Inbox, at
    the Mac for the session; None with no such address."""
    if addresses is None:
        return None
    return addresses.tailnet if inbox else addresses.local


def line_of(name: str, path: str, link: str | None) -> str:
    """The line under the question's title: "Explainer:", the board's link when there is one,
    and the page's absolute path `path`."""
    if link is None:
        return f"{PREFIX} `{path}`"
    return f"{PREFIX} [{name}]({link}) `{path}`"


def under_title(text: str, line: str) -> str:
    """`text` with `line` under its first heading, or at its top when it has none."""
    heading = HEADING.search(text)
    if heading is None:
        return f"{line}\n\n{text}"
    end = heading.end()
    rest = text[end:]
    following = rest[1:].partition("\n")[0]
    apart = "\n" if following.strip() else ""
    return "".join((text[:end], "\n\n", line, apart, rest))
