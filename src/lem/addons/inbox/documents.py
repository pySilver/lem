"""A document in a task's folder as the Inbox's messages read it: the breaker's document, and the
lead's summary of a plan (`plan-summary.md`). The look and the plan's message read the summary
the same way, so that one text gives one digest in the plan's wait (`summary.identity`), and only
another text replaces the message the owner reads.
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import summary
from lem.app.tasks import plan_summary

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

# The folder of a task by its slug (`Here.folder`).
type Folder = Callable[[str], Path]


def read(folder: Path, name: str) -> str | None:
    """A document in the task's folder as it is, or None when it is outside it or does not
    read."""
    root = folder.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        return None
    try:
        return path.read_text(encoding="utf-8")
    except OSError, UnicodeError:
        return None


def summary_of(folder: Path) -> str | None:
    """The lead's summary of the plan in the task's folder `folder`, or None when it has
    none."""
    return read(folder, plan_summary.SUMMARY)


def summary_digest(folder: Path) -> str | None:
    """The digest of the lead's summary in the task's folder `folder`, or None when it has
    none."""
    return summary.identity(summary_of(folder))
