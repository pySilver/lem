"""A persona's rewrite on the criteria page and in every check of the read (criterion 5 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, task 4, and decision 22 of its
task): the page shows the rewritten sentence marked as changed with "Original: TEXT" under it; the
criteria's ask and his yes refuse a rewrite on record that `criteria.md` does not show, while the
read is of the text before any change of his; after his change the rewrite no longer binds; and
each check that compares the read's or the grilling's mark with the text takes a text that differs
only by recorded rewrites as read."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import criteria_put
from lem.app.criteria import answer_yes, approve, change, grilled, rewrite, typed
from lem.app.criteria.grilled import marks_of
from lem.app.landing import pr_unread
from lem.board.views.criteria.stale import read_stale
from lem.kernel.errors import Refusal
from lem.model.criteria import alone_approval, digest, grill_lines
from lem.model.criteria.read import sheet_of
from lem.model.criteria.rewrite import Asked
from lem.records.approvals import PersonaRead
from lem.records.criteria import Criteria
from lem.records.grilling import Grill, Grilling, Obstacle
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

# The plan's task: five criteria, and the personas flag criterion 3.
BOARD = """## Acceptance criteria

Size: full, because the board's row and its page change.

1. The board shows each task in one row.
2. The row shows the task's state.
3. The row shows the owner.
4. A click on the row opens the task.
5. The row keeps its place after a reload.
"""
CARD_3 = """### Criterion 3: unclear who sees the row

The case: the owner opens the board, and the row shows a name.

- a: only the owner sees the row (no change elsewhere)
- b: each joined machine sees the row (one more file changes)

Lem's read: a, since nothing else shows a row to anyone else.

To take rewrite b, answer No with "3b" in your note: Lem changes criterion 3 and asks you again.
"""
WAS = "The row shows the owner."
NOW = "The row shows the owner's name."
ASKED = Asked(number=3, was=WAS, now=NOW, by="Ania")
PLACE = "board/rows.py:12"


def read_of(text: str = BOARD) -> PersonaRead:
    """The read of the criteria `text` by three personas, which flagged criterion 3."""
    sheet = sheet_of(text, "criteria.md")
    return PersonaRead(
        by="lem",
        started=world.EARLY,
        ended=world.EARLY + timedelta(minutes=3),
        asked=3,
        answered=3,
        families=("opus",),
        criteria=5,
        flagged=1,
        flagged_on=(3,),
        digest=digest.of_texts(sheet.size, sheet.criteria),
    )


def grilling_of(text: str = BOARD) -> Grilling:
    """A grilling of the criteria `text`, whose one agent found an obstacle at PLACE."""
    mark, load = marks_of(sheet_of(text, "criteria.md"))
    obstacle = Obstacle(criteria=(3,), place=PLACE, means="The row has no owner field.")
    grill = Grill(
        number=1,
        name="fable",
        seat="claude/fable:high",
        agent="claude",
        started=world.EARLY,
        ended=world.EARLY,
        obstacles=(obstacle,),
    )
    return Grilling(
        started=world.EARLY, digest=mark, load=load, criteria=5, grills=(grill,)
    )


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.inbox_criteria_task(found, BOARD, criteria=Criteria(reads=(read_of(),)))
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def cards(tmp_path: Path, text: str = CARD_3) -> Path:
    return world.ask_file(tmp_path / "session", text, "cards.md")


def body_of(fake: FakePlannotator) -> str:
    ((_, message),) = fake.messages
    return message.body


def put(
    checkout: Path, fake: FakePlannotator, tmp_path: Path, text: str = CARD_3
) -> None:
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake, cards(tmp_path, text))


class Cut:
    """The files of the rewrite, whose write of `criteria.md` stops."""

    @staticmethod
    def write_whole(path: Path, body: bytes) -> None:
        raise OSError(path, body)


def stopped(
    checkout: Path, monkeypatch: pytest.MonkeyPatch, asked: Asked = ASKED
) -> None:
    """A rewrite that stopped after its record and before its file."""
    with monkeypatch.context() as cut, pytest.raises(OSError):
        cut.setattr(rewrite, "files", Cut)
        rewrite.taken(checkout, world.SLUG, asked)


def test_criterion_5_the_rewrite_shows_as_the_criterions_text_marked_as_changed_with_the_original_under_it(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    rewrite.taken(checkout, world.SLUG, ASKED)
    put(checkout, fake, tmp_path)
    body = body_of(fake)
    assert (
        "3. The row shows the owner's name. (changed)\n\n"
        "   Original: The row shows the owner.\n\n"
        "4. A click on the row opens the task." in body
    )
    assert (
        "3 test readers (personas) read these criteria, and 1 criterion is flagged."
        in body
    )
    assert "before the owner's note changed them" not in body
    (ask,) = world.read(checkout).task.asks
    copy = (world.folder_of(checkout) / ask.path).with_name("criteria.md")
    assert "3. The row shows the owner's name.\n" in copy.read_text(encoding="utf-8")
    assert "Original:" not in copy.read_text(encoding="utf-8")


def test_two_rewrites_of_one_criterion_show_the_sentence_the_personas_read(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    rewrite.taken(checkout, world.SLUG, ASKED)
    last = Asked(
        number=3, was=NOW, now="The row shows the owner's full name.", by="Ola"
    )
    rewrite.taken(checkout, world.SLUG, last)
    put(checkout, fake, tmp_path)
    body = body_of(fake)
    assert "3. The row shows the owner's full name. (changed)" in body
    assert "   Original: The row shows the owner.\n" in body
    assert "Original: The row shows the owner's name." not in body


def test_the_ask_refuses_a_rewrite_on_record_that_criteria_md_does_not_show(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stopped(checkout, monkeypatch)
    with pytest.raises(Refusal) as caught:
        put(checkout, fake, tmp_path)
    assert caught.value.code == "rewrite-stopped"
    assert caught.value.fix.startswith(
        f'lem criteria rewrite {world.SLUG} --number 3 --was "{WAS}" --now "{NOW}" --by "Ania"'
    )
    assert (world.read(checkout).task.asks, fake.messages) == ((), [])
    rewrite.taken(checkout, world.SLUG, ASKED)
    put(checkout, fake, tmp_path)
    assert "(changed)" in body_of(fake)


def test_his_yes_refuses_a_rewrite_on_record_that_the_text_does_not_show(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """His yes from the page or his Inbox (`answer_yes.making`) and typed (`approve.make`)."""
    rewrite.taken(checkout, world.SLUG, ASKED)
    put(checkout, fake, tmp_path)
    four = Asked(
        number=4,
        was="A click on the row opens the task.",
        now="A click opens it.",
        by="Ola",
    )
    stopped(checkout, monkeypatch, four)
    (ask,) = world.read(checkout).task.asks
    assert ask.criteria is not None
    given = (ask.criteria.question, "inbox")
    asked = approve.Asked(by="owner", shown=ask.criteria.shown)
    with pytest.raises(Refusal) as inbox:
        answer_yes.taken(checkout, world.SLUG, asked, given, fake)
    with pytest.raises(Refusal) as typed_yes:
        approve.approved(checkout, world.SLUG, approve.Asked(by="owner"))
    assert (inbox.value.code, typed_yes.value.code) == (
        "rewrite-stopped",
        "rewrite-stopped",
    )
    assert world.read(checkout).task.criteria.approvals == ()


def test_an_approval_without_him_refuses_a_rewrite_on_record_that_the_text_does_not_show(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`--alone` and Lem's approval of a fast-track criterion too: no approval leaves a rewrite
    on record that the criteria it approves do not show, which no later rewrite could end."""
    stopped(checkout, monkeypatch)
    for by in ("alone", "lem"):
        with pytest.raises(Refusal) as caught:
            approve.approved(checkout, world.SLUG, approve.Asked(by=by))
        assert caught.value.code == "rewrite-stopped"
    assert world.read(checkout).task.criteria.approvals == ()


def test_after_his_change_of_the_criterion_the_rewrite_binds_nothing_and_his_change_shows(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """Decision 22: his own change of the same criterion asks again, with no refusal."""
    rewrite.taken(checkout, world.SLUG, ASKED)
    typed.typed(checkout, world.SLUG, "3b")
    path = tmp_path / "criteria-change.md"
    path.write_text(
        BOARD.replace(WAS, "Each joined machine sees the row."), encoding="utf-8"
    )
    change.changed(checkout, world.SLUG, path, "3b")
    put(checkout, fake, tmp_path)
    body = body_of(fake)
    assert "3. Each joined machine sees the row. (changed)" in body
    assert f"   Before: {NOW}" in body
    assert "Original:" not in body


def test_the_read_stays_the_read_of_the_rewritten_text_in_each_check_of_its_mark(
    checkout: Path,
) -> None:
    rewrite.taken(checkout, world.SLUG, ASKED)
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner"))
    record = world.read(checkout)
    task = record.task
    (read,) = task.criteria.reads
    assert pr_unread.unread(record) == ()
    assert read_stale(task, read) == ""
    sheet = sheet_of(BOARD.replace(WAS, NOW), "criteria.md")
    assert alone_approval.unread(task, sheet) is None


def test_without_its_record_the_same_text_is_one_the_read_did_not_read(
    tmp_path: Path,
) -> None:
    """The control of the case above: the same sentence written by hand is a change."""
    checkout = world.workspace(tmp_path / "shop")
    text = BOARD.replace(WAS, NOW)
    world.inbox_criteria_task(checkout, text, criteria=Criteria(reads=(read_of(),)))
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner"))
    record = world.read(checkout)
    (read,) = record.task.criteria.reads
    assert pr_unread.unread(record) != ()
    assert read_stale(record.task, read) != ""


def test_the_grilling_stays_the_grilling_of_the_rewritten_text(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    kept = Criteria(reads=(read_of(),), grilling=grilling_of())
    world.inbox_criteria_task(checkout, BOARD, criteria=kept)
    rewrite.taken(checkout, world.SLUG, ASKED)
    told = grilled.told_of(grilled.where.here_of(checkout, world.SLUG))
    assert grill_lines.BEFORE not in told.checks
    with pytest.raises(Refusal) as caught:
        put(checkout, fake, tmp_path)
    assert (
        f"the code check found an obstacle of {world.SLUG} at {PLACE}"
        in caught.value.why
    )
