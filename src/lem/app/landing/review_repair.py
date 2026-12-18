"""The fix builder's brief after Repair at the review's stop, also when a new session takes the
landing: the round's review, each proposed fix of its open must-fix, and the owner's note or the
line that he gave none. One answer names one builder: once a fix builder of that Repair started,
no brief is named again (`review_fix.builders`)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import review_files
from lem.kernel.envelope import Next
from lem.model.landing import review_fix, review_run
from lem.model.task import span_forms
from lem.records.landing.record import Landing
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.ports.git import Git
    from lem.records.landing.record import StopAnswer
    from lem.records.landing.review import Finding
    from lem.records.record import Record

JOB = span_forms.REVIEW_FIX_JOB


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
    """Find the report and the filed items of the Repair that is still due; None once a fix
    builder of that Repair started."""
    found = review_run.repairing(record.landing or Landing())
    if found is None or review_fix.builders(record):
        return None
    answer, review = found
    folder = places.task_folder(state, record.task.slug)
    report = review_files.report(folder, record, answer.round)
    return builder(folder / report if report else None, answer, review.must)


def builder(
    report: Path | None, answer: StopAnswer, must: tuple[Finding, ...] = ()
) -> Next:
    """The fix job with its report, the proposed fixes of the round's must-fix, the owner's
    note, and the paths the builder may remove."""
    said = [
        f"Lem could not identify the report for round {answer.round}."
        if report is None
        else "",
        *offered(must),
        noted(answer.note),
    ]
    if answer.kept_paths:
        listed = ", ".join(answer.kept_paths)
        said.append(
            f"The builder removes the items for the findings it fixes ({listed})."
        )
    paths = (str(report),) if report else ()
    why = " ".join(filter(None, said))
    return Next(act="spawn", job=JOB, paths=paths, why=why)


def offered(must: tuple[Finding, ...]) -> tuple[str, ...]:
    """The proposed fix of each must-fix of the round, by its place, when the review proposed
    one for any; a must-fix with none has its fix from the round's review."""
    if not any(one.fix for one in must):
        return ()
    fixes = "; ".join(map(fix_line, must))
    return (f"The review's proposed fixes: {fixes}.",)


def fix_line(finding: Finding) -> str:
    """One must-fix by its place, with its proposed fix or the word that it has none."""
    fix = finding.fix or "no proposed fix, read the review for it"
    return f"`{finding.where}`: {fix}"


def noted(note: str | None) -> str:
    """The owner's note on his Repair, as his own words apart from the review's text, or the
    line that he gave none."""
    if note is None:
        return "The owner gave no note."
    return f"The owner's note, his own words, which add to the fixes: {note!r}."
