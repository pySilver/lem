"""The parts of a feature, as the records name them: each task whose `Task.part_of` names it
(`docs/plans/2026-11-27-a-feature-in-parts.md`, section 3). The feature carries no key of its
own, so a task is a feature when a part names it. A part that went on in a resumed part, which
its feature's `after` holds too, is waited for no more: the resumed part is waited for in its
place, and no owner's word is needed for the one that was dropped. A part's pull request names
its feature, its place among the parts and the other parts with their status (`part_said`).
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from lem.records.task import Task

NONE = "none"


def parts_of(feature: Task, every: Iterable[Task]) -> tuple[Task, ...]:
    """Each task that names `feature` in `part_of`: those of its `after` in that order, then
    any other by when it opened."""
    found = [task for task in every if task.part_of == feature.slug]
    order = {slug: index for index, slug in enumerate(feature.after)}
    last = len(order)
    return tuple(
        sorted(
            found,
            key=lambda task: (order.get(task.slug, last), task.opened, task.slug),
        )
    )


def named_parts(feature: Task, named: Iterable[Task]) -> tuple[str, ...]:
    """The parts of `feature` among the tasks its `after` names, in the order of `after`:
    what tells a feature from a task with no parts, with no record read but those it names."""
    parts = {task.slug for task in named if task.part_of == feature.slug}
    return tuple(slug for slug in dict.fromkeys(feature.after) if slug in parts)


def went_on(task: Task, every: Iterable[Task]) -> frozenset[str]:
    """The tasks of `task.after` that a task also in its `after` went on from: a part of a
    feature resumed as another part, which the feature waits for in its place."""
    after = frozenset(task.after)
    return frozenset(
        one.resumed_from
        for one in every
        if one.slug in after and one.resumed_from in after
    )


def dropped_before(task: Task, tasks: Mapping[str, Task]) -> tuple[Task, ...]:
    """Each dropped task the queued `task` waits for, but one that went on in another task
    of its `after` (`went_on`)."""
    gone = went_on(task, tasks.values())
    predecessors = map(tasks.get, dict.fromkeys(task.after))
    return tuple(
        one
        for one in predecessors
        if one is not None and one.status == "dropped" and one.slug not in gone
    )


def part_said(part: Task, feature: Task, every: Iterable[Task], branch: str) -> str:
    """The line near the top of a part's pull request: its place among the parts of
    `feature` (`parts_of`, with `part` as it reads now in place of its record in `every`), the
    branch `branch` it merges into, and each other part with its status."""
    others = (task for task in every if task.slug != part.slug)
    ordered = parts_of(feature, (part, *others))
    place = [task.slug for task in ordered].index(part.slug) + 1
    count = len(ordered)
    listed = others_said(part, ordered)
    return (
        f"**Part {place} of {count} of the feature {feature.slug}**, which merges "
        f"into `{branch}`; the other parts: {listed}."
    )


def others_said(part: Task, ordered: tuple[Task, ...]) -> str:
    """Each part of `ordered` but `part`, with its status, or none."""
    listed = ", ".join(
        f"{task.slug} ({task.status})" for task in ordered if task.slug != part.slug
    )
    return listed or NONE
