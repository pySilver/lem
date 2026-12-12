"""The tips of every branch as the watch reads them each second (`snapshot.tips_of`), kept while
the files git keeps those refs in stay: the read is one `git for-each-ref` of `refs/heads/` and
`refs/remotes/origin/` (`GitRefs.branch_tips`), and git writes a ref only through those files.

The stamps are of `packed-refs` and of every folder and file under the two folders of refs: git
writes a loose ref by a rename of its lock file, which gives the file a new inode and moves its
folder's time, removes one by unlinking it, which moves the folder's time, and rewrites
`packed-refs` whole by a rename. A git folder whose refs are elsewhere (a reftable, or the folder
of a linked worktree, which names a shared one in `commondir`) is read each time, as is a folder
with no `refs/`, which no git of files keeps.
"""

import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.kernel.stamps import digest
from lem.settings.views_kept import git_folder

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.ports.git import GitFacts
    from lem.ports.git_refs import Tips

# The folders of refs that `branch_tips` reads, under the git folder.
READ = ("refs/heads", "refs/remotes/origin")
# What makes a git folder one whose refs are not, or not only, its own files.
ELSEWHERE = ("reftable", "commondir")


@dataclass
class Refs:
    """The tips of each checkout, with the digest of its ref files they were read at, for every
    thread of the process."""

    held: dict[Path, tuple[str, Tips]] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def tips(self, git: GitFacts, checkout: Path) -> Tips:
        """Every branch's tip of `checkout`, as `git.branch_tips` gives it now: kept while the
        ref files stay, else read again. The stamps are read before the read, so a write
        between the two moves them again. What git refuses raises, with nothing kept."""
        stamp = stamp_of(checkout)
        with self.lock:
            kept = self.held.get(checkout)
        if stamp is not None and kept is not None and kept[0] == stamp:
            return kept[1]
        found = git.branch_tips(checkout)
        if stamp is not None:
            with self.lock:
                self.held[checkout] = (stamp, found)
        return found


REFS = Refs()


def stamp_of(checkout: Path) -> str | None:
    """The digest of the files that hold the refs `branch_tips` reads; None for a git folder
    whose refs are not its own files."""
    folder = git_folder(checkout)
    if not (folder / "refs").is_dir():
        return None
    if any((folder / name).exists() for name in ELSEWHERE):
        return None
    walked = (path for name in READ for path in tree(folder / name))
    return digest((folder / "packed-refs", *walked))


def tree(top: Path) -> Iterator[Path]:
    """The folder `top`, and every folder and file under it."""
    yield top
    for root, rooms, names in top.walk():
        yield from (root / name for name in (*rooms, *names))
