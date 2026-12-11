"""The size of the pull request's body before each send of it (criterion 6 of
`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`, task 2): the merge's edit of a text over
GitHub's limit of 65,536 characters (`app/landing/merge_text.py:edited`) is refused before the
forge's call, and the text stays waiting on record, so the merge's call to the owner waits for it
(must-fix 1 of the review); the refusal of that edit says what to cut, before and after the
merge (criterion 4 of `docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`).
"""

import re
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import frame, merge_text, pr_size
from lem.app.landing.pull_identity import seen
from lem.kernel import release
from lem.kernel.errors import Refusal
from lem.model.task import merge_mark
from lem.records.holds import Blocked
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.merges import facing, opened
from unit.landing.proposals import taken
from unit.landing.worlds import BRANCH, MERGED, MOMENT, TIP
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

LIMIT = 65_536
# The form of the hold of a release (the owner's O17a): the first words of its `why`.
HOLD_FORM = re.compile(r"waits for a release of Lem after (\d+(?:\.\d+)*): ")
# The release that refused an edit, in the refusal's fix.
RUNNING = "0.4.29"


def numbers(said: str) -> set[int]:
    """Each number a sentence says, written with or without its thousands' commas."""
    return {int(one.replace(",", "")) for one in re.findall(r"\d[\d,]*\d|\d", said)}


def release_waited(record: Record) -> str | None:
    """The release that the task's hold of a release waits to be passed, read from the hold's
    form, a `Blocked` whose `why` opens with `waits for a release of Lem after VERSION:`, which
    Lem 0.4.29 reads as any block (the owner's O17a); None for another hold or none."""
    hold = record.task.hold
    if not isinstance(hold, Blocked):
        return None
    found = HOLD_FORM.match(hold.why)
    return None if found is None else found[1]


def opened_with(
    tmp_path: Path, made: Record, text: str
) -> tuple[frame.Context, LocalForge]:
    """The open task `made` on record, its pull request on the forge with `text`, the context
    of the merge's edit of that text, and the forge."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    pull = forge.open_pull(BRANCH, "main", "Fix", text)
    space = workspace(tmp_path)
    record = tasks.create(space.state, made)
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=facing(pull=seen(pull)),
    )
    return context, forge


def test_the_merge_s_edit_refused_over_the_limit_leaves_its_text_waiting(
    tmp_path: Path,
) -> None:
    # must-fix 1 of the review: the merge's call to the owner waits while a newer text waits
    # (`model/owner/merge_calls.calling`), so a refused edit leaves `text_waits` on record
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    text = "\n".join(
        f"- a line the owner wrote on the pull request, number {one:05d}"
        for one in range(1300)
    )
    pull = forge.open_pull(BRANCH, "main", "Fix", text)
    made = opened()
    alone = replace(
        made.task, autonomous=True, mode="alone", mode_since=made.task.opened
    )
    space = workspace(tmp_path)
    record = tasks.create(
        space.state, merge_mark.autonomous(replace(made, task=alone), MOMENT)
    )
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=facing(pull=seen(pull)),
    )
    with pytest.raises(Refusal):
        merge_text.edited(context, record)
    after = tasks.read(space.state, record.task.slug)
    kept = after.landing or Landing()
    assert kept.proposed is not None
    assert kept.proposed.text_waits is not None
    assert forge.edits == []
    # the text on GitHub is the owner's to cut: no hold, as before criterion 3 of
    # `docs/plans/2026-12-11-owner-refusals-hold-the-task.md`
    assert after.task.hold is None


def test_the_merge_s_edit_over_the_limit_by_lem_s_own_lines_holds_the_task_for_a_release(
    tmp_path: Path,
) -> None:
    # criterion 3 of `docs/plans/2026-12-11-owner-refusals-hold-the-task.md`: the text on
    # GitHub is short, and the lines the merge's edit needs, each decision taken for the owner,
    # are over the limit by themselves, so no cut of his makes the body fit
    decisions = tuple(
        taken(
            number,
            f"Which module holds rule {number:04d} of the export, and which case guards it",
            "a module of its own beside the export",
            "lead",
        )
        for number in range(1, 701)
    )
    made = opened()
    made = replace(made, task=replace(made.task, decisions=decisions))
    context, forge = opened_with(tmp_path, made, "**Green.**\n")
    with pytest.raises(Refusal) as refused:
        merge_text.edited(context, context.record)
    assert refused.value.code == "text"
    assert LIMIT in numbers(refused.value.why)
    after = tasks.read(context.workspace.state, made.task.slug)
    # nothing went to GitHub, the text waits, and the task waits for a release after the one
    # that refused, its status kept
    assert forge.edits == []
    proposed = (after.landing or Landing()).proposed
    assert proposed is not None
    assert proposed.text_waits is not None
    assert release_waited(after) == release.running()
    assert after.task.status == "open"


def test_the_merge_s_edit_over_the_limit_says_what_to_cut_before_and_after_the_merge() -> (
    None
):
    # the text on GitHub, the owner's lines or a body an earlier release wrote, over the limit
    long = "\n".join(
        f"- a line the owner wrote on the pull request, number {one:05d}"
        for one in range(1300)
    )
    short = "**Green.**\n"
    line = "- a line of the merge"
    lines = f"\n{line}" * 4000
    open_task, merged_task = opened(), opened(merged=MERGED)
    slug = open_task.task.slug
    # (the record, the edit's body, the lines the merge needs, whether they alone are over
    # the limit, what the why names, what the fix names); before the merge too the owner cuts
    # on GitHub: no proposal is due on an open pull request. The merge's lines alone over the
    # limit are Lem's own: the task waits for a release after the one that refused
    # (`merge_text.fits`, criterion 3 of `docs/plans/2026-12-11-owner-refusals-hold-the-task.md`)
    rows = (
        (
            open_task,
            f"{long}\n- a line",
            ("- a line",),
            False,
            pr_size.THEIRS,
            f"lem land next {slug}",
        ),
        (
            merged_task,
            f"{long}\n- a line",
            ("- a line",),
            False,
            pr_size.THEIRS,
            f"lem land merged {slug}",
        ),
        (
            open_task,
            f"{short}{lines}",
            (line,) * 4000,
            True,
            pr_size.MERGE,
            f"lem land next {slug}",
        ),
    )
    for record, body, wanted, ours, why_names, fix_names in rows:
        parts = pr_size.edited(body, wanted)
        assert pr_size.lem_over(parts) is ours
        running = RUNNING if ours else None
        refused = merge_text.refusal_of(record, (body, parts), running)
        assert refused.code == "text"
        assert {len(body), LIMIT} <= numbers(refused.why)
        assert why_names in refused.why
        assert fix_names in refused.fix
        assert (RUNNING in refused.fix) is ours
        # never the same reply again, which gives the same body and the same refusal, nor a
        # proposal, which is not due while the pull request is open or after its merge
        assert "merge-review" not in refused.fix
        assert "lem land propose" not in refused.fix
