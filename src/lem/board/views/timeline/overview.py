"""The overview that opens Timeline (criterion 1 of
`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`), in the shared part of the three tabs
(`inputs/task/glance.py`): the verdict line says where the task stands and how long it took
(`Landed after 7h 28m`), and the strip of steps gives the time of each part of the task, from the
stages the chart draws as bands (`stages.py`): the criteria, the build, the queue, the checks and
the review, the pull request, and the task's end. The events that explain the chart stand under
the chart, and every other event is in their fold (`explains.py`)."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs.clock import length, stamp
from lem.board.inputs.task.glance import Glance, Step
from lem.board.views.timeline import shares, stages

if TYPE_CHECKING:
    from lem.board.views.standing import Standing
    from lem.board.views.timeline.frame import Frame
    from lem.board.views.world import Clock
    from lem.records.record import Record

ID = "tl-overview"
# A part of the task by the key of its stages; every stage of a plan's build (the plan, each
# task of it, the build after them) is the build.
PARTS = MappingProxyType(
    {
        "criteria": "Criteria",
        "investigation": "Investigation",
        "change": "The change",
        "queued": "Queue",
        "checks": "Checks and review",
        "pr": "Pull request",
    }
)
BUILD = "Plan and build"


def glance(record: Record, standing: Standing, frame: Frame, clock: Clock) -> Glance:
    """The overview of the task's time."""
    return Glance(
        id=ID,
        look=standing.look,
        icon=standing.icon,
        verdict=verdict(standing, frame),
        steps=steps(record, standing, frame, clock),
    )


def verdict(standing: Standing, frame: Frame) -> str:
    """`Landed after 7h 28m`, or, while the task runs, `Building now, 2h 05m so far`."""
    whole = length(shares.whole_of(frame))
    if frame.ended:
        return f"{standing.label} after {whole}"
    return f"{standing.label} now, {whole} so far"


def steps(
    record: Record, standing: Standing, frame: Frame, clock: Clock
) -> tuple[Step, ...]:
    """Each part of the task in the order it began, with the time its stages took, and the
    task's end once it ended."""
    held, live = parts(record, frame)
    found = [step(part, held, standing, live=live) for part in held]
    if frame.ended:
        found.append(end(standing, frame, clock))
    return tuple(found)


def parts(record: Record, frame: Frame) -> tuple[dict[str, float], str]:
    """The seconds each part of the task took, in the order the parts began, and the part that
    runs now ("" with none)."""
    held: dict[str, float] = {}
    live = ""
    for stage in stages.stages(record, frame):
        part = PARTS.get(stage.key, BUILD)
        took = stage.end - stage.start
        held[part] = held.get(part, 0) + took.total_seconds()
        live = part if stage.live else live
    return held, live


def step(part: str, held: dict[str, float], standing: Standing, *, live: str) -> Step:
    """A part of the task: done, or the one that runs now (`live`) in the look of its state."""
    took = length(held[part])
    if part == live:
        sub = f"now · {took}"
        return Step(label=part, sub=sub, look=standing.look, icon=standing.icon)
    return Step(label=part, sub=took, look="done", icon="check")


def end(standing: Standing, frame: Frame, clock: Clock) -> Step:
    """The task's end: its state, and when."""
    at = stamp(frame.end, clock.now, clock.zone)
    return Step(label=standing.label, sub=at, look=standing.look, icon=standing.icon)
