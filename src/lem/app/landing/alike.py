"""`lem land alike`: the items of the backlog folder, as the task's tip holds them, and the items
each other open task's branch adds, as that branch's tip holds them, that Jev reads as the same
defect as a finding (`land.cmd_alike` on `main`). The fast track's builder runs it before it
files an item by hand (`prompts/small.md`, step 7).

An item of another branch carries the task that adds it (`task`) and its whole text (`text`), so
that the agent reads the item it judges from here and never from that task's branch or worktree
(`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, criteria 5 and 6).

It reads the worktree and asks Jev (`app/landing/alike_shelf.py`); it takes no lock and writes
nothing, so a builder runs it while the task's session waits. With Jev not asked, it lists every
item for the agent to read.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import alike_shelf, alike_words, frame, judge_same
from lem.kernel.envelope import Envelope
from lem.model.landing import alike as same
from lem.model.landing import alike_texts
from lem.ports.judge import NotAsked
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.items import Defect

READ_THEM = (
    "Jev was not asked: read the items of `read` whose title or `where` is near the finding, "
    "and judge it by rule 6 as for the items `alike` names"
)
NAMED = (
    "read each item named here. One that holds the same defect gets no second file: name it "
    "on the finding's line. When it says `worth: no` and your call is over the bar, file a new "
    'item with `worth: later` whose run is followed by the line "The same defect as `PATH`, '
    'now over the bar.", and leave the old item as it is. A defect none of them holds you '
    "judge by the bar of rule 6"
)
NONE_NAMED = (
    f"Jev reads no item as the same defect at {same.SAME_AT} or more: judge the finding by "
    "the bar of rule 6"
)
ELSEWHERE = (
    ". An item with a `task` is one that open task's branch adds: read it in its `text`, "
    "never in that task's branch or worktree, and name its path and its task"
)


class Listed(Frozen, frozen=True, kw_only=True):
    """An item of the backlog folder, as the agent reads it with Jev not asked; an item of
    another open branch with that task and its whole text."""

    path: str
    title: str
    where: str | None = None
    worth: str | None = None
    task: str | None = None
    text: str | None = None


class Told(Frozen, frozen=True, kw_only=True):
    """What `alike` says: the task, the finding, how many items it read (the folder's and
    those other open branches add), the items Jev names, why Jev was not asked and every item
    to read then, and what the agent does."""

    task: str
    finding: alike_words.Finding
    count: int = msgspec.field(name="items")
    named: tuple[same.Alike, ...] = msgspec.field(name="alike")
    jev: str | None = None
    read: tuple[Listed, ...] = ()
    next: str


def listed_of(shelved: alike_shelf.Shelved) -> tuple[Listed, ...]:
    """Every item, as the agent reads it with Jev not asked."""
    own = msgspec.convert(shelved.own, tuple[Listed, ...], from_attributes=True)
    other = tuple(
        msgspec.structs.replace(
            msgspec.convert(one.entry, Listed, from_attributes=True),
            task=one.task,
            text=one.text,
        )
        for one in shelved.elsewhere
    )
    return (*own, *other)


def told(base: Told, shelved: alike_shelf.Shelved, said: alike_shelf.Said) -> Told:
    """What `alike` says, from what Jev said of the finding."""
    if not shelved.every():
        why = "the backlog folder holds no item: judge the finding by the bar of rule 6"
        return msgspec.structs.replace(base, next=why)
    if isinstance(said, NotAsked):
        return unasked(base, shelved, said)
    return judged(base, shelved, judge_same.scored(said))


def unasked(base: Told, shelved: alike_shelf.Shelved, said: NotAsked) -> Told:
    """What `alike` says with Jev not asked: every item to read."""
    more = ELSEWHERE if shelved.elsewhere else ""
    return msgspec.structs.replace(
        base,
        jev=f"Jev: not asked ({said.why})",
        read=listed_of(shelved),
        next=READ_THEM + more,
    )


def judged(base: Told, shelved: alike_shelf.Shelved, scores: dict[str, float]) -> Told:
    """What `alike` says from Jev's scores: the items it names, an item of another open
    branch with its task and its text."""
    found = same.named(scores, shelved.every())
    if not found:
        return msgspec.structs.replace(base, next=NONE_NAMED)
    shown = alike_texts.attached(found, shelved.elsewhere)
    more = ELSEWHERE if any(one.task for one in shown) else ""
    named = tuple(map(alike_texts.apart, shown))
    return msgspec.structs.replace(base, named=named, next=NAMED + more)


def run(folder: Path, slug: str, defect: Defect) -> Envelope:
    """`lem land alike SLUG --where PLACE --title TITLE --what FILE`."""
    workspace = places.workspace(folder)
    shelved, said = alike_shelf.asked_of(
        workspace, slug, defect, frame.bound(workspace)
    )
    base = Told(
        task=slug,
        finding=alike_words.Finding(where=defect.where, title=defect.title),
        count=len(shelved.every()),
        named=(),
        next="",
    )
    encoded = msgspec.json.encode(told(base, shelved, said))
    return Envelope(ok=True, outcome=msgspec.Raw(encoded))
