"""Read the parts of a task's panel that change with the screen: the header a phone folds, which
follows the task when GitHub closes its pull request, and a change of the criteria, side by side
on a computer and one under the other on a phone."""

from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, STOCK, STREAM_WAIT, box, visit
from browser.chromium import PHONE
from fakes.repo import git_env, run_git
from fixtures.board.moments import NOW
from lem.adapters.git_cli import GitCli
from lem.board.duties import context, forge
from lem.board.duties.memory import MEMORY
from lem.ports.forge_facts import Pull
from lem.store import places

if TYPE_CHECKING:
    import pytest

    from browser.conftest import OpenWindow
    from browser.server import Board

APPROVAL = "#approve-criteria"


def test_the_phone_folds_the_header_and_a_closed_pull_request_drops_the_task(
    board: Board,
    window: OpenWindow,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    phone = window(PHONE, phone=True).pages[0]
    visit(phone, board.task(RECEIPT), "#panel")
    head = phone.locator("#p-head")
    expect(head.locator(".p-fold")).to_have_attribute("aria-expanded", "false")
    expect(head.locator("#p-more")).to_be_hidden()
    head.locator(".p-fold").tap()
    expect(head.locator("#p-more")).to_be_visible()

    before = board.record(RECEIPT)
    landing = before.landing
    assert landing is not None and landing.pull is not None
    assert landing.proposed is not None and before.task.branch
    pull = landing.pull
    board.forge.pulls[pull.number] = Pull(
        number=pull.number,
        url=pull.url,
        title=pull.title,
        state="closed",
        head=landing.proposed.tip,
        head_ref=before.task.branch,
        base="main",
    )
    place = places.workspace(board.checkout)
    duty = context.Duty(
        name=board.checkout.name,
        here=context.bound(place, git_env(), board.checkout.parent / "lem-home"),
        now=NOW,
        kept=MEMORY.of(board.checkout),
    )
    origin = board.checkout.parent / "origin.git"
    run_git(board.checkout, "init", "--quiet", "--bare", str(origin))
    run_git(board.checkout, "remote", "add", "origin", str(origin))
    run_git(board.checkout, "push", "--quiet", "origin", "main")
    monkeypatch.setattr(
        GitCli, "origin_url", lambda *_: "https://github.com/acme/shop.git"
    )
    forge.tick(duty)
    assert board.record(RECEIPT).task.status == "dropped", duty.kept.problems
    expect(phone.locator("#p-head .pill")).to_contain_text(
        "Dropped", timeout=STREAM_WAIT
    )


def test_changed_criteria_stack_on_a_phone_and_sit_side_by_side_on_desktop(
    board: Board,
    window: OpenWindow,
) -> None:
    for screen in (PHONE, (1440, 900)):
        phone = screen == PHONE
        page = window(screen, phone=phone).pages[0]
        visit(page, board.task(STOCK, "/criteria"), APPROVAL)
        found = page.locator(APPROVAL)
        pairs = found.locator(".cf-pair.cf-changed > section")
        expect(pairs.get_by_role("heading", level=3)).to_have_text(
            ["Before · criterion 1", "Now · criterion 1"]
        )
        expect(pairs.first).to_contain_text('says "3 left"')
        expect(pairs.last).to_contain_text('says "Only 1 left"')
        x1, y1, w1, h1 = box(pairs.first)
        x2, y2, w2, _ = box(pairs.last)
        if phone:
            assert abs(x1 - x2) <= 1
            assert y2 >= y1 + h1 - 1
        else:
            assert abs(y1 - y2) <= 1
            assert x2 >= x1 + w1 - 1
        assert x1 >= 0 and x2 + w2 <= screen[0] + 1
        assert found.evaluate("card => card.scrollWidth <= card.clientWidth + 1")
