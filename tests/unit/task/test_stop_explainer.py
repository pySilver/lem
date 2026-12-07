"""A safety stop and a plan to read carry their explainer page (task 3 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, criteria 3, 8 and 10).

`lem decisions breaker` and `lem task plan-waits` take `--explainer NAME`, the name `lem task
explainer` printed, and refuse a stop with no page, a page of another kind and a page that is not
in the task's folder (`explainer-missing`), writing nothing then. The record names the page it
took: the `Breaker` decision, or the `OwnerHold` of the plan's wait, a key beside the old ones. A
plan that waits keeps the first page it took (decision 21): the same name again is no change,
another name is refused (`explainer-taken`). When the skill that makes the page is not where Claude
Code reads it, each command blocks the task instead, says `blocked: true` and `lem doctor`, keeps
`breaker.md` and `handoff.md` where they are, and the owner's go on lifts the block. A resume of a
task dropped at its breaker carries the pages of the task's own kinds, not the merge pages."""

from typing import TYPE_CHECKING

import msgspec

from fakes.command import lem
from lem.app.tasks import carry
from lem.records.decisions import Breaker
from lem.records.holds import Blocked, BreakerHold, OwnerHold
from lem.records.work import Plan
from lem.store import places
from unit.task import stops
from unit.task.spaces import made, read, refusal, result, said, workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "gift-note-in-export"
PLAN = Plan(path="docs/plans/2026-12-07-gift-note-in-export.md", tasks=2)
SUMMARY = "The plan adds the gift note to the export in 2 tasks.\n"
BREAKER = ("decisions", "breaker", SLUG, "--cause", "criteria")


def building(tmp_path: Path) -> places.Workspace:
    """A workspace whose task builds, with the breaker's document and its handoff written."""
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="building")
    stops.documents(where, SLUG)
    return where


def planned(tmp_path: Path) -> places.Workspace:
    """A workspace whose task is planned, with its plan on record."""
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="planned", plan=PLAN)
    return where


def plan_waits(where: places.Workspace, *named: str) -> tuple[str, ...]:
    """The words of `lem task plan-waits`, with the lead's summary and `named` after them."""
    path = where.checkout.parent / "summary.md"
    path.write_text(SUMMARY, encoding="utf-8")
    return ("task", "plan-waits", SLUG, "--summary", str(path), *named)


def summary_copy(where: places.Workspace) -> Path:
    """The summary's copy in the task's folder."""
    return places.task_folder(where.state, SLUG) / "plan-summary.md"


def test_criterion_3_safety_stop_1_is_refused_without_its_page_and_stops_with_breaker_1_html(
    tmp_path: Path,
) -> None:
    where = building(tmp_path)
    stops.installed(where)
    folder = places.task_folder(where.state, SLUG)
    before = read(where, SLUG)
    refused = refusal(lem(*BREAKER, cwd=where.checkout))
    assert refused["code"] == "explainer-missing"
    assert "lem task explainer gift-note-in-export --kind breaker" in refused["fix"]
    assert read(where, SLUG) == before
    assert (folder / "breaker.md").is_file()
    name = stops.page(where, SLUG, "breaker")
    assert name == "breaker-1.html"
    ran = lem(*BREAKER, "--explainer", name, cwd=where.checkout)
    assert ran.code == 0, ran
    task = read(where, SLUG).task
    (breaker,) = task.decisions
    assert isinstance(breaker, Breaker)
    assert (breaker.id, breaker.explainer) == (1, "breaker-1.html")
    assert isinstance(task.hold, BreakerHold)
    assert result(ran)["explainer"] == "breaker-1.html"


def test_a_safety_stop_refuses_a_page_of_another_kind_and_a_page_that_is_not_there(
    tmp_path: Path,
) -> None:
    where = building(tmp_path)
    stops.installed(where)
    other = stops.page(where, SLUG, "criteria")
    before = read(where, SLUG)
    for name in (other, "breaker-7.html", "../breaker.md"):
        refused = refusal(lem(*BREAKER, "--explainer", name, cwd=where.checkout))
        assert refused["code"] == "explainer-missing", name
        assert read(where, SLUG) == before


def test_criterion_8_with_no_skill_the_safety_stop_blocks_the_task_and_keeps_its_documents(
    tmp_path: Path,
) -> None:
    where = building(tmp_path)
    folder = places.task_folder(where.state, SLUG)
    ran = lem(*BREAKER, cwd=where.checkout)
    assert ran.code == 0, ran
    assert result(ran)["blocked"] is True
    task = read(where, SLUG).task
    hold = task.hold
    assert isinstance(hold, Blocked)
    assert hold.why == (
        "the page of the breaker's stop cannot be made: the skill "
        "plannotator-visual-explainer is not installed"
    )
    assert "lem doctor" in hold.fix
    assert 'lem task move gift-note-in-export building --line "go on"' in hold.fix
    assert task.decisions == ()
    assert (folder / "breaker.md").read_text(encoding="utf-8") == stops.DOCUMENT
    assert (folder / "handoff.md").read_text(encoding="utf-8") == stops.HANDOFF
    assert said(ran).startswith(f"{SLUG} is blocked: {hold.why}. Fix: run lem doctor")
    go_on = ("task", "move", SLUG, "building", "--line", "go on")
    assert lem(*go_on, cwd=where.checkout).code == 0
    assert read(where, SLUG).task.hold is None


def test_criterion_3_the_plan_does_not_wait_without_its_page_and_its_hold_names_plan_1_html(
    tmp_path: Path,
) -> None:
    where = planned(tmp_path)
    stops.installed(where)
    before = read(where, SLUG)
    refused = refusal(lem(*plan_waits(where), cwd=where.checkout))
    assert refused["code"] == "explainer-missing"
    assert read(where, SLUG) == before
    assert not summary_copy(where).exists()
    name = stops.page(where, SLUG, "plan")
    ran = lem(*plan_waits(where, "--explainer", name), cwd=where.checkout)
    assert ran.code == 0, ran
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert (hold.on, hold.explainer) == ("plan", "plan-1.html")
    assert summary_copy(where).read_text(encoding="utf-8") == SUMMARY


def test_decision_21_a_plan_that_waits_keeps_its_first_page_and_refuses_another(
    tmp_path: Path,
) -> None:
    where = planned(tmp_path)
    stops.installed(where)
    first = stops.page(where, SLUG, "plan")
    assert lem(*plan_waits(where, "--explainer", first), cwd=where.checkout).code == 0
    waiting = read(where, SLUG)
    again = lem(*plan_waits(where, "--explainer", first), cwd=where.checkout)
    assert again.code == 0, again
    assert read(where, SLUG) == waiting
    second = stops.page(where, SLUG, "plan")
    refused = refusal(
        lem(*plan_waits(where, "--explainer", second), cwd=where.checkout)
    )
    assert refused["code"] == "explainer-taken"
    assert "explainer/plan-1.html" in refused["why"]
    assert refused["fix"].startswith("run this again with --explainer plan-1.html")
    assert read(where, SLUG) == waiting


def test_criterion_8_with_no_skill_the_plan_blocks_the_task_until_the_owners_go_on(
    tmp_path: Path,
) -> None:
    where = planned(tmp_path)
    ran = lem(*plan_waits(where), cwd=where.checkout)
    assert ran.code == 0, ran
    assert result(ran)["blocked"] is True
    task = read(where, SLUG).task
    hold = task.hold
    assert isinstance(hold, Blocked)
    assert hold.why == (
        "the page of the plan's read cannot be made: the skill "
        "plannotator-visual-explainer is not installed"
    )
    assert "lem doctor" in said(ran)
    assert task.status == "planned"
    go_on = ("task", "move", SLUG, "planned", "--line", "go on")
    assert lem(*go_on, cwd=where.checkout).code == 0
    assert read(where, SLUG).task.hold is None


OLD_HOLD = (
    b'{"kind":"owner","on":"plan","line":"the owner reads the plan",'
    b'"since":"2026-11-25T10:00:00Z","place":"session"}'
)
OLD_BREAKER = (
    b'{"kind":"breaker","id":1,"at":"2026-11-25T10:00:00Z","cause":"criteria",'
    b'"what":"The table","document":"breaker-1.md","handoff":"handoff.md"}'
)


def test_criterion_10_a_hold_and_a_breaker_of_0_4_26_read_and_the_new_ones_keep_their_keys() -> (
    None
):
    old_hold = msgspec.json.decode(OLD_HOLD, type=OwnerHold)
    assert old_hold.explainer is None
    old_breaker = msgspec.json.decode(OLD_BREAKER, type=Breaker)
    assert old_breaker.explainer is None
    for old, new in (
        (OLD_HOLD, msgspec.structs.replace(old_hold, explainer="plan-1.html")),
        (OLD_BREAKER, msgspec.structs.replace(old_breaker, explainer="breaker-1.html")),
    ):
        before = msgspec.json.decode(old)
        written = msgspec.json.decode(msgspec.json.encode(new))
        assert {key: written[key] for key in before} == before


def test_criterion_10_a_plan_that_waits_since_0_4_26_takes_no_page_for_its_message_that_went(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    old = msgspec.json.decode(OLD_HOLD, type=OwnerHold)
    made(where, SLUG, status="planned", plan=PLAN, hold=old)
    stops.installed(where)
    name = stops.page(where, SLUG, "plan")
    refused = refusal(lem(*plan_waits(where, "--explainer", name), cwd=where.checkout))
    assert refused["code"] == "explainer-taken"
    assert "with no explainer page" in refused["why"]
    assert read(where, SLUG).task.hold == old


def test_a_resume_carries_the_pages_of_the_tasks_own_kinds_and_not_the_merge_pages(
    tmp_path: Path,
) -> None:
    folder = tmp_path / "task"
    pages = folder / "explainer"
    (pages / "a1b2c3d").mkdir(parents=True)
    for name in ("breaker-1.html", "criteria-2.html", "notes.html", "plan-1.md"):
        (pages / name).write_text(name, encoding="utf-8")
    (pages / "a1b2c3d" / "explainer.html").write_text("merge", encoding="utf-8")
    (folder / "handoff.md").write_text(stops.HANDOFF, encoding="utf-8")
    carried = carry.read_whole(folder)
    assert sorted(carried) == [
        "explainer/breaker-1.html",
        "explainer/criteria-2.html",
        "handoff.md",
    ]
    assert carried["explainer/breaker-1.html"] == b"breaker-1.html"
