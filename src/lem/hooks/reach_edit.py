"""The reach rule of an edit tool's call (Edit, Write, MultiEdit, NotebookEdit) in a task's
session: an agent edits a file of the task's worktree, of the task's folder, or outside the
repository's main checkout, and no file of the main checkout or of another task's worktree. In the
task's folder, Lem's own records are the app's alone: `task.json`, a `.jsonl` journal and a
`.lock` file. A file that a shell command writes (`sed -i`, `cat >`) is no edit tool's, and this
rule does not see it.
"""

from lem.hooks import raw, reach_place, where

EDITS = frozenset(("Edit", "Write", "MultiEdit", "NotebookEdit"))
# The keys of the file an edit tool writes, by the tool's input (Claude Code's tools reference).
PATHS = ("file_path", "notebook_path")
# Lem's own records in a task's folder, which only `lem` writes.
RECORD_ENDS = (".jsonl", ".lock")


def refusal(found: raw.Event, task: reach_place.Task) -> str | None:
    """Why the edit of the event is refused; None when it goes through."""
    path = path_of(found, task)
    if path is None or free(path, task):
        return None
    if reach_place.inside(path, task.folder):
        return recorded(path)
    return (
        f"Lem refused this edit of {path}: in a task's session an agent edits the files of "
        f"the task's worktree, {task.worktree}, of the task's folder, {task.folder}, or "
        "outside the repository, and no file of the main checkout or of another task's "
        "worktree. Make the change in the task's worktree."
    )


def path_of(found: raw.Event, task: reach_place.Task) -> str | None:
    """The real path of the file the event's edit tool writes; None when it names none."""
    given = found.get("tool_input")
    if not isinstance(given, dict):
        return None
    for key in PATHS:
        named = raw.text(given, key)
        if named:
            return where.resolved(raw.text(found, "cwd") or task.main, named)
    return None


def free(path: str, task: reach_place.Task) -> bool:
    """Whether an agent of the task's session edits `path` with no check: a file outside the
    main checkout, or in the task's worktree."""
    if not reach_place.inside(path, task.main):
        return True
    return reach_place.inside(path, task.worktree)


def recorded(path: str) -> str | None:
    """Why an edit of `path` in the task's folder is refused: it is one of Lem's own records
    there; None for any other file."""
    name = path.rpartition("/")[2]
    if name != reach_place.RECORD and not name.endswith(RECORD_ENDS):
        return None
    return (
        f"Lem refused this edit of {path}: it is one of Lem's own records of the task, which "
        "only `lem` writes. Change it with the `lem` command that keeps it."
    )
