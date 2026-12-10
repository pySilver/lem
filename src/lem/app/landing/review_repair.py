"""The fix builder's brief after Repair, also when a new session takes the landing."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import review_files
from lem.kernel.envelope import Next
from lem.model.landing import review_fix, review_run
from lem.records.landing.record import Landing
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.ports.git import Git
    from lem.records.landing.record import StopAnswer
    from lem.records.record import Record

JOB = "the fix of a review's findings"


def gathered(git: Git, path: Path, record: Record, world: World) -> World:
    """Check whether a reset or clean rebase kept the stopped change, even after archival."""
    landing = record.landing
    if landing is None or world.tip is None:
        return world
    found = review_run.repairing(landing)
    if found is None:
        return world
    answer, review = found
    if (
        review_fix.unchanged(landing, world, review)
        or git.tip(path, review.tip) is None
    ):
        return world
    tree = (
        git.merge_tree(path, world.base, review.tip)
        if world.base_in_tip
        else git.tree(path, review.tip)
    )
    # A refused merge may have left its own item files on the branch.
    if tree == world.tree or (
        isinstance(tree, str)
        and answer.kept_paths
        and frozenset(answer.kept_paths).issuperset(
            git.changed_paths(path, tree, world.tip)
        )
    ):
        return replace(world, repair_same=True)
    return world


def following(state: Path, record: Record) -> Next | None:
    """Find the report and the filed items of the Repair that is still due."""
    found = review_run.repairing(record.landing or Landing())
    if found is None:
        return None
    answer, _ = found
    folder = places.task_folder(state, record.task.slug)
    report = review_files.report(folder, record, answer.round)
    return builder(folder / report if report else None, answer)


def builder(report: Path | None, answer: StopAnswer) -> Next:
    """The fix job with its report and the paths the builder may remove."""
    why = (
        f"Lem could not identify the report for round {answer.round}."
        if report is None
        else ""
    )
    if answer.kept_paths:
        listed = ", ".join(answer.kept_paths)
        why = f"{why} The builder removes the items for the findings it fixes ({listed}).".strip()
    paths = (str(report),) if report else ()
    return Next(act="spawn", job=JOB, paths=paths, why=why or None)
