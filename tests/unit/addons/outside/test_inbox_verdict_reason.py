"""The merge question of export-notes on a moved base (criteria 1, 2 and 4, step 5, of
`docs/plans/2026-12-07-merge-question-gives-the-verdict-reason.md`): it gives the merge agent's
own reason after Lem's first sentence, each reason the pull request is not green, and the move of
the base in its own last line; a read of Lem 0.4.25, which holds no reason of its verdict, names
the review file that holds it, attached, missing or beside an explainer page; and a read that
says merge, given to the owner by the landing rule, gives Lem's reason with the same last line."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.addons.inbox import body, merges, source
from lem.kernel.files import digest
from lem.model.landing import merge_said, merge_texts
from lem.model.owner.looks import Look, MergeBasis, Row
from lem.records.landing.review import Counts
from unit.addons.outside.test_inbox_explainer import (
    drafted,
    facts_of,
    here_of,
    look_of,
    made,
    page_of,
)
from unit.landing.export_notes import (
    BASE_LINE,
    COVER,
    ON_MOVED,
    REVIEW,
    SLUG,
    called,
    export_notes,
    old_call,
)
from unit.landing.verdict_reads import (
    BASE_SAYS,
    BRIEFED,
    CALL_SAYS,
    MERGE,
    OldMergeRead,
    as_lem_0_4_25,
)
from unit.landing.worlds import BASE, MOMENT, REVIEWED, TREE

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

NO_PAGE = replace(ON_MOVED, explainer=False)
# The reason of a call on a base that did not move, which names no reason it is not green.
WORTH = "Two new backlog items carry a worth that rule 6 does not allow."
SKILL = "plannotator-visual-explainer"
# `merge_reasons.NO_REASON`, written out so that this file starts on the base commit, which has
# no `merge_reasons`, and the criteria's cases fail there at their own assertions.
NO_REASON = "It gave no reason on its verdict line."


def facts(record: Record, basis: MergeBasis = ON_MOVED) -> source.RowFacts:
    """The owner's merge of export-notes, as the board server's look reads it on `basis`."""
    row = Row(kind="merge", key=f"merge:{SLUG}", task=SLUG, since=MOMENT)
    look = Look(record=record, basis=basis)
    return source.RowFacts(row=row, look=look, claude="the-session", now=MOMENT)


def test_criterion_1_the_question_gives_the_agents_reason_and_the_moved_base_last() -> (
    None
):
    found = facts(export_notes(called()))
    said = body.merge_said(found)
    assert said == (
        f"The merge agent calls the owner. {CALL_SAYS}\n\n"
        f"Not green:\n- {COVER}\n\n"
        f"{BASE_LINE}"
    )
    assert said.count(BASE_SAYS) == 1
    asked = body.question(found, None)
    assert f"The merge agent calls the owner. {CALL_SAYS}" in asked.splitlines()
    lines = asked.split("\n\n- [ ]")[0].splitlines()
    assert lines[-1] == BASE_LINE


def test_criterion_2_the_question_names_each_reason_it_is_not_green_with_no_world() -> (
    None
):
    read = replace(called(), base=BASE, base_tree=TREE, base_call=None, why=WORTH)
    found = facts(export_notes(read), replace(ON_MOVED, tree=TREE, base=BASE))
    said = body.merge_said(found)
    assert COVER not in merge_texts.reasons_now(found.look.record)
    assert said == f"The merge agent calls the owner. {WORTH}\n\nNot green:\n- {COVER}"


def test_a_must_fix_a_later_review_left_on_a_green_proposal_is_a_reason_not_green() -> (
    None
):
    later = replace(REVIEWED, attempt=2, counts=Counts(must_fix=1))
    record = export_notes(called(), reasons=())
    landing = record.landing
    assert landing is not None
    record = replace(record, landing=replace(landing, reviews=(REVIEWED, later)))
    now = merge_texts.reasons_now(record)
    assert now and all("must-fix" in one for one in now)
    said = body.merge_said(facts(record))
    lines = [f"- {one}" for one in now]
    assert said == "\n\n".join(
        (
            f"The merge agent calls the owner. {CALL_SAYS}",
            "\n".join(("Not green:", *lines)),
            BASE_LINE,
        )
    )


def test_criterion_4_a_read_of_lem_0_4_25_points_to_its_review_and_keeps_the_base_line() -> (
    None
):
    said = body.merge_said(facts(export_notes(old_call())))
    assert said == (
        "The merge agent calls the owner. Its reason is in the merge agent's review, "
        f"`{REVIEW}`.\n\n"
        f"Not green:\n- {COVER}\n\n"
        f"{BASE_LINE}"
    )
    assert said.count(BASE_SAYS) == 1


def test_a_read_with_no_reason_and_no_review_file_says_it_gave_none() -> None:
    bare = replace(old_call(), review=None)
    said = body.merge_said(facts(export_notes(bare)))
    assert said.startswith(f"The merge agent calls the owner. {NO_REASON}\n\n")
    assert said.endswith(BASE_LINE)


def test_criterion_4_the_review_named_in_the_question_is_attached_or_missing_above_it(
    tmp_path: Path,
) -> None:
    record = export_notes(old_call())
    here = here_of(tmp_path, record)
    found = facts_of(look_of(record, NO_PAGE))
    missing = drafted(here, found)
    pointer = f"Its reason is in the merge agent's review, `{REVIEW}`."
    assert f"The merge agent calls the owner. {pointer}" in missing.body.splitlines()
    assert any(
        line.startswith(f"Missing: the merge agent's review, `{REVIEW}`, because")
        for line in missing.body.splitlines()
    )
    (here.folder(SLUG) / REVIEW).write_text("Verdict: call.\n", encoding="utf-8")
    attached = drafted(here, found)
    lines = attached.body.splitlines()
    named = lines.index(f"Attached: the merge agent's review, `{REVIEW}`.")
    assert named < lines.index(f"The merge agent calls the owner. {pointer}")
    assert lines.index(BASE_LINE) > named
    assert BASE_SAYS not in attached.body.replace(BASE_LINE, "")


@pytest.fixture
def skill(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home whose Claude Code loads the explainer's skill."""
    home = tmp_path / "home"
    found = home / ".claude" / "skills" / SKILL / "SKILL.md"
    found.parent.mkdir(parents=True)
    found.write_text("# the skill\n", encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    return home


@pytest.mark.usefixtures("skill")
def test_criterion_4_the_review_stays_named_by_its_file_beside_an_explainer_page(
    tmp_path: Path,
) -> None:
    record = export_notes(old_call())
    here = here_of(tmp_path, record)
    (here.folder(SLUG) / REVIEW).write_text("Verdict: call.\n", encoding="utf-8")
    made(here, SLUG)
    found = facts_of(look_of(record, ON_MOVED))
    payload = drafted(here, found)
    lines = payload.body.splitlines()
    review = lines.index(f"Attached: the merge agent's review, `{REVIEW}`.")
    page = next(index for index, line in enumerate(lines) if "explainer page" in line)
    assert review < page
    assert page_of(here, SLUG) in payload.attachments
    pointer = f"Its reason is in the merge agent's review, `{REVIEW}`."
    assert f"The merge agent calls the owner. {pointer}" in lines


def test_a_safe_read_that_says_merge_given_to_the_owner_gives_lems_reason_and_the_base() -> (
    None
):
    land = replace(ON_MOVED, land="owner")
    merged = merge_said.answered(BRIEFED, MERGE, moved=True)
    found = facts(export_notes(merged, reasons=()), land)
    said = body.merge_said(found)
    review = merges.review_of(found)
    assert review is not None and review.why is not None
    assert said == f"The merge is the owner's: {review.why}\n\n{BASE_LINE}"
    assert BASE_SAYS not in review.why
    old = facts(export_notes(as_lem_0_4_25(merged), reasons=()), land)
    copy = merges.review_of(old)
    assert copy is not None
    assert body.merge_said(old) == said
    # The copy as Lem 0.4.25 made it, of its own struct, which has no `verdict_why`.
    before = msgspec.json.decode(msgspec.json.encode(copy), type=OldMergeRead)
    assert merges.identity(copy) == digest(msgspec.json.encode(before))
