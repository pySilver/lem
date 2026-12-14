"""The merge agent's review on a task's Overview (`board_task.merge_review_card` on `main`): the
first card while the task is open and its settled review covers the current proposal."""

from typing import TYPE_CHECKING

import msgspec

from lem.board.inputs import clock
from lem.board.inputs.task.cards import Review
from lem.board.views.artifacts import addresses, documents
from lem.board.views.panel.common import stamp
from lem.model.landing import merge_why, mergeread
from lem.model.owner import merge_calls, merging

if TYPE_CHECKING:
    from lem.board.inputs.parts import Document, Link, When
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Look
    from lem.records.landing.propose import MergeRead

NAME = "merge-review.md"
LABEL = "The merge review"
GAP = "a builder closes the gap it names"
# While the owner's repair at the merge call of the proposed tip runs
# (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, criterion 3): its builder
# works, or it waits for his words of what to repair; no merge of the tip is his meanwhile.
REPAIR = "a builder makes your repair, and nothing merges this commit"
REPAIR_ASKS = (
    "your repair waits for what it should change, and nothing merges this commit"
)


def review(world: World, seen: Seen) -> Review | None:
    """The merge review of the task of `seen`, or None."""
    record = seen.record
    text = seen.text(NAME)
    if record.task.status != "open" or text is None or record.landing is None:
        return None
    again = mergeread.another_round(record.landing)
    read = again or merging.counted(seen.merge_look())
    if read is None:
        return None
    asks = asked(seen.merge_look(), again=again is not None)
    return Review(
        calls=asks[0],
        head=f"{LABEL} · {asks[1]}",
        why=merge_why.shown(read, record.landing.reads),
        at=written(world, read),
        text=reviewed(world, seen, text),
        artifact=artifact(world, record.task.slug, NAME),
    )


def asked(look: Look, *, again: bool) -> tuple[bool, str]:
    """Whether the review calls the owner, and what it asks for, in the words that follow the
    card's label: while the owner's repair at the merge call of the proposed tip runs
    (`merging.repairing`), that a builder makes it or that it waits for his words, and that
    nothing merges the tip; else another round, a builder for the gap it names, the owner, or
    the merge."""
    repair = merging.repairing(look)
    if repair is not None:
        return False, REPAIR_ASKS if repair.what is None else REPAIR
    if again:
        return False, "it needs another round"
    if merging.gap_of_session(look):
        return False, GAP
    calls = merge_calls.calling(look) is not None
    return calls, ("it calls you" if calls else "it merges")


def reviewed(world: World, seen: Seen, text: str) -> Document:
    """The review's text, with the task's pictures."""
    slug = seen.record.task.slug
    media = addresses.media_href(world, slug)
    forge = documents.forge_of(seen.record)
    return documents.document(f"merge-review-{slug}", text, forge, media=media)


def written(world: World, read: MergeRead) -> When:
    """How long ago the merge agent wrote it, with its clock time as the hover."""
    return clock.since(read.at, world.clock.now, stamp(world, read.at))


def artifact(world: World, slug: str, name: str) -> Link:
    """The link that opens the file `name` on the tab Artifacts."""
    title = f"Open {name} on Artifacts"
    link = addresses.file_link(world, slug, name, name, title)
    return msgspec.structs.replace(link, icon="file-lines")
