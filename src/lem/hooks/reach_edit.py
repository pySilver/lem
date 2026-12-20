"""The reach rule of an edit tool's call (Edit, Write, MultiEdit, NotebookEdit, and Codex's
`apply_patch`) in a task's session: an agent edits a file of its worktree or probe, of the task's
folder, or outside the repository's main checkout, and no file of the main checkout or of another
task's worktree. In the task's folder, Lem's own records are the app's alone: `task.json`, a
`.jsonl` journal and a `.lock` file. A patch of Codex names each file it adds, updates, deletes or
moves to on a line of its own, and each of them meets the rule. The rule reads those lines as
Codex's parser reads them (`codex-rs/apply-patch/src/streaming_parser.rs`, `process_line` and
`handle_hunk_headers_and_end_patch`, rust-v0.176.1): the whole line stripped of whitespace outside
an update hunk, and its end only inside one, where a line with a space before `***` is a context
line. Codex takes a move only before an update hunk's first chunk, but the rule reads a move line
anywhere in the hunk: an `*** End of File` line before any chunk leaves Codex's move open, and a
move Codex would reject costs nothing to refuse. A file that a shell command writes (`sed -i`,
`cat >`) is no edit tool's, and this rule does not see it.
"""

from lem.hooks import probe, raw, reach_place, where

# Codex's edit tool, by the name its hook gives, with the patch's text as `command`
# (`codex-rs/core/src/tools/handlers/apply_patch.rs`, `pre_tool_use_payload`, rust-v0.176.1).
PATCH = "apply_patch"
EDITS = frozenset(("Edit", "Write", "MultiEdit", "NotebookEdit", PATCH))
# The keys of the file an edit tool writes, by the tool's input (Claude Code's tools reference).
PATHS = ("file_path", "notebook_path")
# The heads of a patch's hunks, each before the path of the file the hunk writes, and the head
# of the file an update moves to; each ends in one space (`codex-rs/apply-patch/src/parser.rs`,
# `ADD_FILE_MARKER` and the others, rust-v0.176.1).
UPDATE_HEAD = "*** Update File: "
HUNK_HEADS = ("*** Add File: ", "*** Delete File: ", UPDATE_HEAD)
MOVE_HEAD = "*** Move to: "
# The whitespace that Rust's `str::trim` takes off, its `char::is_whitespace`: Python's own
# `strip()` takes off the separators U+001C to U+001F too, which Codex keeps.
SPACE = (
    "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006"
    "\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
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
    if protected(path, task):
        return (
            f"Lem refused this edit of {path}: the task protects this acceptance test. "
            "Report the dispute to its author."
        )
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


def protected(path: str, task: reach_place.Task) -> bool:
    """Check the task's selected test paths. Git also checks the commit before publication."""
    import json

    if not reach_place.inside(path, task.worktree):
        return False
    record = f"{task.folder}/{reach_place.RECORD}"
    try:
        found = json.loads(raw.read_bytes(record))
    except OSError, ValueError:
        return False
    criteria = found.get("task", {}).get("criteria", {})
    saved = criteria.get("protected") or {}
    return any(
        reach_place.inside(path, where.resolved(task.worktree, name))
        for name in saved.get("paths", ())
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
    """The paths a patch of Codex names, as its parser reads them: a line, split on a newline
    alone, names a file when it starts with one of `HUNK_HEADS` once stripped of whitespace at
    both ends outside an update hunk and at its end only inside one, or with `MOVE_HEAD` inside
    an update hunk. The path is the rest of that line with nothing more taken off, so a second
    space after the head stays in it."""
    named: list[str] = []
    updating = False
    for line in text.split("\n"):
        path, updating = file_line(line, updating=updating)
        if path is not None:
            named.append(path)
    return tuple(named)


def file_line(line: str, *, updating: bool) -> tuple[str | None, bool]:
    """The path that one line of a patch names, None when it names none, and whether Codex's
    parser stands in an update hunk after the line."""
    read = line.rstrip(SPACE) if updating else line.strip(SPACE)
    for head in HUNK_HEADS:
        if read.startswith(head):
            return read.removeprefix(head), head == UPDATE_HEAD
    if updating and read.startswith(MOVE_HEAD):
        return read.removeprefix(MOVE_HEAD), updating
    return None, updating


def free(path: str, task: reach_place.Task) -> bool:
    """Files outside the main checkout, in the task's worktree or in its detached probe.
    Never grant the probe's git file. Only the task's worktree takes git writes."""
    if not reach_place.inside(path, task.main):
        return True
    if reach_place.inside(path, task.worktree):
        return True
    parent = where.parent(task.worktree)
    name, _, child = path.removeprefix(f"{parent}/").partition("/")
    if not child or child.casefold() == ".git":
        return False
    return probe.detached(task.worktree, name) is not None


def recorded(path: str) -> str | None:
    """Why an edit of `path` in the task's folder is refused: it is one of Lem's own records
    there, its name read with no regard to case (`Task.JSON` is `task.json` on a volume that
    does not tell case apart); None for any other file."""
    name = path.rpartition("/")[2].casefold()
    if name != reach_place.RECORD and not name.endswith(RECORD_ENDS):
        return None
    return (
        f"Lem refused this edit of {path}: it is one of Lem's own records of the task, which "
        "only `lem` writes. Change it with the `lem` command that keeps it."
    )
