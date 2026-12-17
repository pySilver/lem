"""A task's compaction: the summary's form before it, and the task's record and handoff after.

Claude Code takes a PreCompact hook's output as the instructions of the summary, and a
SessionStart hook's for the source `compact` as context after it (its hooks reference, read
2026-11-21). The summary takes the handoff's form. The hook reads whole files and waits on
no lock. The session runs the commands that give the state and the decisions: a decision can
change without a new state line. A review round inherits the task for the reach rule and the
load fence. Its agents get neither the task's summary instructions nor its private handoff.
"""

from lem.hooks import raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

# The line of `session.md` that names the phase its session opened in (`app.sessions.brief`).
PHASE = "phase: "


def in_review(environ: Mapping[str, str]) -> bool:
    """Both the direct round and the overlay's runner mark the review tool's children."""
    return environ.get("LEM_REVIEW") == "1"


def answer(environ: Mapping[str, str], behind: str | None) -> str:
    """The summary's instructions for a task's session; nothing for another session, or for an
    input that is no PreCompact event."""
    found = raw.event()
    if raw.text(found, "hook_event_name") != "PreCompact" or in_review(environ):
        return ""
    folder = where.task_folder(found, environ)
    if folder is None:
        return ""
    slug = folder.rpartition("/")[2]
    return instructions(slug, phase_in(folder))


def phase_in(folder: str) -> str | None:
    """The phase the task's newest session opened in, from its `session.md`."""
    try:
        brief = raw.read_bytes(f"{folder}/session.md").decode(errors="replace")
    except OSError:
        return None
    named = (line for line in brief.splitlines() if line.startswith(PHASE))
    return next((line.removeprefix(PHASE).strip() for line in named), None)


def instructions(slug: str, phase: str | None) -> str:
    """The summary's form, the handoff's."""
    of = f"task {slug}, phase {phase}" if phase else f"task {slug}"
    return (
        f"Summarize {of} under the headings of handoff.md. Settled: decisions by number "
        "and local choices with their reasons. Constraints: the limits still in force. "
        "Open. Next step. Failed: each attempt another agent could repeat and why it failed "
        "in one sentence, even after a later success. Changed files: each file not "
        "committed yet with its status, one line "
        "that names the commits of the committed work, or none when the session changed no "
        "file. Link a plan, a record or a commit by path or id; copy none of their text.\n"
    )


def restored(folder: str) -> str:
    """The commands to read the state and decisions after compaction, then the newest state
    and the contents of `handoff.md` when present."""
    slug = folder.rpartition("/")[2]
    try:
        handoff = raw.read_bytes(f"{folder}/handoff.md").decode(errors="replace")
    except OSError:
        handoff = "none in the task's folder"
    return "\n".join(
        (
            (
                f"Lem's task {slug}, after the compaction. Run `lem task show {slug}` and "
                f"`lem decisions list {slug}` before acting on the summary or handoff, even "
                "with no handoff."
            ),
            "Conflict authority: task record",
            "Apply it whatever the dates. Keep the other facts even from an older handoff.",
            "",
            "## The task now",
            "",
            newest_state(folder),
            "",
            "## handoff.md",
            "",
            handoff.strip(),
            "",
        )
    )


def newest_state(folder: str) -> str:
    """The task's status, its hold, and its newest state line, from `task.json`."""
    import json

    try:
        record = json.loads(raw.read_bytes(f"{folder}/task.json"))
    except OSError, ValueError:
        return "the task's record does not read"
    task = record.get("task") if isinstance(record, dict) else None
    if not isinstance(task, dict):
        return "the task's record holds no task"
    status = task.get("status")
    hold = kind_of(task.get("hold")) or "none"
    line = newest_line(record.get("journal"))
    return f"status: {status}; hold: {hold}; newest state line: {line}"


def kind_of(entry: object) -> object:
    """The `kind` of a record's union member, or None for anything else."""
    return entry.get("kind") if isinstance(entry, dict) else None


def newest_line(journal: object) -> str:
    """The line of the newest state entry of the journal `journal`."""
    entries = journal if isinstance(journal, list) else []
    lines = [entry.get("line") for entry in entries if kind_of(entry) == "state"]
    written = [line for line in lines if isinstance(line, str)]
    return written[-1] if written else "none written yet"
