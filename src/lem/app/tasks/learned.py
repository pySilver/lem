"""The write of `learned.md` into the old task's folder at a start again, at step 4 of "How it
works" of `docs/plans/2026-12-14-start-again-with-what-was-learned.md`: after the intent, while
the old worktree still holds the plan (decision 7 of that plan); step 9 carries it into the new
task's folder with the other notes (`carry.taken`, `model/task/resume_reads.py`).

It reads `talk.md`, `criteria.md`, `handoff.md` and each breaker's document from the old task's
folder, the decisions and the approvals from its record, the plan from its worktree
(`app/criteria/where.py`, `plan_of`), and takes the owner's word that the start again checked.
The text is `model/task/learned.py`'s. A file that is not there, or does not read, is named
under "Missing", and the write goes on: the start again does not wait for a note.
"""

import re
from typing import TYPE_CHECKING

from lem.app.criteria import where as criteria_where
from lem.kernel import files
from lem.model.task import learned
from lem.model.task.resume_reads import BREAKERS
from lem.records.decisions import Breaker
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record

DIGITS = re.compile(r"\d+")


def text_at(name: str, path: Path | None) -> learned.Text | None:
    """The file `name` at `path`, read whole; None when it is not there or does not read."""
    if path is None or not path.is_file():
        return None
    try:
        body = path.read_text(encoding="utf-8")
    except OSError, UnicodeDecodeError:
        return None
    return learned.Text(name=name, body=body)


def breaker_order(name: str) -> tuple[int, str]:
    """A breaker's document in the order of its number: `breaker-2.md` before `breaker-10.md`."""
    found = DIGITS.search(name)
    return (int(found[0]) if found else 0, name)


def breakers_of(folder: Path, record: Record) -> tuple[str, ...]:
    """The breakers' documents of the task: those in its folder, and those its record names."""
    named = {one.document for one in record.task.decisions if isinstance(one, Breaker)}
    there = {path.name for path in folder.glob(BREAKERS)}
    return tuple(sorted(named | there, key=breaker_order))


def plan_path(
    workspace: places.Workspace, record: Record, worktree: Path | None
) -> Path | None:
    """The old task's plan in `worktree`, or None with no worktree or no plan."""
    if worktree is None:
        return None
    here = criteria_where.Here(workspace=workspace, slug=record.task.slug)
    found = criteria_where.plan_of(here, record)
    if found is None:
        return None
    return worktree / found.relative_to(here.worktree)


def paths_of(
    workspace: places.Workspace, record: Record, worktree: Path | None
) -> dict[str, Path | None]:
    """The files a start again looks for, by their names in `learned.Found`: the notes and
    the breakers' documents in the old task's folder, and its plan in `worktree`."""
    folder = places.task_folder(workspace.state, record.task.slug)
    notes = (learned.TALK, learned.CRITERIA, learned.HANDOFF)
    paths: dict[str, Path | None] = {name: folder / name for name in notes}
    paths[learned.PLAN] = plan_path(workspace, record, worktree)
    paths.update({name: folder / name for name in breakers_of(folder, record)})
    return paths


def found_of(
    workspace: places.Workspace, record: Record, worktree: Path | None
) -> learned.Found:
    """What a start again finds of the old task's files, read whole."""
    paths = paths_of(workspace, record, worktree)
    read = (text_at(name, path) for name, path in paths.items())
    texts = tuple(filter(None, read))
    return learned.Found(looked=tuple(paths), texts=texts)


def written(
    workspace: places.Workspace,
    record: Record,
    worktree: Path | None,
    word: OwnerWord,
) -> Path:
    """Write `learned.md` into the folder of the old task `record`, from its files, its
    plan in `worktree` (None when it has none), and the owner's `word` that started it
    again; the path written."""
    found = found_of(workspace, record, worktree)
    text = learned.text_of(record.task, found, word)
    path = places.task_folder(workspace.state, record.task.slug) / learned.NAME
    files.write_whole(path, text.encode())
    return path
