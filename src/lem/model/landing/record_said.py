"""The answer of `lem land next SLUG --record` in plain words, its `say`: the task's state,
whether anything blocks it (a hold, the forge's conflict, an end of the checks that holds it), the
refusal of its merge on record, what comes next and who takes it, the base it was read on, how
long ago the board's server last looked, and whether anything is needed from the owner. What holds
the landing, and whether the owner's word is needed, is `record_held.py`.

For example: "export-notes waits to merge, and nothing blocks it; its session starts a new round:
it rebases the branch and runs the checks again, on base `d4e5f6a`, the newest base on record; Lem
looked 2 minutes ago (20:41 UTC); nothing is needed from the owner."
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.landing import fixed, record_held

if TYPE_CHECKING:
    from lem.model.landing.on_record import Known
    from lem.model.landing.record_status import Job, Looked, Standing

# What the task's state is, by its status.
STATES = MappingProxyType(
    {
        "open": "waits to merge",
        "landing": "is in its landing",
        "ready": "is ready to land",
        "landed": "landed",
    }
)
# What each step does, in plain words, after the one who takes it.
STEPS = MappingProxyType(
    {
        "start": "starts a new round: it rebases the branch and runs the checks again",
        "base": "rebases the branch on the base",
        "checks": "runs the checks",
        "polish": "runs the polish pass",
        "read": "starts the review",
        "file": "files the findings of the review",
        "explainer": "makes the explainer page",
        "propose": "proposes the change in its pull request",
        "merge-review": "starts the merge agent's read",
        "gap": "starts the builder of the gap the merge agent named",
        "repair": "starts the builder of the owner's repair at the merge",
        "merge": "merges it",
        "merged": "books the merge that GitHub's merge queue took",
        "clean": "cleans up the task",
        "stop": "puts the review's stop back",
        "review-fix": "starts the builder that repairs the review's must-fix",
    }
)
# The record that names a base, in plain words.
SOURCES = MappingProxyType(
    {
        "checks": "a run of the checks",
        "merge read": "a read of the merge agent",
        "merge agent": "a start of the merge agent",
        "rebase": "the rebase",
        "wake": "a wake of the session",
    }
)
WHO = MappingProxyType(
    {"session": "its session", "server": "the board's server", "owner": "the owner"}
)
MINUTE = 60
HOUR = 3600


def said(found: Standing) -> str:
    """The answer in plain words, one sentence."""
    parts = (
        state(found),
        record_held.refusal(found),
        following(found),
        overdue(found),
        looked(found.looked),
        needed(found),
    )
    sentence = "; ".join(part for part in parts if part)
    return f"{sentence}."


def overdue(found: Standing) -> str | None:
    """The line of a run of the checks that takes longer than the last passed run, without the
    task's name before it."""
    line = found.overdue_say
    return None if line is None else line.removeprefix(f"{found.task}: ")


def state(found: Standing) -> str:
    """The task's state, and what blocks it."""
    named = STATES.get(found.status, f"is {found.status}")
    return f"{found.task} {named}, and {blocked(found)}"


def blocked(found: Standing) -> str:
    """What blocks the task: its hold, the forge's conflict, or the end of the checks that holds
    it with no job at work."""
    if found.hold_line is not None:
        line = found.hold_line.rstrip(".")
        return f"its hold blocks it: {line}"
    if found.conflict:
        proposed = record_held.short(found.tip)
        return f"GitHub calls its pull request conflicting at `{proposed}`"
    end = found.end
    if end is None or found.job is not None:
        return "nothing blocks it"
    tip = record_held.short(end.tip)
    if end.outcome == fixed.STOP:
        return f"the owner stopped the checks on {tip}, which holds it"
    return f"the last run of the checks on {tip} ended {end.outcome}, which holds it"


def following(found: Standing) -> str:
    """What comes next and who takes it: the job at work, else the due step, on the base it was
    read on."""
    if found.job is not None:
        work = f"{working(found.job)}{newest(found)}"
        return f"{work}: its end or the board's server wakes its session"
    held = record_held.held(found)
    if held is not None:
        return held
    if found.actor is None:
        return f"nothing is due from anyone now: {found.why}"
    who, step = WHO[found.actor], does(found.step)
    taken = f"{who} {step}{based(found)}"
    return f"{taken}, as the record names it" if found.record_step else taken


def does(step: str) -> str:
    """What the step does, in plain words."""
    return STEPS.get(step, f"takes the step {step}")


def working(job: Job) -> str:
    """The job at work, in plain words."""
    if job.kind == "builder":
        return f"a builder of the task works now ({job.name})"
    if job.kind == "checks":
        return "its checks run now"
    if job.kind == "step":
        return f"its step {job.name} runs now"
    return "the merge agent reads the change now"


def based(found: Standing) -> str:
    """The base the step was read on, and the newer base a later record names."""
    known, moved = found.base, found.moved
    if known is None:
        return "" if moved is None else f", on base {named(moved)}"
    base = record_held.short(known.base)
    if moved is None:
        return f", on base `{base}`, the newest base on record"
    return (
        f", as read on base `{base}`; since then the base moved to {named(moved)}, "
        "and the step may be another on it"
    )


def newest(found: Standing) -> str:
    """The newest base on record, of either kind."""
    known = found.moved or found.base
    if known is None:
        return ""
    return f", on base `{record_held.short(known.base)}`, the newest base on record"


def named(known: Known) -> str:
    """A base commit and the record that names it."""
    source = SOURCES[known.source]
    return f"`{record_held.short(known.base)}`, which {source} names"


def looked(look: Looked) -> str:
    """How long ago the board's server last looked, and what that look saw."""
    if look.said is not None:
        return f"Lem could not read its last look: {look.said}"
    if look.at is None or look.seconds is None:
        return "no look of Lem's at the pull requests is on record"
    clock = look.at.strftime("%H:%M")
    when = f"{ago(look.seconds)} ({clock} UTC)"
    if look.of == "pull":
        return f"Lem looked {when}"
    return f"no look on record saw its pull request; Lem's last look was {when}"


def ago(seconds: int) -> str:
    """Seconds ago in the words a person reads: `40 seconds ago`, `2 minutes ago`."""
    if seconds < MINUTE:
        return plural(seconds, "second")
    if seconds < 2 * HOUR:
        return plural(seconds // MINUTE, "minute")
    return plural(seconds // HOUR, "hour")


def plural(count: int, unit: str) -> str:
    """`count` of `unit` ago."""
    ending = "" if count == 1 else "s"
    return f"{count} {unit}{ending} ago"


def needed(found: Standing) -> str:
    """Whether anything is needed from the owner: his answer to his hold, or his word."""
    if not found.owner:
        return "nothing is needed from the owner"
    if found.hold == "owner":
        return "the owner's answer is needed"
    maybe = "may be" if found.hold is None and found.moved is not None else "is"
    return f"the owner's word {maybe} needed"
