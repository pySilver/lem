"""The short body of the pull request and of the merge review
(`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 5, and criterion 10's part on a
body that Lem 0.4.26 wrote): the decision first, then at most five lines of results, then the
paths of the explainer pages from the repository's root, then the closed folds, with every
decision that no person took in the fold "Decided without a person", with its story, and none
dropped; a decision Lem takes after the proposal goes into that fold, and into a text of 0.4.26
under its heading, as before."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

from msgspec.structs import replace

from lem.app.landing import (
    frame,
    merge_brief,
    merge_notes,
    merge_picks,
    pr_decisions,
    pr_explainers,
    pr_stories,
    pr_text,
)
from lem.kernel.errors import Refusal
from lem.model.landing import propose, propose_careful, propose_notes
from lem.model.landing.propose_facts import Facts
from lem.records.decisions import Breaker, Taken
from lem.store import tasks
from unit.landing.merges import facing
from unit.landing.proposals import (
    FULL_NOTES,
    breaker,
    full,
    picked,
    small,
    taken,
)
from unit.landing.worlds import BASE, PROPOSED, PULL, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

WITHOUT = "<details><summary>Decided without a person</summary>"
WITH = "<details><summary>Decided with the owner</summary>"
CRITERIA_PAGE = "criteria-1.html"
MERGE_PAGE = f"{TIP}/explainer.html"
NOTES = FULL_NOTES.replace(
    "## Decisions\n\nnone",
    "## Decisions\n\n- The lead's careful call: careful, because the note reaches the export.",
)
NOTED = "- The lead's careful call: careful, because the note reaches the export."


def body_of(record: Record, facts: Facts) -> str:
    """The pull request's text of a proposal of `record`."""
    careful = propose_careful.why(record, facts)
    notes = propose_notes.parsed(facts.notes)
    assert not isinstance(notes, Refusal)
    proposal = propose.Proposal(
        push=False,
        proposed=propose.made(record, world(), careful),
        careful=careful,
        notes=notes,
    )
    return pr_text.body(record, proposal, facts)


def fold_of(lines: list[str], opening: str) -> list[str]:
    """The lines inside the fold that opens with `opening`, past each fold inside it, with
    no blank line at either end."""
    start = lines.index(opening)
    depth = 0
    for place, line in enumerate(lines[start:], start=start):
        depth += line.startswith("<details")
        depth -= line == "</details>"
        if not depth:
            inside = lines[start + 1 : place]
            assert inside[0] == inside[-1] == "", opening
            return inside[1:-1]
    raise AssertionError(opening)


def test_criterion_5_a_not_green_body_opens_with_the_decision_then_results_then_explainers() -> (
    None
):
    record = full(decisions=(picked(1, "Where the word goes", "the first line"),))
    facts = Facts(notes=NOTES, explainers=(CRITERIA_PAGE, MERGE_PAGE))
    lines = body_of(record, facts).splitlines()
    slug = record.task.slug
    assert lines[:3] == [
        "**Not green.**",
        "",
        (
            '- decision 1 was taken without the owner (Where the word goes): "the first '
            'line", by the dialectic'
        ),
    ]
    does = lines.index(
        "**What the owner does:** the merge is the owner's. The merge agent reads the "
        "change first, then the owner gets his merge question."
    )
    results = lines.index("**Results:**")
    explainers = lines.index(pr_explainers.LEAD)
    first_fold = next(
        at for at, line in enumerate(lines) if line.startswith("<details")
    )
    assert does < results < explainers < first_fold
    shown = [line for line in lines[results + 1 : explainers] if line]
    assert 1 <= len(shown) <= 5
    assert all(line.startswith("- ") for line in shown)
    assert lines[explainers + 2 : explainers + 4] == [
        f"- the criteria: `.lem/state/tasks/{slug}/explainer/criteria-1.html`",
        f"- this pull request: `.lem/state/tasks/{slug}/explainer/{TIP}/explainer.html`",
    ]
    assert not any(line.startswith("## ") for line in lines[:first_fold])
    summaries = [line for line in lines if line.startswith("<details><summary>")]
    assert [line for line in summaries if "its story" not in line] == [
        "<details><summary>The request</summary>",
        "<details><summary>Acceptance criteria</summary>",
        "<details><summary>Checks</summary>",
        WITHOUT,
        "<details><summary>Notes of the build</summary>",
    ]
    inside = fold_of(lines, WITHOUT)
    (where,) = record.task.decisions
    assert isinstance(where, Taken)
    assert inside[0] == pr_decisions.line_of(where, "agent")
    assert (
        "<details><summary>Decision 1, its story: Where the word goes</summary>"
        in inside
    )
    assert "**Why it could happen:** a split" in inside
    assert NOTED in inside
    assert NOTED not in fold_of(lines, "<details><summary>Notes of the build</summary>")


def mixed() -> tuple[Breaker | Taken, ...]:
    """A stop of the breaker and a decision of each level, some with a story."""
    return (
        breaker(1),
        taken(2, "Email the merchants", "send nothing", "owner", breaker=1),
        picked(3, "Where the word goes", "the first line"),
        taken(4, "Which module", "a new one", "lead"),
        picked(5, "Keep the empty cell?", "Yes", "lem"),
        taken(6, "Which order", "by date", "experts"),
        taken(7, "Who merges the task", "the owner", "owner", words="go alone"),
        picked(8, "The track", "standard", "gate"),
    )


def test_no_decision_leaves_the_body_on_either_track_and_each_sits_in_its_fold() -> (
    None
):
    for record, notes in (
        (full(decisions=mixed()), NOTES),
        (small(decisions=mixed()), "none\n"),
    ):
        lines = body_of(record, Facts(notes=notes)).splitlines()
        without, owners = fold_of(lines, WITHOUT), fold_of(lines, WITH)
        for found in record.task.decisions:
            if isinstance(found, Breaker):
                assert pr_decisions.breaker_line(record.task, found) in owners
                continue
            assert isinstance(found, Taken)
            line = pr_decisions.line_of(found, "agent")
            assert line in (owners if found.by == "owner" else without), line
            assert lines.count(line) == 1, line
            story = pr_stories.story_lines(found)[1]
            assert (story in lines) == (found.story is not None), story
        assert "none" not in without


def test_the_pages_are_named_by_kind_and_number_then_the_merge_page_of_the_tip(
    tmp_path: Path,
) -> None:
    pages = tmp_path / "explainer"
    (pages / TIP).mkdir(parents=True)
    (pages / ("a" * 40)).mkdir()
    for name in (
        "plan-1.html",
        "criteria-2.html",
        "criteria-1.html",
        "interview-1.html",
    ):
        (pages / name).write_text("<html></html>")
    (pages / "notes.html").write_text("<html></html>")
    (pages / ("a" * 40) / "explainer.html").write_text("<html></html>")
    assert pr_explainers.names(tmp_path, TIP) == (
        "interview-1.html",
        "criteria-1.html",
        "criteria-2.html",
        "plan-1.html",
    )
    (pages / TIP / "explainer.html").write_text("<html></html>")
    assert pr_explainers.names(tmp_path, TIP)[-1] == MERGE_PAGE
    assert pr_explainers.names(tmp_path / "none", TIP) == ()


def lem_pick(number: int, what: str = "Keep the empty cell?") -> Taken:
    """A decision Lem took for the owner, with its story."""
    return picked(number, what, "Yes", "lem")


def test_criterion_5_a_decision_after_the_proposal_goes_into_the_fold_with_its_story() -> (
    None
):
    before = full()
    body = body_of(before, Facts(notes=NOTES))
    after = full(decisions=(lem_pick(1),))
    edited = merge_notes.body_of(body, after, None)
    assert edited is not None
    lines = edited.splitlines()
    inside = fold_of(lines, WITHOUT)
    (line,) = merge_picks.lines(after)
    assert inside[0] == line
    assert "none" not in inside
    assert (
        "<details><summary>Decision 1, its story: Keep the empty cell?</summary>"
        in inside
    )
    assert inside.index(line) < inside.index(NOTED)
    later = full(decisions=(lem_pick(1), lem_pick(2, "Sort the export by date?")))
    again = merge_notes.body_of(edited, later, None)
    assert again is not None
    inside = fold_of(again.splitlines(), WITHOUT)
    second = merge_picks.lines(later)[1]
    assert inside.index(second) > inside.index(NOTED)
    assert inside[-1] == "</details>"
    assert again.count("Decision 2, its story") == 1
    assert merge_notes.body_of(again, later, None) is None


def test_criterion_10_a_body_of_0_4_26_keeps_the_rule_of_its_heading_until_its_next_proposal() -> (
    None
):
    old = "## Summary\n\nThe export.\n\n## Decisions of the build\n\nnone\n\n## Checks\n\n- passed\n"
    record = full(decisions=(lem_pick(1),))
    edited = merge_notes.body_of(old, record, None)
    assert edited is not None
    (line,) = merge_picks.lines(record)
    rows = edited.splitlines()
    assert rows[rows.index("## Decisions of the build") + 2] == line
    assert "<details>" not in edited
    proposed = body_of(record, Facts(notes=NOTES)).splitlines()
    assert line in fold_of(proposed, WITHOUT)


def context_of(tmp_path: Path) -> frame.Context:
    """A landing's context over an open task whose ports answer every look at git with
    nothing."""
    where = workspace(tmp_path)
    record = tasks.create(where.state, task("open", reads=()))
    ports = Mock()
    ports.git.merge_base.return_value = BASE
    ports.git.diff_stat.return_value = Mock(paths=())
    return frame.Context(ports=ports, workspace=where, record=record, world=facing())


def test_criterion_5_the_merge_brief_names_the_explainer_page_of_its_tip_from_the_root(
    tmp_path: Path,
) -> None:
    context = context_of(tmp_path)
    proposed = replace(PROPOSED, tip=TIP)
    assert merge_brief.explainer_line(context, TIP) == ""
    assert (
        "The explainer page"
        not in merge_brief.text_of(context, (PULL, proposed)).decode()
    )
    page = context.folder / "explainer" / TIP / "explainer.html"
    page.parent.mkdir(parents=True)
    page.write_text("<html></html>")
    shown = merge_brief.text_of(context, (PULL, proposed)).decode()
    path = f".lem/state/tasks/{context.record.task.slug}/explainer/{TIP}/explainer.html"
    assert shown.endswith(
        f"\nThe explainer page of this tip, from the repository's root: `{path}`\n"
    )
    assert str(tmp_path) not in shown.rsplit("```", 1)[1]
    assert "the explainer page's path" in merge_brief.FOLLOW
