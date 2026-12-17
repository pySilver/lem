"""`session.md`: the first read of a task's new session, in the task's folder.

Its first line names `prompts/session.md` by its place under the root that `lem version` prints,
never by the folder of the Lem that wrote it: the plugin's folder changes with each update, and
a session reads the texts of the Lem whose `lem` it runs. A session that Lem launched with the
standing texts in its system prompt (`harness/claude-code/system-prompt.md`) takes that copy
instead, and its header checks that copy against `lem version`. The lines after it are the
facts the session starts from; `phase:` is also what the PreCompact hook reads
(`hooks/precompact.py`).
`read first:` names the record and the handoff for a session that a hand-over opened, so that
its first text says where the task stands. `feature:` says that the task is a part of a feature,
or a feature in parts with its parts, so that the session reads the feature's stage
(`stages/feature.md`) from a fact and not from words of the ask. The session of a task whose
record does not read gets `read first:` with the stage of the repair (and the handoff, after a
hand-over), and `record unread:` with the refusal's words, from no read of the record.
"""

from typing import TYPE_CHECKING

from lem.app.sessions.handoff import HANDOFF
from lem.app.tasks import parts
from lem.kernel import files
from lem.store import guard

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.task import Task

BRIEF = "session.md"
# Why a session opens when the session before it handed the task over: at a change of phase or
# the owner's hand off, and `update`, the hand-over of a session whose plugin folder an update
# removed, which Lem 0.4.32 and before also made after an update (`handing.py`).
HANDED = frozenset(("handoff", "update"))
# The stage a session reads when the task's record does not read.
RECORD_STAGE = "`skills/lem/stages/record.md`"
FIRST = (
    "Follow `skills/lem/prompts/session.md`: when your system prompt holds it below the "
    "header `# Lem's standing texts`, that copy is the read; otherwise read it in the folder "
    "that `lem version` prints as `root`. When `lem version` fails, stop and say that `lem` "
    "is not on the PATH, with `lem doctor` as the check."
)


def write(folder: Path, facts: Mapping[str, str]) -> Path:
    """Write the brief of the task in `folder`, whole, with its `facts` one a line; its path."""
    lines = (f"{name}: {fact}" for name, fact in facts.items())
    text = "\n".join((FIRST, "", *lines, ""))
    path = folder / BRIEF
    guard.writable(folder.parents[1])
    files.write_whole(path, text.encode())
    return path


def feature_line(state: Path, task: Task) -> str | None:
    """The line `feature:` of a part (its feature) or of a feature (its parts), read from the
    records its `after` names alone; None for a task with no parts."""
    if task.part_of is not None:
        return f"a part of {task.part_of}"
    found = parts.kept(state, task)
    if not found:
        return None
    joined = ", ".join(found)
    return f"{task.slug}, in parts: {joined}"


def placed(here: Here, slug: str, phase: str, why: str) -> dict[str, str]:
    """The lines every brief holds: the task, its phase and why it opened, the task's folder,
    main checkout and worktree."""
    worktree = here.worktree(slug)
    return {
        "task": slug,
        "phase": phase,
        "opened because": why,
        "task directory": str(here.folder(slug)),
        "main checkout": str(here.where.checkout),
        "worktree": str(worktree) if worktree else "none yet",
    }


def unread_facts(
    here: Here, slug: str, phase: str, why: str, said: str
) -> dict[str, str]:
    """The lines of the brief of a task whose record this Lem cannot read: the lines every
    brief holds, the stage the session reads first, then the handoff for a session that a
    hand-over opened, and the refusal's words `said`."""
    found = placed(here, slug, phase, why)
    handoff = here.folder(slug) / HANDOFF
    handed = f"; then the handoff, {handoff}" if why in HANDED else ""
    found["read first"] = (
        f"{RECORD_STAGE} in the folder that `lem version` prints as `root`: the record of "
        f"{slug} does not read, and the session repairs it before any other step. "
        f"After repair, `lem task show {slug}` and `lem decisions list {slug}`{handed}"
    )
    found["record unread"] = said
    return found


def facts(here: Here, task: Task, phase: str, why: str) -> dict[str, str]:
    """The lines of the brief after its first: the lines every brief holds; for a session
    that a hand-over opened, what it reads first; and for a feature or a part the line
    `feature:`."""
    found = placed(here, task.slug, phase, why)
    if why in HANDED:
        handoff = here.folder(task.slug) / HANDOFF
        found["read first"] = (
            f"the record, `lem task show {task.slug}` and `lem decisions list {task.slug}`, "
            f"then the handoff, {handoff}"
        )
    feature = feature_line(here.where.state, task)
    if feature is not None:
        found["feature"] = feature
    return found
