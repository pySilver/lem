"""What a stale board page must not show, and the facts a fresh page must show."""

import os
from importlib.util import find_spec
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from fixtures.board.beside import write
from fixtures.board.receipt import RECEIPT
from lem.board.views import owed, telling
from lem.board.views.artifacts.chosen import missing
from lem.board.views.artifacts.tab import artifacts
from lem.board.views.ask import Ask
from lem.board.views.criteria.tab import criteria
from lem.board.views.gather import gather
from lem.board.views.panel.panel import panel
from lem.model.landing.merge_said import ROUND
from lem.records.holds import ReleaseHold
from lem.records.journal.landing import CheckWait, MergeWait
from lem.records.journal.merge import LandAgain
from lem.records.journal.task import SpanMark
from lem.records.landing.merge import MergeAccepted, MergeIntent
from unit.board.views.afternoon import world as afternoon
from unit.board.views.small import gone, task, world
from unit.board.views.test_artifacts_tab import opened as artifacts_opened
from unit.board.views.test_cases_merge import (
    MOVED,
    PROPOSED,
    PULL,
    SLUG,
    TIP,
    at,
    opened,
    placed,
    read,
    waits,
)
from unit.board.views.test_criteria_tab_cases import GIFT, INVOICE, with_task

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import World


def gathered(folder: Path, found: World) -> World:
    """Read the same showcase checkout after the case changes one file."""
    ask = Ask(
        viewer=found.viewer,
        clock=found.clock,
        version=found.version,
        place=found.place,
        home=folder / "home",
    )
    return gather(folder / "shop", ask)


@pytest.mark.parametrize("change", ("command", "digest", "missing-run", "files"))
def test_polish_credit_needs_current_test_evidence(tmp_path: Path, change: str) -> None:
    found = afternoon(tmp_path)
    seen = owed.seen(found, INVOICE)
    landing = seen.record.landing
    assert landing and landing.checked and landing.checked.criteria
    check = replace(landing.checked.criteria[0], taken_at=TIP)
    checked = replace(landing.checked, criteria=(check,))
    seen = replace(
        seen, record=replace(seen.record, landing=replace(landing, checked=checked))
    )
    recorded = seen.record.task.criteria
    first = recorded.criteria[0]
    test = first.tests[0]
    if change == "command":
        test = replace(test, command="sh tests/new.sh")
    if change == "files":
        test = replace(test, files=("tests/new.sh",))
    changed = replace(first, tests=(test,))
    recorded = replace(
        recorded,
        criteria=(changed,),
        digest="new-digest" if change == "digest" else recorded.digest,
        red=None if change == "missing-run" else recorded.red,
    )
    seen = with_task(seen, status="landing", criteria=recorded)
    shown = criteria(found, seen).criteria[0]
    assert shown.tests == ((test.command, "not checked yet"),)
    assert shown.label is None


def test_lost_merge_reply_leaves_only_the_github_check() -> None:
    intent = MergeIntent(tip=TIP, by="owner", via="board", at=MOMENT)
    seen = opened(proposed=PROPOSED, reads=(read("call"),), intent=intent)
    found = world(seen)
    (row,) = waits(seen)
    assert row.verb == "Check the pull request on GitHub"
    assert row.where and PULL.url in row.where
    assert "still open" in row.where
    overview = panel(found, SLUG, "overview")
    assert overview.head and overview.head.acts is None
    assert overview.overview and overview.overview.now.where
    assert overview.overview.now.head == "Check the pull request on GitHub"
    assert PULL.url in overview.overview.now.where


def test_an_accepted_merge_says_its_queue_and_waits_for_nobody() -> None:
    accepted = MergeAccepted(tip=TIP, at=at(4), queued="merge queue")
    seen = opened(proposed=PROPOSED, reads=(read("call"),), accepted=accepted)
    found = world(seen)
    overview = panel(found, SLUG, "overview")
    assert overview.head and overview.head.acts is None
    assert overview.overview and "queue" in overview.overview.now.head
    assert waits(seen) == []


@pytest.mark.parametrize("minutes", (-1, 0, 1))
def test_merge_intent_ends_an_earlier_lock_wait(minutes: int) -> None:
    intent = MergeIntent(tip=TIP, by="owner", via="board", at=at(4 + minutes))
    seen = opened(proposed=PROPOSED, reads=(read("call"),), intent=intent)
    waited = MergeWait(at=at(4), behind="receipt")
    seen = replace(
        seen, record=replace(seen.record, journal=(*seen.record.journal, waited))
    )
    overview = panel(world(seen), SLUG, "overview").overview
    expected = (
        "Waits for the merge of receipt"
        if minutes < 0
        else "Check the pull request on GitHub"
    )
    assert overview and overview.now.head == expected
    assert placed(seen)[2] == expected


def test_merge_review_card_says_another_round() -> None:
    round_read = read("call", base=MOVED, base_call=ROUND)
    seen = opened(proposed=PROPOSED, reads=(round_read,))
    seen = replace(seen, prose=(("merge-review.md", "The base needs more checks."),))
    overview = panel(world(seen), SLUG, "overview").overview
    assert overview and overview.review and "another round" in overview.review.head


@pytest.mark.parametrize("ends", ("checks-start", "new-round"))
def test_checks_wait_ends_at_its_start_or_a_new_round(ends: str) -> None:
    seen = task(status="landing")
    waited = CheckWait(at=MOMENT, reason="behind", behind="receipt")
    boundary = (
        SpanMark(at=MOMENT, name="checks", edge="start")
        if ends == "checks-start"
        else LandAgain(at=MOMENT, round=2, relands=1)
    )
    record = replace(seen.record, journal=(waited, boundary))
    assert telling.waiting(record) is None
    assert telling.waiting(replace(record, journal=(waited, boundary, waited)))


@pytest.mark.parametrize("filename", ("review.out", "script.py", "plan"))
def test_artifacts_preview_the_file_from_its_own_folder(
    tmp_path: Path, filename: str
) -> None:
    found = afternoon(tmp_path)
    slug = RECEIPT.task.slug
    checkout = tmp_path / "shop"
    plan = RECEIPT.task.plan
    assert plan
    worktree = checkout / ".lem" / "worktrees" / slug
    if filename == "plan":
        filename = plan.path
        write(worktree / ".git", "gitdir: elsewhere\n")
        write(worktree / filename, "# The worktree plan\n")
        write(checkout / filename, "# The plan in the main checkout\n")
    else:
        write(checkout / ".lem" / "state" / "tasks" / slug / filename, "One line\n")
    found = gathered(tmp_path, artifacts_opened(found, filename))
    shown = artifacts(found, owed.seen(found, slug))
    assert shown and shown.chosen and shown.shown
    body = shown.shown.body
    if filename == plan.path:
        assert body.document and body.document.text == "# The worktree plan\n"
    elif filename == "script.py":
        assert body.text == "One line\n"
    else:
        assert body.lines == ("One line",)


@pytest.mark.parametrize("body", (None, "", "# The plan\n"))
def test_artifacts_list_only_a_real_plan_and_show_its_file_facts(
    tmp_path: Path, body: str | None
) -> None:
    found = afternoon(tmp_path)
    plan = RECEIPT.task.plan
    assert plan is not None
    worktree = tmp_path / "shop" / ".lem" / "worktrees" / RECEIPT.task.slug
    write(worktree / ".git", "gitdir: elsewhere\n")
    if body is not None:
        path = worktree / plan.path
        write(path, body)
        stamp = found.clock.now.timestamp()
        os.utime(path, (stamp, stamp))
    found = gathered(tmp_path, artifacts_opened(found, plan.path))
    seen = owed.seen(found, RECEIPT.task.slug)
    tab = artifacts(found, seen)
    section = next(one for one in tab.sections if one.key == "plan")
    if not body:
        assert all(doc.path != plan.path for doc in section.docs)
        assert missing(found, seen) is not None
        assert not tab.chosen
    else:
        assert tab.chosen and tab.shown and section.docs[0].path == plan.path
        assert (
            tab.shown.meta
            == f"{plan.path} · markdown · {len(body.encode())} B · changed 16:00"
        )


def test_waits_uses_the_session_phase_without_a_pass_through_module() -> None:
    assert find_spec("lem.board.views.waits.opening") is None


def test_session_offer_checks_every_prerequisite() -> None:
    queued = task(status="queued", after=("receipt", "coupon"))
    queued = replace(queued, session=gone())
    receipt = task("receipt", status="landed")
    for status in ("open", "dropped", "answered"):
        coupon = task("coupon", status=status)
        head = panel(world(queued, receipt, coupon), SLUG, "overview").head
        assert head
        offered = head.acts is not None and head.acts.go is not None
        assert offered == (status == "answered"), status


def test_release_stop_suspends_a_breaker(tmp_path: Path) -> None:
    found = afternoon(tmp_path)
    seen = owed.seen(found, GIFT)
    hold = ReleaseHold(began="v1", running="v3", say="Old release", since=MOMENT)
    row = criteria(found, with_task(seen, hold=hold)).decisions[0]
    assert row.look == "quiet"
    assert "release" in row.who
    assert all(part.label != "Where you answer" for part in row.parts)


def test_dropped_status_takes_priority_over_a_retained_release_stop() -> None:
    hold = ReleaseHold(began="v1", running="v3", say="Old release", since=MOMENT)
    seen = task(status="dropped", hold=hold)
    overview = panel(world(seen), SLUG, "overview").overview
    assert overview and overview.now.head == "Dropped"
