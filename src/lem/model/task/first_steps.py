"""The steps a task's first line names, by the path its read named (`Shape.then`): the fast
track, an interview, a lead with no interview, or an investigation first; and what waits for
the owner on each (`compose_opening_line` on `main`). On the fast track that is its one line
before the builder (`skills/lem/stages/start.md`, step 4), until the record holds his answer."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.decisions import marks
from lem.model.owner.sentences import folded
from lem.model.task.first_words import correction
from lem.records.decisions import Taken
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.task.first_line import Line
    from lem.model.task.first_words import Words
    from lem.records.task import Task

FAST_STEPS = "Fast track: one builder, the checks, one read, then the pull request."
CAREFUL_STEPS = (
    "Fast track, careful by your word: one builder, the checks, the full review, "
    "then the pull request, which calls you for your merge."
)
NOTHING = "Nothing waits for you."
ONE_LINE = (
    "One question to you comes before the builder starts: go, the standard track, "
    "or careful."
)
CRITERION_FIRST = "Its criterion waits for your yes before the builder starts."
YES_FIRST = (
    "Someone else wrote the request, so its criterion waits for your yes before the "
    "builder starts."
)
NOT_APPROVED = (
    "Nothing waits for you but the pull request, which calls you: you did not approve "
    "its criterion."
)
READ = "a lead writes acceptance criteria, and the personas read them."
READ_YES = "a lead writes acceptance criteria, the personas read them, and they wait for your yes."
# The statuses before a builder starts: someone else's criterion waits for his yes there.
BEFORE_BUILDER = frozenset(("queued", "shaping"))


def standard(line: Line) -> str:
    """The standard track, with the plan he asked for; after a wait, its steps come then."""
    said = "Standard track:"
    if line.task.plan_only:
        said = "Standard track, because you asked for its plan:"
    return said.replace("Standard", "Then the standard", 1) if line.task.after else said


def after_that(line: Line) -> str:
    """What comes after the criteria: the plan he asked for, or the pull request."""
    if line.task.plan_only:
        return "After that a lead writes the plan and stops for you to read it."
    return "After that it runs to the pull request without you."


def fast(line: Line, named: str | None) -> Words:
    """The fast track's steps, what waits for him on it, and that his words correct the read."""
    steps = CAREFUL_STEPS if line.task.owner_careful else FAST_STEPS
    if line.task.after:
        steps = steps.replace("Fast", "Then the fast", 1)
    wait = waits_for_him(line)
    if line.task.owner_careful and wait == NOTHING:
        wait = None
    return (steps, wait, correction(named))


def waits_for_him(line: Line) -> str | None:
    """Give what waits for the owner on the fast track. His approval of another person's
    criterion clears its hold, and this says that nothing waits, also when the fast line is
    still to ask: `stages/start.md`, step 4, writes the hold of that line only later, and
    under it the task has no first line (`first_line.line_of`). A task queued by his order
    says what it waits for instead."""
    task = line.task
    approvals = task.criteria.approvals
    his = bool(approvals) and approvals[-1].by == "owner"
    if line.shape.someone_else and not his:
        # an approval without him (`--alone`) lets a builder start in any status
        before = not approvals and task.status in BEFORE_BUILDER
        return YES_FIRST if before else NOT_APPROVED
    if isinstance(task.hold, OwnerHold) and task.hold.on == "criteria":
        return CRITERION_FIRST
    if task.after and task.order is not None:
        return None
    return NOTHING if line.shape.someone_else or answered(task) else ONE_LINE


def answered(task: Task) -> bool:
    """Whether the record holds his answer to the fast track's one line: his careful word, or
    a decision of his on whether the task is careful (`stages/start.md`, step 4)."""
    if task.owner_careful is not None:
        return True
    return any(
        isinstance(taken, Taken)
        and taken.by == "owner"
        and folded(taken.what) == marks.CAREFUL
        for taken in task.decisions
    )


def interview(line: Line, named: str | None) -> Words:
    """The standard track with an interview: in this session, or in the task's own."""
    now = "" if line.task.after else " now"
    here = "in its own session" if named else "here"
    return (
        f"{standard(line)} an interview {here}{now}, then acceptance criteria for your yes.",
        after_that(line),
        correction(named),
    )


def lead(line: Line, named: str | None) -> Words:
    """The standard track with no interview, and what says what is wanted in its place."""
    track = standard(line).rstrip(":")
    read = READ_YES if line.shape.someone_else else READ
    return (
        f"{track}, with no interview, since {line.stands_in} says what is wanted: {read}",
        after_that(line),
        correction(named),
    )


def investigation(line: Line, named: str | None) -> Words:
    """An investigator first, with no track: the answer to a question, or the cause of a bug
    and the call that follows it; another session speaks of the task's own."""
    investigator = "Then an investigator" if line.task.after else "An investigator"
    teller = "Then its session tells you" if named else "Then I tell you"
    found = line.task.investigation
    if line.shape.type == "question" or (
        found is not None and found.kind == "question"
    ):
        return (f"{investigator} finds the answer first.", f"{teller} the answer.")
    return (
        f"{investigator} finds the cause first.",
        f"{teller} what it found: the fast track, the standard track, or no bug.",
    )


STEPS: MappingProxyType[str, Callable[[Line, str | None], Words]] = MappingProxyType(
    {"fast": fast, "interview": interview, "lead": lead, "investigation": investigation}
)


def steps(line: Line, named: str | None) -> Words:
    """The steps of the path the read named."""
    return STEPS[line.then](line, named)
