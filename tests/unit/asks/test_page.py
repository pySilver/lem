"""`lem ask page`: the ask's questions that still wait on one page over the task's session at the
Mac, with no focus taken, the session marked as waiting while it runs, and the three ends of a
page told apart (criteria 3, 6, 8 and 12 of `docs/plans/2026-12-04-questions-on-plannotator.md`,
"The page at the Mac"; decision 5 of its ladder).

The process and the tree are fakes: `Pages` runs a page for a number of waits, then ends it with
the end the case set, and ends a page Lem stopped with no decision; `Tree` runs one act of the
owner's at its first look, as a page's overlay is read while the page runs.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from fakes.terminal import FakeTerminal
from lem.app.asks import page, took_typed
from lem.app.asks.at_mac import Mac
from lem.app.asks.took_out import Typed
from lem.hooks import page_mark
from lem.kernel.errors import Refusal
from lem.model.asks import page_text
from lem.ports.faults import Unanswered
from lem.ports.plannotator_pages import Annotated
from lem.ports.terminal import Pane
from unit.asks import world

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.plannotator import Page
    from lem.ports.plannotator_pages import AnnotateEnd
    from lem.ports.terminal import Unreadable

SESSION = "7174E6F7-D29C-40DB-83AD-E83B8407A521"
FORM = "Which export form, A or B?"
CELL = "Keep the empty cell? (y/n)"
PICKED_A = Annotated(
    feedback=world.feedback(world.answer(1, FORM, "Answer: A (your recommendation)"))
)


@dataclass
class Pages(FakePlannotator):
    """The page runs `rounds` waits of `lem ask page`, then ends with the end the case set; a
    page Lem stopped ends with no decision, as a term to its program leaves none."""

    rounds: int = 0

    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None:
        if page in self.stopped:
            raise Unanswered("plannotator", "the page ended with no decision")
        if self.rounds > 0:
            self.rounds -= 1 if seconds else 0
            return None
        return super().annotated(page, seconds)


@dataclass
class Tree(FakeTerminal):
    """agterm's tree, which runs the owner's act `then` at its first look."""

    then: Callable[[], object] | None = None

    def overlays(self, session: str) -> tuple[str, ...] | Unreadable:
        act, self.then = self.then, None
        if act is not None:
            act()
        return super().overlays(session)


def closing(tree: Tree) -> Callable[[], None]:
    """The owner's close of the session's overlay with agterm's toolbar, which leaves the
    page's program running."""

    def close() -> None:
        tree.overlaid[SESSION].clear()

    return close


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> Pages:
    return Pages(session=world.SESSION)


@pytest.fixture
def tree() -> Tree:
    return Tree(panes={SESSION: Pane(id=SESSION, name=world.SLUG)})


@pytest.fixture
def mac(fake: Pages, tree: Tree, tmp_path: Path) -> Mac:
    return Mac(
        plannotator=fake,
        terminal=tree,
        session=SESSION,
        temporary=str(tmp_path / "tmp"),
    )


def asked(
    checkout: Path, fake: Pages, tmp_path: Path, text: str = world.TWO_ASK
) -> str:
    """The id of an ask the session put, sent to the Inbox."""
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text))
    return world.ask_of(checkout).id


def shown(checkout: Path, ask: str, mac: Mac, *, again: bool = False) -> page.Paged:
    """`lem ask page SLUG ASK` in the task's session."""
    return page.page(checkout, world.SLUG, (ask, again), mac)


def marker(mac: Mac) -> Path:
    """The page's small file under the session's agterm id."""
    found = page_mark.path(mac.temporary, mac.session)
    assert found is not None
    return found


def test_every_question_that_waits_opens_on_one_page_over_the_session_with_no_focus(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.INTERVIEW_ASK)
    fake.annotate_ends["page"] = Annotated(feedback="")
    with pytest.raises(Refusal):
        shown(checkout, ask, mac)
    ((opened, text, tailscale),) = fake.pages
    # Criterion 3: the three questions and the chart on the one page, on this Mac.
    assert text == world.INTERVIEW_ASK
    assert "```mermaid" in text
    assert tailscale is False
    assert tree.pages_opened == [(SESSION, opened.url)]
    assert not [pane for pane in tree.panes.values() if pane.selected]
    assert world.ask_of(checkout).pages[0].keys == ("1", "2", "3")


def test_plannotators_own_end_is_read_as_the_owners_answer_on_the_page(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.annotate_ends["page"] = PICKED_A
    paged = shown(checkout, ask, mac)
    assert (paged.ended, paged.say) == ("answered", "The owner answered on the page.")
    assert paged.took is not None
    assert [
        (one.question, one.answer.source) for one in paged.took.recorded if one.answer
    ] == [(f"{ask}/1", "page")]
    after = world.ask_of(checkout)
    assert (after.pages[0].ended, after.dismissed) == ("answered", None)
    # The page is taken down: its overlay closes, its file goes.
    assert tree.overlays(SESSION) == ()
    assert not marker(mac).exists()


def test_the_session_waits_while_the_page_runs_and_its_file_names_the_pages_process(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    seen: list[str] = []
    fake.rounds = 2
    fake.annotate_ends["page"] = PICKED_A
    tree.then = lambda: seen.append(marker(mac).read_text())
    shown(checkout, ask, mac)
    # Criterion 12: the mark says the session waits, and the Stop hook's file names the page.
    assert tree.marks[SESSION] == "waiting"
    (said,) = seen
    assert f'"page": "{ask}/1"' in said
    assert '"pid": 1000' in said


def test_lems_stop_after_an_answer_in_the_terminal_ends_the_page_with_no_read(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.rounds = 5
    typed = Typed(question=f"{ask}/1", words="A")
    tree.then = lambda: took_typed.took(checkout, world.SLUG, typed, fake)
    paged = shown(checkout, ask, mac)
    assert (paged.ended, paged.took) == ("stopped", None)
    assert paged.say == "The owner answered elsewhere, and Lem closed the page."
    after = world.ask_of(checkout)
    assert after.pages[0].ended == "stopped"
    assert after.dismissed is None
    assert [
        (one.state, one.answer.source if one.answer else None)
        for one in after.questions
    ] == [
        ("answered", "typed"),
        ("open", None),
    ]


def test_his_close_of_the_overlay_with_no_decision_is_his_close_with_no_answer(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.rounds = 5
    tree.then = closing(tree)
    paged = shown(checkout, ask, mac)
    # Criterion 6: the session says it, and goes on in the chat.
    assert paged.ended == "dismissed"
    assert paged.say.startswith(
        "The owner closed the page with no answer. Go on in the chat"
    )
    assert f"lem ask page {world.SLUG} {ask} --again" in paged.say
    after = world.ask_of(checkout)
    assert after.dismissed is not None
    assert after.pages[0].ended == "dismissed"
    assert [one.state for one in after.questions] == ["open", "open"]
    # The page's program, which his close left running, is stopped.
    assert fake.stopped == [fake.pages[0][0]]


def test_a_decision_on_disk_and_then_the_overlay_gone_is_his_answer(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.rounds = 5
    fake.on_disk["page"] = PICKED_A
    tree.then = closing(tree)
    paged = shown(checkout, ask, mac)
    assert paged.ended == "answered"
    after = world.ask_of(checkout)
    assert after.dismissed is None
    assert after.questions[0].answer is not None
    assert after.questions[0].answer.words == "A"


def test_a_closed_page_opens_again_only_on_the_owners_word(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.rounds = 5
    tree.then = closing(tree)
    shown(checkout, ask, mac)
    with pytest.raises(Refusal) as refused:
        shown(checkout, ask, mac)
    assert refused.value.code == "ask-dismissed"
    assert len(fake.pages) == 1
    fake.rounds = 0
    fake.annotate_ends["page"] = PICKED_A
    paged = shown(checkout, ask, mac, again=True)
    assert (paged.page, paged.ended) == (2, "answered")
    assert world.ask_of(checkout).dismissed is None


def test_a_tree_that_cannot_be_read_is_said_and_no_close_is_guessed(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.rounds = 3
    fake.annotate_ends["page"] = PICKED_A
    tree.unreadable = "agterm does not answer"
    paged = shown(checkout, ask, mac)
    assert (paged.ended, paged.unseen) == ("answered", "agterm does not answer")
    assert world.ask_of(checkout).dismissed is None


def test_a_page_opened_again_shows_only_the_questions_that_wait_with_its_own_keys(
    checkout: Path, fake: Pages, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    took_typed.took(checkout, world.SLUG, Typed(question=f"{ask}/1", words="A"), fake)
    fake.annotate_ends["page"] = Annotated(
        feedback=world.feedback(
            world.answer(1, CELL, "Answer: Yes (your recommendation)")
        )
    )
    shown(checkout, ask, mac)
    ((_, text, _),) = fake.pages
    assert FORM not in text
    assert CELL in text
    assert text.startswith("# The export form\n")
    after = world.ask_of(checkout)
    assert after.pages[0].keys == ("2",)
    assert [one.state for one in after.questions] == ["answered", "answered"]
    assert after.questions[1].answer is not None
    assert after.questions[1].answer.source == "page"


def test_a_session_another_mac_presents_gets_its_page_over_the_tailnet(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.annotate_ends["page"] = PICKED_A
    tree.presenting.add(SESSION)
    shown(checkout, ask, mac)
    ((_, _, tailscale),) = fake.pages
    assert tailscale is True


def test_a_line_opens_no_page(
    checkout: Path, fake: Pages, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.LINE_ASK)
    with pytest.raises(Refusal) as refused:
        shown(checkout, ask, mac)
    assert refused.value.code == "ask-line"
    assert fake.pages == []


def test_an_ask_with_nothing_that_waits_opens_no_page(
    checkout: Path, fake: Pages, mac: Mac, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    for number, words in ((1, "A"), (2, "Yes")):
        typed = Typed(question=f"{ask}/{number}", words=words)
        took_typed.took(checkout, world.SLUG, typed, fake)
    with pytest.raises(Refusal) as refused:
        shown(checkout, ask, mac)
    assert refused.value.code == "ask-answered"


def test_a_task_shows_one_page_at_a_time(
    checkout: Path, fake: Pages, mac: Mac, tmp_path: Path
) -> None:
    first = asked(checkout, fake, tmp_path)
    world.opened(checkout, world.ask_of(checkout))
    second = asked(checkout, fake, tmp_path / "later")
    with pytest.raises(Refusal) as refused:
        shown(checkout, second, mac)
    assert refused.value.code == "page-open"
    assert f"of the ask {first}" in refused.value.why
    assert fake.pages == []


def test_the_pages_file_and_its_folder_go_when_no_other_page_waits(
    tmp_path: Path,
) -> None:
    mine = page_mark.path(str(tmp_path), "S-1")
    other = page_mark.path(str(tmp_path), "S-2")
    assert mine is not None
    assert other is not None
    page_mark.write(mine, 4242, "q1/1")
    page_mark.write(other, 4243, "q2/1")
    page_mark.remove(mine)
    assert (not mine.exists(), other.exists()) == (True, True)
    page_mark.remove(other)
    assert not other.parent.exists()
    assert page_mark.path(str(tmp_path), "../S-1") is None


def test_a_question_that_no_longer_waits_leaves_the_page_whole_with_its_chart() -> None:
    sample = "```text\n:::question\nNot a block\n:::\n```\n"
    text = world.INTERVIEW_ASK + "\n" + sample
    shown_text = page_text.shown(text, frozenset({2, 3}), "ask.md")
    assert "Which export form?" not in shown_text
    assert "mermaid" not in shown_text
    assert "Keep the empty cell for a missing note?" in shown_text
    assert "Which columns does the export keep?" in shown_text
    # A block inside a code fence is a sample of the text, never a question.
    assert shown_text.endswith(sample)
