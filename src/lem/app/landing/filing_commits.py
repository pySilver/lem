"""The items `file` writes, and their commits, one for each review round, in a worktree that was
clean (`land.cmd_file` on `main`). A commit hook of the project may refuse the message, which
has Lem's form: the items stay written and staged, a builder commits them in the project's form,
and the next run finds each item by its defect. The owner's answer "merge with the findings
filed" writes the items of a round's must-fix through the same writers, with its own message
and its own command to run again (`MUST`, `app/landing/stop_merge.py`)."""

import shlex
from typing import TYPE_CHECKING

from lem.app.landing.backlog import FOLDER
from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.ports.git_facts import GitRefused
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.filing_place import Write
    from lem.records.base import Sha


class Words(Frozen, frozen=True, kw_only=True):
    """The message of a round's commit of items, and the command that finds each item again
    after a builder committed them, each with `{round}` and `{slug}` in it."""

    message: str
    again: str


OUTSIDE = Words(
    message="docs(backlog): what review round {round} saw outside {slug}",
    again="lem land file {slug}",
)
MUST = Words(
    message="docs(backlog): the must-fix of review round {round} of {slug}, filed on the "
    "owner's merge",
    again="lem land answer {slug} --round {round} merge --typed SENTENCE|--reply ID",
)


def hook_refused(
    context: Context,
    number: int,
    paths: tuple[str, ...],
    said: str,
    words: Words = OUTSIDE,
) -> Refusal:
    """The refusal of a commit the project's hook refused, with its words."""
    slug = context.record.task.slug
    again = words.again.format(round=number, slug=slug)
    retry = shlex.join(
        ("git", "-C", str(context.worktree), "commit", "-m", "MESSAGE", "--", *paths)
    )
    return Refusal(
        "commit",
        f"the commit of the backlog items of review round {number} was refused, most likely "
        f"by a commit hook of the project: {said}",
        f"the items are written and staged. A builder runs `{retry}` with a message in the "
        f"form the hook asks for, never with --no-verify. Then `{again}` finds each item by "
        "its defect",
    )


def inside(worktree: Path) -> None:
    """Refuse a backlog folder that leads out of the worktree, a committed link to a folder
    outside it, where an item would land outside the repository and git refuse its add. The
    folder is checked once: each path written is the folder and one plain name
    (`item_names.names_for`)."""
    folder = (worktree / FOLDER).resolve()
    if not folder.is_relative_to(worktree.resolve()):
        raise Refusal(
            "backlog-path",
            f"the backlog folder {FOLDER} of the worktree {worktree} leads to {folder}, "
            "outside the worktree, so an item written there would be outside the repository",
            f"the owner makes {FOLDER} a folder of the repository, not a link out of it, and "
            "runs the command again",
        )


def wrote(context: Context, writes: tuple[Write, ...]) -> tuple[str, ...]:
    """Write each item into the worktree, once its backlog folder is checked to be inside it;
    the paths written."""
    if writes:
        inside(context.worktree)
    for pending in writes:
        path = context.worktree / pending.path
        path.parent.mkdir(parents=True, exist_ok=True)
        files.write_whole(path, pending.text.encode())
    return tuple(each.path for each in writes)


def commit_round(
    context: Context, writes: tuple[Write, ...], number: int, words: Words
) -> Sha:
    """Commit one review round's items alone and give its commit; refuse in git's words."""
    slug = context.record.task.slug
    paths = tuple(write.path for write in writes if write.round == number)
    message = words.message.format(round=number, slug=slug)
    made = context.ports.git.commit(context.worktree, message, paths)
    if isinstance(made, GitRefused):
        raise hook_refused(context, number, paths, made.said, words)
    return made


def commits(context: Context, writes: tuple[Write, ...], words: Words) -> None:
    """Commit the written items, one commit per review round with the message of `words`."""
    for number in sorted({each.round for each in writes}):
        commit_round(context, writes, number, words)


def committed(
    context: Context, writes: tuple[Write, ...], words: Words = OUTSIDE
) -> tuple[str, ...]:
    """Write and commit the items, one commit per review round with the message of `words`,
    and give their paths."""
    written = wrote(context, writes)
    commits(context, writes, words)
    return written
