"""The size of the pull request's body before each send of it (criteria 5 and 6 of
`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`, task 2), and the details the merge agent
reads beside the short body (criteria 3 and 4 of
`docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`).

`lem land propose` (`app/landing/propose.py:act`, with the facts only git shows given as the
gates read them) runs on a made-up record whose review lists 1,667 lowered bars in 168 files, the
counts of `main` at 2c698fcc4 from the plan of tests-cut-to-breaks-worth-catching, once with
every reason held and once with none held (each file at the head, not green; decision 4 of the
task's log): its body reaches the forge under GitHub's limit of 65,536 characters, and the pull
request opens. With every reason held, each file, a decision's story and a line the notes saw
are out of the body and in the details, which the merge agent's files name. A body over the
limit is refused before the push and the forge's call, at the proposal and at the merge's edit
of the text (`app/landing/merge_text.py:edited`), and the refusal gives the body's size, the
limit and its largest part, and at the edit what to cut.

The sizes of the made-up record: the length of a test's name (63.5 characters on average, 1,674
functions) and of a test file's path (36.8 characters on average, 162 files) were measured with
`git grep` and `git ls-tree` on 2c698fcc4 on 2026-12-11; the length of each builder's reason and
each review's sentence is an unmeasured estimate.
"""

import re
from dataclasses import dataclass
from dataclasses import replace as replace_frame
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import (
    frame,
    merge_facts,
    merge_text,
    pr_folds,
    pr_size,
    pr_stories,
    pr_text,
    propose_onto,
    propose_seen,
)
from lem.app.landing import propose as land_propose
from lem.app.landing.propose_picture import Picture
from lem.app.landing.pull_identity import seen
from lem.kernel import release
from lem.kernel.errors import Refusal
from lem.model.landing.propose_facts import Facts
from lem.model.task import merge_mark
from lem.records.holds import Blocked
from lem.records.landing.propose import Proposed
from lem.records.landing.record import Landing
from lem.records.landing.review import Finding, Named
from lem.store import tasks
from unit.landing.merges import facing, opened
from unit.landing.proposals import picked, taken
from unit.landing.worlds import (
    BRANCH,
    MERGED,
    MOMENT,
    PREPARED,
    REVIEWED,
    TIP,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from lem.model.landing import propose
    from lem.records.record import Record

LIMIT = 65_536
# The form of the hold of a release (the owner's O17a): the first words of its `why`.
HOLD_FORM = re.compile(r"waits for a release of Lem after (\d+(?:\.\d+)*): ")
# The release that refused an edit, in the refusal's fix.
RUNNING = "0.4.29"
TITLE = "test: the suite cut to the breaks worth catching"
# The builder's reason and the review's sentence: unmeasured estimates of their length.
REASON = "the owner ruled the suite cut to the breaks worth catching."
WHY = "the case guards no topic and no two-release rule, so it may go"
WHY_NOT = "the case guards a topic of the owner's, and nothing else checks it"
SEEN_LINE = (
    "- src/lem/app/landing/pr_text.py: a docstring names a path it no longer writes; "
    "cheap: a sentence of a docstring"
)


def lowered(files: int, bars: int, *, holds: bool = True) -> tuple[Named, ...]:
    """`bars` lowered bars spread over `files` test files, as many in each as they come to,
    each a deleted test whose reason the review holds, or with `holds` false holds none of."""
    paths = [f"tests/unit/landing/test_area_nr_{one:03d}.py" for one in range(files)]
    return tuple(
        Named(
            name=paths[one % files],
            what=f"`test_a_case_of_the_old_suite_that_checks_one_rule_number_{one:05d}` "
            "deleted",
            reason=REASON,
            holds=holds,
            why=WHY if holds else WHY_NOT,
        )
        for one in range(bars)
    )


def cut(files: int, bars: int) -> Record:
    """A task whose checks passed and whose one review lists the lowered bars."""
    review = replace(REVIEWED, lowered=lowered(files, bars))
    return task(**{**PREPARED, "reviews": (review,)})


def cut_not_held(files: int, bars: int) -> Record:
    """A task whose checks passed and whose one review holds none of the lowered bars: one
    must-fix for each file, in the form of step 7 of the review's prompt (task 3)."""
    found = lowered(files, bars, holds=False)
    paths = sorted({one.name for one in found})
    must = tuple(
        Finding(
            id=f"m1.{place}",
            level="must-fix",
            where=path,
            title=f"lowered bar in {path}",
            what="the review does not hold the reason of its deleted tests",
            against="over",
        )
        for place, path in enumerate(paths, start=1)
    )
    review = replace(
        REVIEWED,
        lowered=found,
        must=must,
        counts=replace(REVIEWED.counts, must_fix=len(must)),
    )
    return task(**{**PREPARED, "reviews": (review,)})


@dataclass(frozen=True)
class Proposing:
    """One `lem land propose` ready to run: its context, the forge and each body it made."""

    context: frame.Context
    forge: LocalForge
    bodies: list[str]


def proposing(
    tmp_path: Path,
    made: Record,
    monkeypatch: pytest.MonkeyPatch,
    notes: str = "none\n",
) -> Proposing:
    """`lem land propose` of the record `made`, its tip on origin, with the facts only git
    shows given as the gates read them and the build's `notes`, the picture of its explainer
    page made, and each body of the pull request it builds kept."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    space = workspace(tmp_path)
    record = tasks.create(space.state, made)
    monkeypatch.setattr(
        propose_seen, "gathered", lambda _context, _notes: Facts(notes=notes)
    )
    monkeypatch.setattr(propose_onto, "seen", lambda _context: False)
    path = tmp_path / "explainer.png"
    path.write_bytes(b"png")
    page = f".lem/state/tasks/{record.task.slug}/explainer/{TIP}/explainer.html"
    picture = Picture(path=path, tip=TIP, round=1, page=page)
    monkeypatch.setattr(land_propose, "picture_ready", lambda _context: picture)
    bodies: list[str] = []
    built = pr_text.body

    def body(record: Record, proposal: propose.Proposal, facts: Facts) -> str:
        bodies.append(built(record, proposal, facts))
        return bodies[-1]

    monkeypatch.setattr(pr_text, "body", body)
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=world(remote=TIP, remote_in_tip=True),
    )
    return Proposing(context=context, forge=forge, bodies=bodies)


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


def test_a_body_of_1667_held_bars_opens_and_the_merge_agent_reads_each_file_in_the_details(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = cut(168, 1667)
    story = picked(1, "Where the word goes", "the first line")
    made = replace(made, task=replace(made.task, decisions=(story,)))
    notes = f"none\n\n## Seen, not filed\n\n{SEEN_LINE}\n"
    run = proposing(tmp_path, made, monkeypatch, notes)
    land_propose.act(run.context, title=TITLE, notes="notes.md")
    (pull,) = run.forge.pulls.values()
    assert len(pull.body) < LIMIT
    # the merge agent's files: the body, and the details beside it
    kept = tasks.read(run.context.workspace.state, run.context.record.task.slug)
    proposed = (kept.landing or Landing()).proposed
    assert proposed is not None
    files = merge_facts.texts_of(run.context.folder, proposed)
    assert Path(files["pull_request_text"]).read_text() == pull.body
    assert "pull_request_details" in files
    details = Path(files["pull_request_details"]).read_text()
    # each file with a removed test, the fold of the checks, the decision's story and the
    # line the notes saw: in the details, and out of the body
    names = {one.name for one in lowered(168, 1667)}
    assert len(names) == 168
    told = (
        *sorted(names),
        pr_folds.opening(pr_folds.CHECKS),
        pr_stories.story_lines(story)[1],
        SEEN_LINE,
    )
    assert [one for one in told if one not in details] == []
    assert [one for one in told if one in pull.body] == []
    # a proposal of the release before, with no details: the brief names its text alone
    old = msgspec.json.decode(msgspec.json.encode(proposed))
    del old["details"]
    before = msgspec.json.decode(msgspec.json.encode(old), type=Proposed)
    assert set(merge_facts.texts_of(run.context.folder, before)) == set(files) - {
        "pull_request_details"
    }


def test_a_body_of_1667_bars_in_168_files_none_held_opens_not_green_with_each_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the case of the task's outcome: the review holds no reason, so each file is at the head
    run = proposing(tmp_path, cut_not_held(168, 1667), monkeypatch)
    land_propose.act(run.context, title=TITLE, notes="notes.md")
    (pull,) = run.forge.pulls.values()
    assert len(pull.body) < LIMIT
    names = {one.name for one in lowered(168, 1667)}
    assert all(name in pull.body for name in names)
    # not green, and the head's reasons name each file
    kept = tasks.read(run.context.workspace.state, run.context.record.task.slug)
    proposed = (kept.landing or Landing()).proposed
    assert proposed is not None
    assert proposed.green is False
    assert all(any(name in one for one in proposed.reasons) for name in names)


def test_a_body_over_the_limit_is_refused_before_the_push_and_the_send(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # far more decisions than any task had (54 at most, in the plan of
    # pull-request-text-fits-github-limit), each a line of the body; they are the record's,
    # Lem's own lines, so the body is over the limit with no line of the build's notes
    # (criterion 1 of `docs/plans/2026-12-11-owner-refusals-hold-the-task.md`)
    decisions = tuple(
        taken(
            number,
            f"Which module holds rule {number:04d} of the export, and which case guards it",
            "a module of its own beside the export",
            "lead",
        )
        for number in range(1, 701)
    )
    made = cut(300, 300)
    made = replace(made, task=replace(made.task, decisions=decisions))
    run = proposing(tmp_path, made, monkeypatch)
    state, slug = run.context.workspace.state, run.context.record.task.slug
    for _ in range(2):
        # each run reads the record as it stands, as the step does under its lock
        context = replace_frame(run.context, record=tasks.read(state, slug))
        with pytest.raises(Refusal) as refused:
            land_propose.act(context, title=TITLE, notes="notes.md")
        # the body's size, the limit, and its largest part: the decisions' fold
        size = max(map(len, run.bodies))
        assert size > LIMIT
        assert refused.value.code == "size"
        assert {size, LIMIT} <= numbers(refused.value.why)
        assert pr_folds.WITHOUT in refused.value.why
        # nothing went to GitHub, and the push was not recorded
        assert (run.forge.pulls, run.forge.bodies) == ({}, {})
        kept = tasks.read(state, slug)
        assert (kept.landing or Landing()).pushed is None
        # the task waits for a release after the one that refused, its status kept
        assert release_waited(kept) == release.running()
        assert kept.task.status == made.task.status


def test_the_merge_s_edit_of_a_text_over_the_limit_is_refused_before_the_send(
    tmp_path: Path,
) -> None:
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    text = "\n".join(
        f"- a line the owner wrote on the pull request, number {one:05d}"
        for one in range(1300)
    )
    pull = forge.open_pull(BRANCH, "main", "Fix", text)
    assert len(text) > LIMIT
    # a task that ran without the owner: the merge's edit adds the line that he reviews it
    made = opened()
    alone = replace(
        made.task, autonomous=True, mode="alone", mode_since=made.task.opened
    )
    record = merge_mark.autonomous(replace(made, task=alone), MOMENT)
    space = workspace(tmp_path)
    record = tasks.create(space.state, record)
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=facing(pull=seen(pull)),
    )
    with pytest.raises(Refusal) as refused:
        merge_text.edited(context, record)
    assert refused.value.code == "text"
    assert LIMIT in numbers(refused.value.why)
    assert "the text on GitHub" in refused.value.why
    assert (forge.edits, forge.pulls[pull.number].body) == ([], text)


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
