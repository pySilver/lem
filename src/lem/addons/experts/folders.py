"""One dated folder per question, hidden from git and kept by the state store: in the state
folder's `experts/` for a question of the owner's, and in the task's own folder,
`tasks/SLUG/experts/`, for a question of a task (a decision of the ladder), so that a decision
of one task takes no answers of another's."""

import re
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.store import guard
from lem.store.places import STATE, checkout_of, task_folder
from lem.store.retention.folders import EXPERT as NAME

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

# The question's words in the folder name, as on main (2026-11-25).
TITLE_CHARS = 48
TITLE_WORDS = 6


def top_of(state: Path, task: str | None) -> Path:
    """Where the folders of questions are: the task's own folder for a question of a task,
    which must be there, else the state folder."""
    if task is None:
        return state / "experts"
    folder = task_folder(state, task)
    if not folder.is_dir():
        raise Refusal(
            "expert-task",
            f"the task {task!r} has no folder in Lem's state",
            "name the task the question belongs to, as lem task show prints it",
        )
    return folder / "experts"


def make(state: Path, question: str, at: datetime, task: str | None = None) -> Path:
    """Reserve a unique folder for a question before publishing its files."""
    top = top_of(state, task)
    top.mkdir(parents=True, exist_ok=True)
    found = re.findall(r"[a-z0-9]+", question.lower())
    words = "-".join(found[:TITLE_WORDS])
    title = words[:TITLE_CHARS].strip("-") or "question"
    stem = at.strftime("%Y-%m-%d-%H%M%S")
    return reserve(top / f"{stem}-{title}")


def reserve(first: Path) -> Path:
    """Reserve the name, with a number if another question used it."""
    folder = first
    number = 1
    while True:
        try:
            folder.mkdir()
        except FileExistsError:
            number += 1
            folder = first.with_name(f"{first.name}-{number}")
        else:
            return folder


def linked(folder: Path, task: str | None) -> bool:
    """Whether the question's record, its folder, or a folder between it and the state (the
    `experts/` folder, and the task's own folder for a task's question) is a link."""
    chain = [folder / "record.json", folder, folder.parent]
    if task:
        chain.append(folder.parent.parent)
    return any(path.is_symlink() for path in chain)


def existing(start: Path, named: str, task: str | None = None) -> Path:
    """Read the saved question by its name, in the task's own folder when `task` names one,
    without following a path outside state."""
    state = checkout_of(start) / STATE
    guard.readable(state)
    folder = top_of(state, task) / named
    if (
        NAME.fullmatch(named)
        and not linked(folder, task)
        and (folder / "record.json").is_file()
    ):
        return folder
    whose = f" of the task {task}" if task else ""
    raise Refusal(
        "expert-folder",
        f"the expert folder {named!r}{whose} is invalid or absent",
        "use the folder name that lem experts brief printed for this question; a question "
        "of a task is asked with --task SLUG, and its folder is in that task's own folder",
    )
