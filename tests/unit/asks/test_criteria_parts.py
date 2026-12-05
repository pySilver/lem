"""The parts of the criteria's ask above the criteria (the owner's rulings of 2026-11-17 and
2026-12-02; decision 26 of the task `questions-on-plannotator`): the personas' read with the
answers that flagged a criterion, the skip's line, his note, a change's pairs and loads, and his
directions, in the one message his Inbox shows and the page at the Mac opens, with the one
question last; and the refusals of an ask that lacks the session's part, or whose part would
break the message."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import criteria_put
from lem.app.criteria import change, typed
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.model.asks import reading
from lem.model.criteria import skip
from lem.records.approvals import PersonaRead
from lem.records.criteria import Criteria
from unit.asks import world
from unit.criteria.world import FULL, LOAD

if TYPE_CHECKING:
    from pathlib import Path

# The asks of a talk as Lem 0.4.23 sent them to the Inbox, where they still wait after the
# update (criterion 8 of `docs/plans/2026-12-05-one-question-one-place.md`).
pytestmark = pytest.mark.usefixtures("asked_as_before")

PROMPT = f"Approve the criteria of {world.SLUG}?"
DIGEST = "0" * 64
FLAGGED = PersonaRead(
    by="lem",
    started=world.EARLY,
    ended=world.EARLY + timedelta(minutes=3),
    asked=4,
    answered=4,
    families=("opus", "sol"),
    criteria=2,
    flagged=1,
    digest=DIGEST,
)
CLEAR = PersonaRead(
    by="lem",
    started=world.EARLY,
    ended=world.EARLY + timedelta(minutes=3),
    asked=4,
    answered=4,
    families=("opus", "sol"),
    criteria=2,
    digest=DIGEST,
)
SESSIONS_PART = """The Opus answers doubt criterion 2, the Sol answers do not.

**Criterion 2.** An order with no gift note has an empty cell, not the word "None".

> Ania (opus): "An empty cell or an empty string? My spreadsheet shows both the same."
"""
NOTE = "criterion 1 must name the column, and drop the empty cell"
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


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def waiting(checkout: Path, criteria: Criteria, text: str = FULL) -> None:
    """The criteria `text` wait for his yes, with the criteria's record `criteria`."""
    world.task(checkout, hold=world.CRITERIA, criteria=criteria)
    (world.folder_of(checkout) / "criteria.md").write_text(text, encoding="utf-8")


def part_file(tmp_path: Path, text: str = SESSIONS_PART) -> Path:
    return world.ask_file(tmp_path / "session", text, "above.md")


def body_of(fake: FakePlannotator) -> str:
    ((_, message),) = fake.messages
    return message.body


def above_the_criteria(body: str, *said: str) -> None:
    """Each of `said` stands in `body` above the criteria, in its order, and the one
    question of Yes and No stays last."""
    criteria = body.index("## Acceptance criteria")
    places = [body.index(one) for one in said]
    assert places == sorted(places)
    assert all(place < criteria for place in places)
    (block,) = reading.read(body, "message").blocks
    assert (block.prompt, [one.label for one in block.choices]) == (
        PROMPT,
        ["Yes", "No"],
    )
    assert body.rstrip().endswith(":::")


def refused(checkout: Path, fake: FakePlannotator, above: Path | None) -> Refusal:
    with pytest.raises(Refusal) as caught:
        criteria_put.put(checkout, world.SLUG, world.SESSION, fake, above)
    assert world.read(checkout).task.asks == ()
    assert fake.messages == []
    return caught.value


def test_a_read_that_flagged_a_criterion_puts_its_result_and_the_quoted_answers_above_the_criteria(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(FLAGGED,)))
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake, part_file(tmp_path))
    body = body_of(fake)
    above_the_criteria(
        body,
        "The personas read these criteria: 4 of 4 personas answered (opus, sol); "
        "1 of 2 criteria flagged.",
        "The Opus answers doubt criterion 2, the Sol answers do not.",
        '> Ania (opus): "An empty cell or an empty string?',
    )


def test_a_read_that_flagged_a_criterion_refuses_the_ask_without_the_sessions_part(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(FLAGGED,)))
    found = refused(checkout, fake, None)
    assert found.code == "personas-part"
    assert "flagged 1 of 2 criteria" in found.why
    assert "--above FILE" in found.fix
    blank = refused(checkout, fake, part_file(tmp_path, "\n\n"))
    assert blank.code == "personas-part"


def test_a_split_of_the_families_refuses_the_ask_without_the_sessions_part(
    checkout: Path, fake: FakePlannotator
) -> None:
    split = PersonaRead(
        by="lem",
        started=world.EARLY,
        ended=world.EARLY,
        asked=4,
        answered=4,
        families=("opus", "sol"),
        criteria=2,
        split=True,
        digest=DIGEST,
    )
    waiting(checkout, Criteria(reads=(split,)))
    found = refused(checkout, fake, None)
    assert found.code == "personas-part"
    assert "the model families split" in found.why


def test_a_clear_read_says_its_result_in_one_line_and_needs_no_part_of_the_session(
    checkout: Path, fake: FakePlannotator
) -> None:
    waiting(checkout, Criteria(reads=(CLEAR,)))
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    above_the_criteria(
        body_of(fake),
        "The personas read these criteria: 4 of 4 personas answered (opus, sol); "
        "no criterion flagged.",
    )


def test_a_skipped_read_puts_the_skips_line_above_the_criteria(
    checkout: Path, fake: FakePlannotator
) -> None:
    waiting(checkout, Criteria(skip="yes", skip_at=world.EARLY))
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    body = body_of(fake)
    line = (
        "The personas did not read these criteria, because each names only the developer. "
        'To have them read first, answer "No, read them".'
    )
    assert skip.told(world.read(checkout).task.criteria) == line
    above_the_criteria(body, line)


def test_a_change_puts_his_note_the_pairs_and_the_loads_above_the_new_criteria(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(FLAGGED,)), BEFORE)
    typed.typed(checkout, world.SLUG, NOTE)
    changed = tmp_path / "criteria-change.md"
    changed.write_text(AFTER, encoding="utf-8")
    change.changed(checkout, world.SLUG, changed, NOTE)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    body = body_of(fake)
    above_the_criteria(
        body,
        f"The owner's note:\n\n> {NOTE}",
        "The personas read these criteria before the owner's note changed them: 4 of 4 "
        "personas answered (opus, sol); 1 of 2 criteria flagged. Nobody reads this text again",
        "## What the owner's note changed",
        "- Changed:\n  - Before, criterion 1: A CSV export holds the gift note of an order:",
        '  - After, criterion 1: A CSV export holds the gift note of an order in the column "Gift',
        "- Removed:\n  - Before, criterion 3: An order with no gift note has an empty cell",
        "- Added:\n  - After, criterion 3: An order with no gift note has no cell for it.",
        '- Added:\n  - After, criterion 4: The column "Gift note" is the last column.',
        "The load before:\n\n> 40,000 orders a month;",
        "The load now:\n\n> 60,000 orders a month;",
    )
    assert "criterion 2: The export keeps" not in body


def test_his_note_stands_on_top_when_his_no_changed_no_criterion(
    checkout: Path, fake: FakePlannotator
) -> None:
    waiting(checkout, Criteria(reads=(CLEAR,)), FULL + LOAD)
    typed.typed(checkout, world.SLUG, "why 60?")
    typed.unchanged(checkout, world.SLUG)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    body = body_of(fake)
    above_the_criteria(body, "The owner's note:\n\n> why 60?", "The personas read")
    assert "## What the owner's note changed" not in body


def test_his_directions_stand_above_the_criteria(
    checkout: Path, fake: FakePlannotator
) -> None:
    waiting(checkout, Criteria(reads=(CLEAR,)))
    directions = "# Directions\n\n- Use tomlkit for this.\n"
    (world.folder_of(checkout) / "directions.md").write_text(directions)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    above_the_criteria(body_of(fake), "## Directions\n\n- Use tomlkit for this.")


def test_a_sessions_part_with_a_block_or_a_missing_picture_is_refused_and_writes_nothing(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(FLAGGED,)))
    blocked = f"{SESSIONS_PART}\n:::question\nWhich?\n- [ ] A\n- [ ] B\n:::\n"
    found = refused(checkout, fake, part_file(tmp_path, blocked))
    assert found.code == "above-markdown"
    assert "opens a block of the owner's Inbox" in found.why
    pictured = f"{SESSIONS_PART}\n![The cell](shots/cell.png)\n"
    missing = refused(checkout, fake, part_file(tmp_path, pictured))
    assert missing.code == "above-markdown"
    assert "the picture shots/cell.png is not there" in missing.why
    fenced = f"{SESSIONS_PART}\n```\nan answer\n"
    assert refused(checkout, fake, part_file(tmp_path, fenced)).code == "open-fence"


def test_a_picture_of_the_sessions_part_is_copied_into_the_ask(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    waiting(checkout, Criteria(reads=(FLAGGED,)))
    picture = tmp_path / "session" / "shots" / "cell.png"
    picture.parent.mkdir(parents=True)
    picture.write_bytes(b"\x89PNG cell")
    pictured = f"{SESSIONS_PART}\n![The cell](shots/cell.png)\n"
    said = criteria_put.put(
        checkout, world.SLUG, world.SESSION, fake, part_file(tmp_path, pictured)
    )
    copy = world.folder_of(checkout) / f"ask/{said.ask}/media/1-cell.png"
    assert copy.read_bytes() == b"\x89PNG cell"
    assert f"![The cell]({copy})" in body_of(fake)


def test_above_goes_only_with_the_criteria(
    checkout: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    waiting(checkout, Criteria())
    ask = world.ask_file(tmp_path / "session", world.LINE_ASK)
    above = part_file(tmp_path)
    argv = ["--repo", str(checkout), "ask", "put", world.SLUG, "--file", str(ask)]
    code = lazy.main([*argv, "--above", str(above)])
    assert code == 2
    assert "--above goes with --criteria" in capsys.readouterr().err
