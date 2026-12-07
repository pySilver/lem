"""A `<details>` fold that never closes is refused in each text the session writes for the owner:
a card and the other text of the criteria page, a plan's summary, and an ask of `lem ask put
--file`. Each word after a fold left open would count nothing, and the page would fold it away
(`model/asks/words_read.py`, `balanced`)."""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.tasks import plan_summary
from lem.kernel.errors import Refusal
from lem.model.asks import cards_checked
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

WORDS = " ".join(["word"] * 400)
UNCLOSED = f"Three plain words.\n\n<details>\n<summary>More</summary>\n\n{WORDS}\n"
CARD = "### Criterion 1: unclear\n\nLem's read: a, since it is plain.\n"
PAGE = (
    "# The export of notes in order\n\n"
    ":::question\n"
    "Which export form?\n\n"
    "- [ ] A — one file for every note\n"
    "- [ ] B — one file for each day\n\n"
    "Recommended: A\n"
    ":::\n\n"
)


def test_a_card_with_a_fold_left_open_is_refused() -> None:
    card = CARD.replace("unclear\n\n", f"unclear\n\n{UNCLOSED}\n")
    with pytest.raises(Refusal) as refused:
        cards_checked.checked(card, "cards.md")
    assert refused.value.code == "ask-words"
    assert refused.value.why == (
        "cards.md: the card of criterion 1 opens 1 <details> fold(s) that no </details> closes"
    )


def test_the_text_outside_the_cards_with_a_fold_left_open_is_refused() -> None:
    with pytest.raises(Refusal) as refused:
        cards_checked.checked(f"{UNCLOSED}\n{CARD}", "cards.md")
    assert refused.value.code == "ask-words"
    assert "the text outside the cards opens 1" in refused.value.why


def test_a_plans_summary_with_a_fold_left_open_is_refused(tmp_path: Path) -> None:
    summary = tmp_path / "plan-summary.md"
    summary.write_text(UNCLOSED, encoding="utf-8")
    with pytest.raises(Refusal) as refused:
        plan_summary.checked(summary)
    assert refused.value.code == "summary-words"


def test_an_ask_with_a_fold_left_open_is_refused_and_nothing_goes_out(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    path = world.ask_file(tmp_path / "session", f"{PAGE}{UNCLOSED}")
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, path)
    assert refused.value.code == "ask-words"
    assert "</details> after its detail" in refused.value.fix
    assert world.read(checkout).task.asks == ()
    assert fake.messages == []
