"""What git says of a task's branch, for its board (`board.filed` and the last commit on
`main`): the newest commit with its time, and the backlog items the branch adds against its
merge base.

Each fact is None when git is not asked or cannot tell (no branch, no merge base): the page then
says nothing, never that none was filed. The tip is read once, by the caller (a click reads its
own task's, the board server's watch every branch's in one call), and each fact takes that sha,
so the newest commit and the items filed are of one commit.
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Protocol

from lem.board.views.backlog import head
from lem.board.views.facts import Commit, Filed

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import Place
    from lem.ports.git_facts import Commit as Logged


class Branches(Protocol):
    """The facts of the `Git` port that a task's board reads."""

    def tip(self, where: Path, ref: str) -> str | None: ...
    def merge_base(self, where: Path, first: str, second: str) -> str | None: ...
    def commits(self, where: Path, since: str, until: str) -> tuple[Logged, ...]: ...
    def changed_paths(self, where: Path, since: str, until: str) -> tuple[str, ...]: ...
    def show(self, where: Path, rev: str, path: str) -> bytes | None: ...


@dataclass(frozen=True, kw_only=True, slots=True)
class Branched:
    """What git says of a task's branch at one tip: its newest commit, and the backlog items it
    adds (None when git cannot tell)."""

    head: Commit | None = None
    filed: tuple[Filed, ...] | None = None


def at_tip(git: Branches, checkout: Path, tip: str | None, place: Place) -> Branched:
    """The branch's facts at the commit `tip`, which no read here resolves again; none for a tip
    git did not find."""
    if tip is None:
        return Branched()
    return at_base(git, checkout, tip, git.merge_base(checkout, place.base, tip), place)


def at_base(
    git: Branches, checkout: Path, tip: str, since: str | None, place: Place
) -> Branched:
    """The branch's facts at the commit `tip`, whose merge base with the base is `since`
    (None when it has none). Both are commits, which never change, so the facts of one pair
    in one backlog folder are the facts of every later read of that pair, whatever the
    base's tip is then."""
    return Branched(
        head=head_of(git, checkout, tip, since),
        filed=filed_of(git, checkout, tip, since, place),
    )


def head_of(git: Branches, checkout: Path, tip: str, since: str | None) -> Commit:
    """The newest commit of the branch at `tip`, whose merge base is `since`, with its time
    when it is a commit of the branch's own."""
    commits = git.commits(checkout, since or f"{tip}^", tip)
    newest = next((one for one in commits if one.sha == tip), None)
    if newest is None:
        return Commit(sha=tip, subject="")
    seconds = newest.committed
    at = None if seconds is None else datetime.fromtimestamp(seconds, UTC)
    return Commit(sha=tip, subject=newest.subject, at=at)


def filed_of(
    git: Branches, checkout: Path, tip: str, since: str | None, place: Place
) -> tuple[Filed, ...] | None:
    """The backlog items the branch at `tip` adds against its merge base `since`, or None when
    there is no merge base."""
    if since is None:
        return None
    paths = git.changed_paths(checkout, since, tip)
    added = [
        path
        for path in paths
        if in_folder(path, place.backlog) and git.show(checkout, since, path) is None
    ]
    return tuple(
        filed_item(git.show(checkout, tip, path), path) for path in sorted(added)
    )


def in_folder(path: str, folder: str) -> bool:
    """Whether `path` is an item of the backlog folder itself, not of a folder under it."""
    return path.endswith(".md") and path.rpartition("/")[0] == folder


def filed_item(body: bytes | None, path: str) -> Filed:
    """The item, with its heading even when the front matter does not read."""
    raw = (body or b"").decode(errors="replace")
    parsed = head.parse(raw)
    stem = path.rpartition("/")[2].removesuffix(".md")
    if isinstance(parsed, head.Head):
        return Filed(path=path, title=parsed.title or stem)
    heading = head.TITLE.search(raw)
    title = heading[1].replace("`", "").strip() if heading else stem
    return Filed(path=path, title=title or stem, problem=parsed)
