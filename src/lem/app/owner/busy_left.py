"""The line of the owner's "busy" in force: every task of the machine goes alone, but each task the
sweep left and each repository it could not reach, each with why
(`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, criterion 1; `busy.py`, `line_of`).
It never says that every task goes alone while one stays behind.

A repository keeps what the word left in `Swept.left`: a task as `SLUG: WHY`, and a repository that
is no workspace of Lem's as its why alone, which the line names by its checkout. With a task left,
the line says that Lem tries each again when the Inbox answers.
"""

from typing import TYPE_CHECKING

from lem.store import places

if TYPE_CHECKING:
    from lem.app.owner.busy_repos import Swept

# What follows the tasks a "busy" left in its line.
AGAIN = "; Lem tries each again when the Inbox answers."


def line(since: str, repositories: tuple[Swept, ...]) -> str:
    """The line of "busy" in force since `since`, with what it left in `repositories`."""
    lead = f"The owner is busy since {since}: every task of this machine goes alone"
    names = [named(one, left) for one in repositories for left in one.left]
    if not names:
        return f"{lead}."
    listed = ", ".join(names)
    return f"{lead} but {listed}{tail(repositories)}"


def tail(repositories: tuple[Swept, ...]) -> str:
    """The end of the line: that Lem tries again, when a task is left."""
    tasks_left = (slug_of(left) for one in repositories for left in one.left)
    return AGAIN if any(tasks_left) else "."


def named(repository: Swept, left: str) -> str:
    """One thing the word left in `repository`: a task as `SLUG (WHY)`, a repository by its
    checkout."""
    slug = slug_of(left)
    if slug is None:
        return f"the repository {repository.checkout} ({left})"
    why = left.removeprefix(f"{slug}: ")
    return f"{slug} ({why})"


def slug_of(left: str) -> str | None:
    """The task's slug of `SLUG: WHY`, or None for a repository's why."""
    slug, colon, _ = left.partition(": ")
    if colon and places.SLUG.fullmatch(slug):
        return slug
    return None
