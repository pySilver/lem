"""The readers of Lem 0.4.26 that meet a scan's proposals, for the rule of two releases
(`AGENTS.md`): the name of a proposal (`names.parsed`), the head of a reviewer's item
(`heads.head_of`), the check of a drop (`drop_checks.named`) and the folders of the records
(`days.FOLDERS`), each as the tag `v0.4.26` holds it. Nothing here calls the code of this
release that reads a name, so a case that puts these in place reads as 0.4.26 reads."""

import datetime as dt
import re
from types import MappingProxyType
from typing import TYPE_CHECKING

import frontmatter
import yaml

from lem.addons.proposals import heads, names
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.addons.proposals.record import Kind

PATTERN = re.compile(r"(retro|night) of (\d{4}-\d{2}-\d{2}) #([1-9]\d*)")
FOLDERS: MappingProxyType[Kind, str] = MappingProxyType(
    {"night": "night", "retro": "retros"}
)


def parsed(text: str) -> names.Named | None:
    """`names.parsed` of 0.4.26: a night's or a retro's name, and no other."""
    found = PATTERN.fullmatch(text.strip())
    if found is None:
        return None
    kind = "retro" if found[1] == "retro" else "night"
    try:
        day = dt.date.fromisoformat(found[2])
    except ValueError:
        return None
    return names.Named(kind=kind, day=day, number=int(found[3]))


def proposals_of(given: object) -> tuple[str, ...]:
    """`heads.proposals_of` of 0.4.26: none when one of the names is no name it parses."""
    listed = given.split(",") if isinstance(given, str) else given
    if not isinstance(listed, list):
        return ()
    stripped = (str(name).strip() for name in listed)
    found = tuple(filter(None, stripped))
    known = all(map(parsed, found))
    return found if known else ()


def head_of(text: str) -> heads.Head:
    """`heads.head_of` of 0.4.26."""
    try:
        meta = frontmatter.loads(text).metadata
    except yaml.YAMLError:
        return heads.Head()
    return heads.Head(
        worth=heads.worth_of(meta.get("worth")),
        proposals=proposals_of(meta.get("proposals")),
    )


def named(text: str, path: str) -> tuple[str, ...]:
    """`drop_checks.named` of 0.4.26, on its head reader."""
    head = head_of(text)
    if head.worth == "no":
        raise Refusal(
            "decided-against",
            f"the item {path} is decided against already (worth: no): the reviewer refuted "
            "its proposal, and the record keeps the reason, so there is nothing to drop",
            "leave it: it waits for nobody, and the backlog does not count it",
        )
    if not head.proposals:
        raise Refusal(
            "item-unnamed",
            f"the item {path} names no proposal in its head, so no record keeps its drop",
            "only lem proposals verdict writes the reviewer's items: remove a file it did "
            "not write by hand",
        )
    return head.proposals
