"""One line of the weekly digest for each task that merged: its pull request, who merged it and
through what, and the merge agent's read of the merged head in its own words.

The line states only what the task's record holds, which the prune keeps (`task.json`,
`store/retention/rules.cleared_landing`): who merged and through what from `Merged`, then the
verdict and the reason of the newest read of the merged head with a verdict, `merge` or `call`,
as the read said them, never as an act: of a call, the merge agent's reason for it, never its
sentence on a moved base (`merge_why.shown`). So a merge the owner made after "I review this
one", on a read that said merge, reads as his (`merged_read.followed` takes only a read that said
merge, so the line does not use it).
"""

from operator import itemgetter
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.addons.inbox import week
from lem.model.landing import merge_why

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.landing.merge import Merged
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.record import Landing, Pull
    from lem.records.record import Record

WHO = MappingProxyType({"owner": "the owner", "merger": "the merge agent"})
THROUGH = MappingProxyType(
    {
        "session": "through the task's session",
        "server": "through the board server",
        "board": "through the board",
        "github": "on GitHub",
    }
)
NO_READ = "no read of the merge agent on record"
NO_PULL = "no pull request on record"


def merged_in(records: tuple[Record, ...], window: week.Window) -> tuple[Record, ...]:
    """The tasks of `records` whose merge Lem recorded in `window`, oldest merge first."""
    found: list[tuple[datetime, Record]] = []
    for record in records:
        merged = merged_of(record)
        if merged is not None and week.inside(merged.at, window):
            found.append((merged.at, record))
    found.sort(key=itemgetter(0))
    return tuple(one for _, one in found)


def merged_of(record: Record) -> Merged | None:
    """The merge of `record`, or None when it did not merge."""
    landing = record.landing
    return None if landing is None else landing.merged


def read_of(landing: Landing, merged: Merged) -> MergeRead | None:
    """The newest read of the merged head with a verdict, or None when there is none."""
    found = [
        read
        for read in landing.reads
        if read.tip == merged.merged_head and read.verdict is not None
    ]
    return found[-1] if found else None


def line_of(record: Record) -> str:
    """The digest's line of a task that merged."""
    landing = record.landing
    slug = record.task.slug
    if landing is None or landing.merged is None:
        return f"- `{slug}`: {NO_PULL}."
    shown = pull_of(landing.pull)
    did = did_of(landing, landing.merged)
    return f"- `{slug}`: {shown}, {did}."


def did_of(landing: Landing, merged: Merged) -> str:
    """Who merged and through what, then what the read of the merged head said."""
    who = WHO[merged.by]
    through = THROUGH[merged.via]
    said = said_of(read_of(landing, merged), landing.reads).removesuffix(".")
    return f"merged by {who} {through}; {said}"


def said_of(read: MergeRead | None, reads: tuple[MergeRead, ...]) -> str:
    """What the read of the merged head said, in its own words, on one line: of a call, the
    merge agent's reason, never its sentence on a moved base (`merge_why.shown`, `reads` the
    landing's)."""
    if read is None:
        return NO_READ
    verdict = read.verdict
    said = f"the merge agent's read said {verdict}"
    why = " ".join((merge_why.shown(read, reads) or "").split())
    return f"{said}: {why}" if why else said


def pull_of(pull: Pull | None) -> str:
    """The pull request as a Markdown link, its title's brackets kept as text."""
    if pull is None:
        return NO_PULL
    title = pull.title.replace("[", r"\[").replace("]", r"\]")
    number = pull.number
    return f"[#{number} {title}]({pull.url})"
