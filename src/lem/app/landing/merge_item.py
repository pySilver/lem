"""The task's own backlog item that no branch removes leaves after the forge merges and before
the task lands: a reviewer's item of `.lem/state/backlog/`, and an item of the backlog folder,
`docs/backlog`, that git does not track in the main checkout and that origin's base does not hold,
as the owner's Keep writes one (`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`,
decision 6). An item git tracks there is the branch's to remove (`propose_gates.own_item`), and
an item the base holds stays.

The item's path is the name the task holds, spelled as its entries are on disk: on a file system
that ignores case, `docs/backlog/Foo.md` finds `foo.md`, which git tracks under that one
spelling, so a path spelled otherwise is no untracked item and stays.

With an untracked item that the owner's Keep wrote, its copy goes too, the file of the same name
in the reviewer's folder that the Keep writes for the release before (decision 5): the copy
first, then the item, under the records' lock, so that a removal cut off between the two finds the
item still there and its next run removes it. The Keep's item is one that a kept finding of the
review names (`reviewer_items.kept_items`); an old file of the reviewer's folder whose name only
matches the item's stays.
"""

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from lem.app.landing import checks_git
from lem.kernel.errors import Refusal
from lem.model.landing.polish import BACKLOG
from lem.store import reviewer_items

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.records.record import Record


def removed(context: Context, record: Record) -> None:
    """Remove the task's own reviewer item, or its own untracked item of the backlog folder
    with the copy of a kept one, with a retry when its removal fails."""
    workspace = context.workspace
    state = workspace.state
    given = record.task.backlog_item or ""
    path = reviewer_items.relative(workspace.checkout, given)
    if path is not None:
        try:
            reviewer_items.remove(state, path)
        except OSError as error:
            entry = reviewer_items.file_of(state, path)
            raise refused(record, entry, error) from error
    elif untracked(context, given):
        with reviewer_items.held(state):
            if PurePosixPath(given).as_posix() in reviewer_items.kept_items(state):
                unlinked(record, reviewer_items.file_of(state, given))
            unlinked(record, workspace.checkout / given)


def unlinked(record: Record, entry: Path) -> None:
    """Remove the file `entry` when it is there; refused, with the retry, when it stays."""
    try:
        entry.unlink(missing_ok=True)
    except OSError as error:
        raise refused(record, entry, error) from error


def untracked(context: Context, given: str) -> bool:
    """Whether `given` is a file of the backlog folder of the main checkout, spelled as on
    disk, that git does not track there and origin's base does not hold."""
    checkout = context.workspace.checkout
    named = PurePosixPath(given)
    if named.parent != PurePosixPath(BACKLOG) or named.suffix.lower() != ".md":
        return False
    found = checkout / named
    if found.is_symlink() or not found.is_file() or not spelled(checkout, named):
        return False
    if checks_git.listed(checkout, "ls-files", "-z", "--", f":(literal){given}"):
        return False
    return context.ports.git.show(checkout, context.world.base, given) is None


def spelled(root: Path, named: PurePosixPath) -> bool:
    """Whether each part of the path `named`, which is there under `root`, is the name of an
    entry of its folder in that very spelling: a file system that ignores case finds
    `Foo.md` for `foo.md`, and git knows the file only by the one name."""
    folder = root
    for part in named.parts:
        if part not in {entry.name for entry in folder.iterdir()}:
            return False
        folder /= part
    return True


def refused(record: Record, entry: Path, error: OSError) -> Refusal:
    """The owner gets the failed item's path and the command that tries again."""
    pull = record.landing.pull if record.landing else None
    address = pull.url if pull else "the pull request"
    why = error.strerror or error
    slug = record.task.slug
    return Refusal(
        "item-remove",
        f"GitHub merged {address}, and the file of the backlog item the task was "
        f"started from, {entry}, was not removed ({why}). The task stays open",
        f"lem land merged {slug} tries the removal again",
    )
