"""The criteria page, the decision first (criteria 1, 2, 3, 4, 6, 10 and 11 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): the question with Lem's line
and his note inside it, the read's line in plain words, the criteria with a change of his marked
in place, one card of the session's for each flag and each obstacle with Lem's line under it, and
the closed folds of his directions, the test readers' words and the code check; and the
refusals of an ask that lacks a card, whose card is too long, or whose cards file would break the
message."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import criteria_put, took_inbox
from lem.app.criteria import change, typed
from lem.app.criteria.grilled import marks_of
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.model.asks import reading
from lem.model.criteria import skip
from lem.model.criteria.read import sheet_of
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.approvals import PersonaRead
from lem.records.criteria import Criteria
from lem.records.grilling import Grill, Grilling, Obstacle
from unit.asks import world
from unit.criteria.world import FULL, LOAD

if TYPE_CHECKING:
    from pathlib import Path

# Each ask here goes to the task's Inbox thread: its wait is no talk (the criteria of a request
# somebody else wrote under "busy", `world.inbox_criteria_task`).

PROMPT = f"Approve the criteria of {world.SLUG}?"
DIGEST = "0" * 64
LEMS_LINE = (
    "A note that names a criterion is a No: Lem changes that criterion when the note asks for a "
    'change ("3b"), keeps the criteria as they are when it asks for none ("why 60?"), and asks '
    "again either way."
)
UNDER_CARD = "*Lem acts on Lem's read only on the owner's answer. Yes keeps the criteria as they are.*"
# The task of the plan's criteria: five criteria, and the personas flag criterion 3.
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
PLACE = "board/rows.py:12"
OBSTACLE_1 = f"""### Obstacle 1: {PLACE}

Found by the code check, before your yes: the row has no owner field, so criterion 3 cannot show
one as it stands.

- O1a: add an owner field to the row (one more file changes)
- O1b: show the session's name, which the row already has (no new field)

Lem's read: O1b, since the row already holds the session's name.

To take a way round, answer No with "O1b" in your note.
"""
READERS = "Ania (opus): the row shows whose name? Mine or the machine's?\n"
DIRECTIONS = "# Directions\n\n- Use the board's own row, no new page.\n"


def read_of(
    flagged: tuple[int, ...] = (), *, split: tuple[int, ...] = (), answered: int = 3
) -> PersonaRead:
    """A read of five criteria by three personas that flagged `flagged` and split on `split`.

    It is read from its keys as a record is, so that a release whose read has no `flagged_on`
    or `split_on` reads past them (`records/base.py`), and each case fails there at its own
    assertion, not at its setup."""
    families = ("opus", "sol") if split else ("opus",)
    keys = {
        "by": "lem",
        "started": world.EARLY,
        "ended": world.EARLY + timedelta(minutes=3),
        "asked": 3,
        "answered": answered,
        "families": families,
        "criteria": 5,
        "flagged": len(flagged),
        "flagged_on": flagged,
        "split": bool(split),
        "split_on": split,
        "digest": DIGEST,
    }
    return msgspec.convert(keys, PersonaRead)


def grilling_of(text: str, place: str = PLACE) -> Grilling:
    """A grilling of the criteria `text`, whose one agent found an obstacle at `place`."""
    digest, load = marks_of(sheet_of(text, "criteria.md"))
    obstacle = Obstacle(criteria=(3,), place=place, means="The row has no owner field.")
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
        started=world.EARLY, digest=digest, load=load, criteria=5, grills=(grill,)
    )


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def waiting(checkout: Path, criteria: Criteria, text: str = BOARD) -> None:
    """The criteria `text` wait for his yes, with the criteria's record `criteria`."""
    world.inbox_criteria_task(checkout, text, criteria=criteria)


def cards_file(tmp_path: Path, text: str) -> Path:
    return world.ask_file(tmp_path / "session", text, "cards.md")


def body_of(fake: FakePlannotator) -> str:
    ((_, message),) = fake.messages
    return message.body


def in_order(body: str, *said: str) -> None:
    """Each of `said` stands in `body` once at least, in its order."""
    places = [body.index(one) for one in said]
    assert places == sorted(places), said


def the_question(body: str) -> reading.Parsed:
    """The ask's one question block, Yes and No, read as Lem reads it."""
    parsed = reading.read(body, "message")
    (block,) = parsed.blocks
    assert (block.prompt, [one.label for one in block.choices]) == (
        PROMPT,
        ["Yes", "No"],
    )
    assert block.recommended == ()
    return parsed


def refused(checkout: Path, fake: FakePlannotator, cards: Path | None) -> Refusal:
    with pytest.raises(Refusal) as caught:
        criteria_put.put(checkout, world.SLUG, world.SESSION, fake, cards)
    assert world.read(checkout).task.asks == ()
    assert fake.messages == []
    return caught.value


def test_criterion_1_the_page_puts_the_question_first_then_the_read_the_criteria_the_card_and_the_folds(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    folder = world.folder_of(checkout)
    (folder / "criteria-read.md").write_text(READERS, encoding="utf-8")
    (folder / "directions.md").write_text(DIRECTIONS, encoding="utf-8")
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, CARD_3)
    )
    body = body_of(fake)
    the_question(body)
    assert body.startswith(f"# The criteria of {world.SLUG}\n\n:::question\n{PROMPT}\n")
    in_order(
        body,
        PROMPT,
        "- [ ] Yes",
        "- [ ] No\n:::",
        "\n\n3 test readers (personas) read these criteria, and 1 criterion is flagged.\n\n",
        "1. The board shows each task in one row.",
        "5. The row keeps its place after a reload.",
        "### Criterion 3: unclear who sees the row",
        "<details>\n<summary>The owner's directions</summary>\n\n- Use the board's own row",
        "<details>\n<summary>What the test readers said</summary>\n\nAnia (opus): the row",
    )
    assert "Directions" not in body.replace("directions", "")
    assert "<details open" not in body
    assert body.rstrip().endswith("</details>")


def test_criterion_1_two_models_that_differ_are_named_on_the_read_line(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,), split=(3,)),)))
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, CARD_3)
    )
    assert (
        "3 test readers (personas) read these criteria, and 1 criterion is flagged; the two AI "
        "models differ on criterion 3." in body_of(fake)
    )


def test_a_split_of_the_families_refuses_the_ask_without_the_sessions_part(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """A criterion the two families answered differently needs the session's card, also when
    no persona flagged it: the card of criterion 3, which they flagged, is not enough."""
    waiting(checkout, Criteria(reads=(read_of((3,), split=(5,)),)))
    found = refused(checkout, fake, cards_file(tmp_path, CARD_3))
    assert found.code == "criteria-cards"
    assert "criterion 5" in found.why
    assert "### Criterion 5: DOUBT" in found.fix
    assert refused(checkout, fake, None).code == "criteria-cards"


def test_a_read_of_the_old_form_says_the_models_differ_and_asks_no_card_for_its_split(
    checkout: Path, fake: FakePlannotator
) -> None:
    """A read that Lem 0.4.23 wrote keeps only its counts: its split names no criterion, and
    the plan's decision 23 asks no card for it."""
    old = PersonaRead(
        by="lem",
        started=world.EARLY,
        ended=world.EARLY,
        asked=4,
        answered=3,
        families=("opus", "sol"),
        criteria=5,
        split=True,
        digest=DIGEST,
    )
    waiting(checkout, Criteria(reads=(old,)))
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    assert (
        "3 of 4 test readers (personas) read these criteria, and no criterion is flagged; the "
        "two AI models differ." in body_of(fake)
    )


def test_criteria_2_and_4_each_card_stands_after_the_criteria_with_lems_line_under_it_and_no_pick(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, CARD_3)
    )
    body = body_of(fake)
    card = CARD_3.rstrip("\n")
    assert f"## The flags and obstacles\n\n{card}\n\n{UNDER_CARD}" in body
    in_order(body, "5. The row keeps its place", "Lem's read: a, since nothing else")
    the_question(body)
    assert "Recommended" not in body
    (ask,) = world.read(checkout).task.asks
    assert [one.recommended for one in ask.questions] == [None]


def test_criterion_2_a_flagged_criterion_with_no_card_refuses_the_ask(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    found = refused(checkout, fake, None)
    assert found.code == "criteria-cards"
    assert "criterion 3" in found.why
    assert "### Criterion 3: DOUBT" in found.fix
    assert "--cards FILE" in found.fix
    other = CARD_3.replace("Criterion 3", "Criterion 2")
    assert refused(checkout, fake, cards_file(tmp_path, other)).code == "criteria-cards"


def test_a_cards_file_with_no_card_heading_is_the_sessions_other_text(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """A cards file with no `### ` heading holds no card: its text goes out as the session's
    other text, and the command does not fail."""
    waiting(checkout, Criteria(reads=(read_of(),)))
    said = "The code check started no agent."
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, f"{said}\n")
    )
    assert f"## The flags and obstacles\n\n{said}" in body_of(fake)


# A line that opens a block of the Inbox after display math: under the question, the block would
# run over the cards and the folds after it.
BLOCK_AFTER_MATH = "$$x$$ :::note"


def test_a_block_after_math_in_the_criteria_refuses_the_ask(
    checkout: Path, fake: FakePlannotator
) -> None:
    """The check of the criteria's fences and blocks (`model/criteria/inbox_fences.py`) refuses
    it before anything is written."""
    owner = "3. The row shows the owner."
    waiting(
        checkout,
        Criteria(reads=(read_of(),)),
        BOARD.replace(owner, f"{owner}\n   {BLOCK_AFTER_MATH}"),
    )
    found = refused(checkout, fake, None)
    assert found.code == "open-block"
    assert BLOCK_AFTER_MATH in found.why


def test_a_block_after_math_in_the_cards_refuses_the_ask(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    cards = cards_file(tmp_path, f"{BLOCK_AFTER_MATH}\n\n{CARD_3}")
    found = refused(checkout, fake, cards)
    assert found.code == "open-block"
    assert BLOCK_AFTER_MATH in found.why


def test_criterion_2_a_card_with_no_lems_read_line_is_refused(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    bare = CARD_3.replace("Lem's read: a,", "My view: a,")
    found = refused(checkout, fake, cards_file(tmp_path, bare))
    assert found.code == "criteria-cards"
    assert "the card of criterion 3 has no Lem's read: line" in found.why


def test_an_old_read_with_no_numbers_needs_as_many_criterion_cards_as_it_flagged(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    old = PersonaRead(
        by="lem",
        started=world.EARLY,
        ended=world.EARLY,
        asked=3,
        answered=3,
        families=("opus",),
        criteria=5,
        flagged=2,
        digest=DIGEST,
    )
    waiting(checkout, Criteria(reads=(old,)))
    found = refused(checkout, fake, cards_file(tmp_path, CARD_3))
    assert found.code == "criteria-cards"
    assert "flagged 2 criteria" in found.why
    two = f"{CARD_3}\n{CARD_3.replace('Criterion 3', 'Criterion 4')}"
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, two)
    )
    assert "### Criterion 4: unclear" in body_of(fake)


def test_criterion_3_an_obstacle_of_the_code_check_needs_its_card_and_its_detail_is_folded(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of(),), grilling=grilling_of(BOARD)))
    found = refused(checkout, fake, None)
    assert found.code == "criteria-cards"
    assert f"an obstacle of {world.SLUG} at {PLACE}" in found.why
    assert f"### Obstacle K: {PLACE}" in found.fix
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, OBSTACLE_1)
    )
    body = body_of(fake)
    card = OBSTACLE_1.rstrip("\n")
    assert f"{card}\n\n{UNDER_CARD}" in body
    in_order(
        body,
        PROMPT,
        "5. The row keeps its place",
        "### Obstacle 1: board/rows.py:12",
        "<details>\n<summary>What the code check found</summary>",
        f"at `{PLACE}`: The row has no owner field.",
    )


def test_criterion_3_obstacle_cards_are_numbered_from_1(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of(),), grilling=grilling_of(BOARD)))
    two = OBSTACLE_1.replace("Obstacle 1", "Obstacle 2")
    found = refused(checkout, fake, cards_file(tmp_path, two))
    assert found.code == "criteria-cards"
    assert "numbered [2], not 1, 2, 3 in order" in found.why


def test_an_obstacle_of_the_criteria_before_his_change_needs_no_card(
    checkout: Path, fake: FakePlannotator
) -> None:
    """The grilling read other criteria than those the page shows: nobody grilled this text,
    and its line says so in the fold."""
    waiting(checkout, Criteria(reads=(read_of(),), grilling=grilling_of(FULL)))
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    assert "nobody grilled the new text" in body_of(fake)


def test_criterion_6_a_card_over_80_words_is_refused_with_its_count_and_nothing_goes_out(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    # The card of criterion 3 counts 75 words; the refusal's count of the long one says 112.
    words = 112 - 75
    long = CARD_3.replace("shows a name.", "shows a name." + " more" * words)
    found = refused(checkout, fake, cards_file(tmp_path, long))
    assert found.code == "ask-words"
    assert found.why.endswith("the card of criterion 3 has 112 words, 80 at most")
    assert "closed fold" in found.fix
    folded = CARD_3.replace(
        "shows a name.",
        "shows a name.\n\n<details>\n<summary>More</summary>\n\n"
        + " more" * words
        + "\n\n</details>",
    )
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, folded)
    )
    assert "### Criterion 3" in body_of(fake)


def test_criterion_6_the_cards_files_other_text_over_150_words_is_refused(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    other = " ".join(["word"] * 151)
    found = refused(checkout, fake, cards_file(tmp_path, f"{other}\n\n{CARD_3}"))
    assert found.code == "ask-words"
    assert found.why.endswith("the text outside the cards has 151 words, 150 at most")
    fits = " ".join(["word"] * 150)
    criteria_put.put(
        checkout,
        world.SLUG,
        world.SESSION,
        fake,
        cards_file(tmp_path, f"{fits}\n\n{CARD_3}"),
    )
    in_order(body_of(fake), "5. The row keeps", fits, "### Criterion 3")


def test_criterion_6_lems_own_lines_are_not_counted(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """Long criteria, a long note of his, long directions and long answers of the readers go
    out: only the session's cards are counted."""
    long = " ".join(["also"] * 400)
    text = BOARD.replace("in one row.", f"in one row, {long}.")
    waiting(checkout, Criteria(reads=(read_of((3,)),)), text)
    folder = world.folder_of(checkout)
    (folder / "criteria-read.md").write_text(long, encoding="utf-8")
    (folder / "directions.md").write_text(long, encoding="utf-8")
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, CARD_3)
    )
    assert body_of(fake).count(long) == 3


def test_criterion_10_lems_line_stands_inside_the_question_and_his_yes_approves_the_criteria(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, CARD_3)
    )
    body = body_of(fake)
    parsed = the_question(body)
    (block,) = parsed.blocks
    lines = body.split("\n")
    inside = "\n".join(lines[block.first - 1 : block.last])
    assert LEMS_LINE in inside
    answer = ThreadAnswer(selected=("Yes",), note=None)
    reply = fake.owner_answers("msg_1", {"msg_1/q-1": answer}, "Answered 1 question.")
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.approval) == ("yes", 1)


def test_criterion_10_a_note_that_names_a_criterion_is_read_as_a_note_and_approves_nothing(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, CARD_3)
    )
    answer = ThreadAnswer(selected=("No",), note="3b")
    reply = fake.owner_answers("msg_1", {"msg_1/q-1": answer}, "Answered 1 question.")
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.pick) == ("note", "No")
    assert [note.words for note in took.notes] == ["3b"]
    assert world.read(checkout).task.criteria.approvals == ()


def test_criterion_10_his_note_stands_quoted_inside_the_question_when_the_criteria_come_again(
    checkout: Path, fake: FakePlannotator
) -> None:
    waiting(checkout, Criteria(reads=(read_of(),)), BOARD + LOAD)
    typed.typed(checkout, world.SLUG, "why 60?")
    typed.unchanged(checkout, world.SLUG)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    body = body_of(fake)
    parsed = the_question(body)
    (block,) = parsed.blocks
    inside = "\n".join(body.split("\n")[block.first - 1 : block.last])
    assert f"{LEMS_LINE}\n\nThe owner's note:\n\n> why 60?\n\n- [ ] Yes" in inside


def test_criterion_11_the_fast_tracks_one_criterion_stays_a_line_with_no_card_and_no_fold(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    small = (
        "## Acceptance criteria\n\nSize: small, because it is one word of the README.\n\n"
        "1. The README says receive, not recieve.\n"
    )
    world.inbox_criteria_task(checkout, small)
    (world.folder_of(checkout) / "directions.md").write_text(
        DIRECTIONS, encoding="utf-8"
    )
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    body = body_of(fake)
    assert "<details>" not in body
    assert LEMS_LINE not in body
    (ask,) = world.read(checkout).task.asks
    assert ask.kind == "line"
    # Somebody else wrote the request: the one line inside the question says so (decision 32).
    why = "This task is not the owner's own request: someone else wrote its request."
    question = f":::question\n{PROMPT}\n\n{why}\n\n- [ ] Yes\n- [ ] No\n:::"
    assert body.startswith(
        f"# The criteria of {world.SLUG}\n\n{question}\n\n## Acceptance"
    )


def test_criterion_11_a_line_takes_no_cards(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    small = (
        "## Acceptance criteria\n\nSize: small, because it is one word of the README.\n\n"
        "1. The README says receive, not recieve.\n"
    )
    world.inbox_criteria_task(checkout, small)
    found = refused(checkout, fake, cards_file(tmp_path, CARD_3))
    assert found.code == "criteria-cards"
    assert "takes no card" in found.why


def test_criterion_11_a_line_whose_read_flagged_its_one_criterion_goes_out_with_no_card(
    checkout: Path, fake: FakePlannotator
) -> None:
    small = (
        "## Acceptance criteria\n\nSize: small, because it is one word of the README.\n\n"
        "1. The README says receive, not recieve.\n"
    )
    world.inbox_criteria_task(
        checkout, small, criteria=Criteria(reads=(read_of((1,)),))
    )
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    (ask,) = world.read(checkout).task.asks
    assert ask.kind == "line"
    assert "### Criterion" not in body_of(fake)


def test_a_clear_read_says_its_result_in_one_line_and_needs_no_card(
    checkout: Path, fake: FakePlannotator
) -> None:
    waiting(checkout, Criteria(reads=(read_of(),)))
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    body = body_of(fake)
    in_order(
        body,
        "- [ ] No\n:::",
        "3 test readers (personas) read these criteria, and no criterion is flagged.",
        "## Acceptance criteria",
    )
    assert "## The flags and obstacles" not in body


def test_a_skipped_read_puts_the_skips_line_under_the_question(
    checkout: Path, fake: FakePlannotator
) -> None:
    waiting(checkout, Criteria(skip="yes", skip_at=world.EARLY))
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    line = (
        "The personas did not read these criteria, because each names only the developer. "
        'To have them read first, answer "No, read them".'
    )
    assert skip.told(world.read(checkout).task.criteria) == line
    in_order(body_of(fake), "- [ ] No\n:::", line, "## Acceptance criteria")


# Three criteria before the owner's note: the first changes, the second stays, the third goes
# and two new ones take its place; the load grows.
BEFORE = """## Acceptance criteria

Size: full, because the export gets a new column and two readers of it.

1. A CSV export holds the gift note of an order: order 1042 with the note "for Ania" has
   that text in its row.
2. The export keeps the orders in the order of their dates.
3. An order with no gift note has an empty cell, not the word "None".

## The load

40,000 orders a month; an export of one month ends in under a minute.
"""
AFTER = """## Acceptance criteria

Size: full, because the export gets a new column and two readers of it.

1. A CSV export holds the gift note of an order in the column "Gift note": order 1042 with the
   note "for Ania" has that text in its row.
2. The export keeps the orders in the order of their dates.
3. An order with no gift note has no cell for it.
4. The column "Gift note" is the last column.

## The load

60,000 orders a month; an export of one month ends in under a minute.
"""
NOTE = "criterion 1 must name the column, and drop the empty cell"
FLAGGED = PersonaRead(
    by="lem",
    started=world.EARLY,
    ended=world.EARLY + timedelta(minutes=3),
    asked=4,
    answered=4,
    families=("opus", "sol"),
    criteria=3,
    flagged=1,
    digest=DIGEST,
)


def test_a_change_marks_each_pair_in_place_and_keeps_his_note_inside_the_question(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(FLAGGED,)), BEFORE)
    typed.typed(checkout, world.SLUG, NOTE)
    changed = tmp_path / "criteria-change.md"
    changed.write_text(AFTER, encoding="utf-8")
    change.changed(checkout, world.SLUG, changed, NOTE)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    body = body_of(fake)
    the_question(body)
    in_order(
        body,
        f"The owner's note:\n\n> {NOTE}\n\n- [ ] Yes",
        "4 test readers (personas) read these criteria before the owner's note changed them, "
        "and 1 criterion is flagged. Nobody reads this text again",
        '1. A CSV export holds the gift note of an order in the column "Gift note": order 1042 '
        'with the\n   note "for Ania" has that text in its row. (changed)\n\n'
        '   Before: A CSV export holds the gift note of an order: order 1042 with the note "for '
        'Ania" has that text in its row.\n\n2. The export keeps',
        "2. The export keeps the orders in the order of their dates.\n\n"
        'Before, criterion 3: An order with no gift note has an empty cell, not the word "None". '
        "(removed)\n\n3. An order with no gift note has no cell for it. (added)",
        '4. The column "Gift note" is the last column. (added)',
        "60,000 orders a month; an export of one month ends in under a minute.\n\nBefore:\n\n"
        "> 40,000 orders a month; an export of one month ends in under a minute.",
    )
    assert "dates. (changed)" not in body
    assert "## What the owner's note changed" not in body


def test_a_cards_file_with_a_block_or_a_missing_picture_is_refused_and_writes_nothing(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    blocked = f"{CARD_3}\n:::question\nWhich?\n- [ ] A\n- [ ] B\n:::\n"
    found = refused(checkout, fake, cards_file(tmp_path, blocked))
    assert found.code == "cards-markdown"
    assert "opens a block of the owner's Inbox" in found.why
    pictured = f"{CARD_3}\n![The row](shots/row.png)\n"
    missing = refused(checkout, fake, cards_file(tmp_path, pictured))
    assert missing.code == "cards-markdown"
    assert "the picture shots/row.png is not there" in missing.why
    fenced = f"{CARD_3}\n```\nan answer\n"
    assert refused(checkout, fake, cards_file(tmp_path, fenced)).code == "open-fence"
    heading = CARD_3.replace("### Criterion 3:", "### Flag 3:")
    wrong = refused(checkout, fake, cards_file(tmp_path, heading))
    assert (wrong.code, "is no card heading" in wrong.why) == ("criteria-cards", True)


def test_a_picture_of_a_card_is_copied_into_the_ask(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(read_of((3,)),)))
    picture = tmp_path / "session" / "shots" / "row.png"
    picture.parent.mkdir(parents=True)
    picture.write_bytes(b"\x89PNG row")
    pictured = f"{CARD_3}\n![The row](shots/row.png)\n"
    said = criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, cards_file(tmp_path, pictured)
    )
    copy = world.folder_of(checkout) / f"ask/{said.ask}/media/1-row.png"
    assert copy.read_bytes() == b"\x89PNG row"
    assert f"![The row]({copy})" in body_of(fake)


def test_cards_go_only_with_the_criteria(
    checkout: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    waiting(checkout, Criteria())
    ask = world.ask_file(tmp_path / "session", world.LINE_ASK)
    cards = cards_file(tmp_path, CARD_3)
    argv = ["--repo", str(checkout), "ask", "put", world.SLUG, "--file", str(ask)]
    code = lazy.main([*argv, "--cards", str(cards)])
    assert code == 2
    assert "--cards goes with --criteria" in capsys.readouterr().err
    assert lazy.main([*argv[:-2], "--criteria", "--above", str(cards)]) == 2
