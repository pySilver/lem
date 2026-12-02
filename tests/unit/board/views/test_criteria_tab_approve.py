"""The owner's yes on the tab Criteria and decisions: the card of the criteria that wait for it,
with the change from his note and its pairs, the words of where he answers, and his answer on
record until the task's session takes it."""

from dataclasses import replace as changed
from types import SimpleNamespace
from typing import TYPE_CHECKING, Literal

import pytest
from msgspec.structs import replace

from fixtures.board.beside import STOCK_CRITERIA
from fixtures.board.held import STOCK_AGAIN, STOCK_NOTE
from fixtures.board.moments import ago
from lem.app.criteria import change, typed
from lem.board.inputs.task.criteria import Pair, Side
from lem.board.views import owed
from lem.board.views.criteria import approve, reading
from lem.board.views.criteria.approve import card as approval_card
from lem.board.views.criteria.tab import criteria
from lem.model.criteria import digest
from lem.records.holds import OwnerHold
from lem.records.questions import Answer
from lem.records.task import Shape
from lem.records.work import Span
from unit.board.views import small
from unit.board.views.afternoon import world
from unit.criteria import world as workspace
from unit.criteria.test_change import CHANGED, NOTE, new_file

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.task.criteria import Approve
    from lem.board.views.world import Seen, World

STOCK = "stock-on-product-page"


def again(found: World, seen: Seen) -> World:
    """The world with the task `seen` in the place of its own."""
    slug = seen.record.task.slug
    tasks = tuple(
        seen if each.record.task.slug == slug else each for each in found.tasks
    )
    return changed(found, tasks=tasks)


def held(seen: Seen, hold: OwnerHold | None, *spans: Span) -> Seen:
    """The task under another hold of the owner's, with other spans."""
    task = replace(seen.record.task, hold=hold, spans=spans or seen.record.task.spans)
    return replace(seen, record=replace(seen.record, task=task))


def test_the_fast_track_card_asks_for_approval_of_one_criterion(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    shape = Shape(type="feat", why="one note", track="small", someone_else=True)
    task = replace(seen.record.task, shape=shape)
    seen = replace(seen, record=replace(seen.record, task=task))
    card = approval_card(found, seen)
    assert card.label == "Approve the criterion"


def test_a_board_read_after_an_interrupted_criteria_change_shows_the_file_it_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = workspace.workspace(tmp_path)
    workspace.task(checkout, hold=workspace.WAITS)
    sheet = workspace.sheet(checkout, workspace.FULL)
    source = new_file(checkout)
    typed.typed(checkout, workspace.SLUG, NOTE)

    def draw(prose: tuple[tuple[str, str], ...]) -> Approve:
        seen = replace(small.task(), record=workspace.read(checkout), prose=prose)
        return approval_card(small.world(seen), seen)

    def cut(*args: object) -> None:
        raise OSError("the file write stopped")

    with monkeypatch.context() as patch:
        patch.setattr(change, "files", SimpleNamespace(write_whole=cut))
        with pytest.raises(OSError, match="the file write stopped"):
            change.changed(checkout, workspace.SLUG, source, NOTE)
    unread = draw(())
    assert (unread.criteria, unread.words) == (None, approve.UNWRITTEN)
    old = (("criteria.md", sheet.read_text()),)
    stale = draw(old)
    assert stale.criteria and stale.criteria.text != CHANGED
    assert draw(old) == stale

    finished = change.changed(checkout, workspace.SLUG, source, NOTE)
    assert finished.resumed
    card = draw((("criteria.md", sheet.read_text()),))
    assert card.criteria and card.criteria.text == CHANGED
    assert card.words == approve.ELSEWHERE


def test_the_criteria_changed_from_his_note_wait_for_his_yes_again(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    shown = digest.shown(STOCK_CRITERIA.encode())
    questions = tuple(
        replace(one, digest=shown) if one.id == STOCK_AGAIN else one
        for one in seen.record.task.questions
    )
    task = replace(seen.record.task, questions=questions)
    seen = replace(seen, record=replace(seen.record, task=task))
    tab = criteria(again(found, seen), seen)
    card = tab.approve
    assert card is not None
    assert (card.label, card.head) == (
        "Approve the criteria",
        "The criteria wait for your yes",
    )
    assert card.read == (
        "The personas flagged 1 of 2 criteria: read the flagged one before you approve."
    )
    assert card.change is not None
    assert card.change.said.startswith(
        f"Lem changed them from your note “{STOCK_NOTE}”."
    )
    assert card.change.pairs == (
        Pair(
            change="changed",
            sides=(
                Side(
                    label="Before · criterion 1",
                    text='A product with 3 in stock says "3 left" under its price.',
                ),
                Side(
                    label="Now · criterion 1",
                    text=(
                        'A product with 3 in stock says "3 left" under its price, and one '
                        'with 1 in stock says "Only 1 left" in the warning color: the blue '
                        'mug, with 1 in stock, says "Only 1 left".'
                    ),
                ),
            ),
        ),
    )
    assert card.criteria and card.criteria.text == STOCK_CRITERIA
    assert card.took is None
    assert card.words == (
        "Approve them, or say what to change, in the task’s session at the Mac, or in its "
        "thread in your Inbox."
    )


def test_a_page_away_from_the_mac_says_the_same_words_of_where_he_approves_them(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    away = changed(found, viewer=replace(found.viewer, local=False))
    card = criteria(away, owed.seen(away, STOCK)).approve
    assert card is not None
    assert card.words == approve.ELSEWHERE


def test_his_answer_on_record_waits_for_the_task_s_session(tmp_path: Path) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    answer = Answer(
        option="yes", label="Yes", source="board", device="phone", at=ago(2)
    )
    questions = tuple(
        replace(one, answer=answer) if one.id == STOCK_AGAIN else one
        for one in seen.record.task.questions
    )
    task = replace(seen.record.task, questions=questions)
    answered = replace(seen, record=replace(seen.record, task=task))
    card = criteria(again(found, answered), answered).approve
    assert card is not None
    assert card.words is None
    assert card.took == (
        "Your answer is on record: the task’s session takes it. You picked Yes on "
        "“Approve the criteria?” at 15:58, from the phone."
    )


def test_his_yes_is_offered_for_criteria_and_for_an_interview_only_once_its_read_is_in(
    tmp_path: Path,
) -> None:
    """`main`'s test_board_model.Acts.test_his_yes_is_offered_for_criteria_and_for_an_interview_only_once_its_read_is_in:
    the card is there while the criteria wait (a held block of the criteria), not while the
    interview runs, and not after it ended until the personas' read is in; nor once the
    criteria are approved (the hold is gone)."""
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    since = ago(31)
    interview = OwnerHold(
        on="interview", line="the interview waits for the owner", since=since
    )
    scout = Span(name="scout", start=ago(30.5), end=ago(28))

    def offered(each: Seen) -> bool:
        return criteria(again(found, each), each).approve is not None

    assert offered(seen)
    running = held(seen, interview, scout, Span(name="interview", start=ago(30)))
    assert not offered(running)
    ended = Span(name="interview", start=ago(30), end=ago(22))
    unread = held(seen, interview, scout, ended)
    criteria_of = replace(unread.record.task.criteria, reads=())
    unread = replace(
        unread,
        record=replace(
            unread.record, task=replace(unread.record.task, criteria=criteria_of)
        ),
    )
    assert not offered(unread)
    assert offered(held(seen, interview, scout, ended))
    assert not offered(held(seen, None))


def test_criteria_that_name_only_the_developer_wait_for_his_yes_with_the_line_of_the_skip(
    tmp_path: Path,
) -> None:
    """With no read, because each criterion names only the developer, the card is offered
    once the interview ended, and its read line is the page's and the pull request's."""
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    interview = OwnerHold(
        on="interview", line="the interview waits for the owner", since=ago(31)
    )
    ended = held(seen, interview, Span(name="interview", start=ago(30), end=ago(22)))
    skipped = unread_with(ended, "yes")
    card = criteria(again(found, skipped), skipped).approve
    assert card is not None
    assert card.read == (
        "The personas did not read these criteria, because each names only the "
        "developer."
    )
    taken_back = unread_with(ended, "no")
    assert reading.read_line(taken_back.record.task) == reading.NO_READ


def unread_with(seen: Seen, skip: Literal["yes", "no"]) -> Seen:
    """The task `seen` with no read of its criteria and the word `skip` on its skip."""
    task = seen.record.task
    words = replace(task.criteria, reads=(), skip=skip, skip_at=ago(21))
    return replace(
        seen, record=replace(seen.record, task=replace(task, criteria=words))
    )
