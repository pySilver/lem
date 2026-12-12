"""The reach rule of an edit tool's call (Edit, Write, MultiEdit, NotebookEdit, and Codex's
`apply_patch`) in a task's session: an agent edits a file of the task's worktree, of the task's
folder, or outside the repository's main checkout, and no file of the main checkout or of another
task's worktree. In the task's folder, Lem's own records are the app's alone: `task.json`, a
`.jsonl` journal and a `.lock` file. A patch of Codex names each file it adds, updates, deletes or
moves to on a line of its own, and each of them meets the rule. A file that a shell command writes
(`sed -i`, `cat >`) is no edit tool's, and this rule does not see it.
"""

from lem.hooks import raw, reach_place, where

# Codex's edit tool, by the name its hook gives, with the patch's text as `command`
# (`codex-rs/core/src/tools/handlers/apply_patch.rs`, `pre_tool_use_payload`, rust-v0.176.1).
PATCH = "apply_patch"
EDITS = frozenset(("Edit", "Write", "MultiEdit", "NotebookEdit", PATCH))
# The keys of the file an edit tool writes, by the tool's input (Claude Code's tools reference).
PATHS = ("file_path", "notebook_path")
# The lines of a patch that name a file it writes, each before the file's path.
PATCH_HEADS = (
    "*** Add File: ",
    "*** Update File: ",
    "*** Delete File: ",
    "*** Move to: ",
)
# Lem's own records in a task's folder, which only `lem` writes.
RECORD_ENDS = (".jsonl", ".lock")


def refusal(found: raw.Event, task: reach_place.Task) -> str | None:
    """Why the edit of the event is refused, by the first file it writes that the rule
    refuses; None when it goes through."""
    for path in paths_of(found, task):
        said = path_refusal(path, task)
        if said:
            return said
    return None


def path_refusal(path: str, task: reach_place.Task) -> str | None:
    """Why an edit of the file `path` is refused; None when it goes through."""
    if free(path, task):
        return None
    if reach_place.inside(path, task.folder):
        return recorded(path)
    return (
        f"Lem refused this edit of {path}: in a task's session an agent edits the files of "
        f"the task's worktree, {task.worktree}, of the task's folder, {task.folder}, or "
        "outside the repository, and no file of the main checkout or of another task's "
        "worktree. Make the change in the task's worktree."
    )


def paths_of(found: raw.Event, task: reach_place.Task) -> tuple[str, ...]:
    """The real paths of the files the event's edit tool writes: the one its input names, or
    each one a patch of Codex names; none when it names none."""
    given = found.get("tool_input")
    if not isinstance(given, dict):
        return ()
    base = raw.text(found, "cwd") or task.main
    if raw.text(found, "tool_name") == PATCH:
        named = patched(raw.text(given, "command"))
    else:
        named = tuple(raw.text(given, key) for key in PATHS)
    return tuple(where.resolved(base, one) for one in named if one)


def patched(text: str) -> tuple[str, ...]:
    """The paths a patch of Codex names, each after one of `PATCH_HEADS`."""
    return tuple(
        line.removeprefix(head).strip()
        for line in text.splitlines()
        for head in PATCH_HEADS
        if line.startswith(head)
    )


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
