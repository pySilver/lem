"""What the pull request says of a change of the owner's help after its Yes-or-No ask
(`docs/plans/2026-12-07-change-ask-five-gaps.md`, criteria 3 and 4, decision 3).

A change pairs with its change back, as one line that says the criterion did not change, only
when the change back is the one the write of his No recorded: its reason names his ask, and its
moment is his No's. A change of the same criterion back to its text under the same decision that
a session records itself, after his Yes or while his answer waits, keeps its own line and its own
reason. A change whose every ask was withdrawn, with none answered, says that its ask was
withdrawn, not that his Yes or No waits, and still keeps the request from green.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import close, took_typed
from lem.app.asks.change_put import Asking
from lem.app.asks.took_out import Typed
from lem.app.decisions import criterion
from lem.app.landing import pr_changes
from lem.model.decisions.criterion import Asked
from lem.model.landing import green
from unit.asks.test_change_ask import (
    HELP,
    NOW,
    SESSION,
    WAS,
    changes_of,
    helped,
    recorded,
)
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask

BACK = "changed back on the owner's No"
THIRD = "An order with two gift notes has both in one cell."


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A building task with three approved criteria, stopped at breaker 1, which the owner's
    help, decision 2, settled."""
    return helped(tmp_path, f"{world.FULL}3. {THIRD}\n")


def answered(checkout: Path, ask: Ask, words: str) -> None:
    """His answer `words` to the ask `ask`, typed in the session."""
    typed = Typed(question=f"{ask.id}/1", words=words)
    took_typed.took(checkout, world.SLUG, typed, FakePlannotator(inbox_runs=False))


def help_changes(checkout: Path, asked: Asked) -> Ask:
    """The change `asked` of the owner's help, typed in the session; its ask."""
    asking = Asking(typed=True, claude=SESSION)
    criterion.recorded(
        checkout, world.SLUG, asked, (asking, FakePlannotator(inbox_runs=False))
    )
    return world.read(checkout).task.asks[-1]


def test_criterion_3_the_exact_reverse_after_his_yes_keeps_two_lines_and_waits(
    checkout: Path,
) -> None:
    recorded(checkout, FakePlannotator(inbox_runs=False), typed=True)
    (first_ask,) = world.read(checkout).task.asks
    answered(checkout, first_ask, "yes")
    back = Asked(
        how="changed",
        number=2,
        was=NOW,
        now=WAS,
        why="the old text names the word",
        decision=HELP,
    )
    second_ask = help_changes(checkout, back)
    record = world.read(checkout)
    first, second = changes_of(record)
    assert second_ask.change == second.id
    (reason,) = green.changed(record)
    assert (reason.key.kind, reason.key.subject) == (
        "criterion-changed",
        str(second.id),
    )
    assert reason.text is not None
    assert reason.text.endswith(green.WAITS)
    first_line, second_line = pr_changes.lines(record)
    assert first_line.startswith(f'- criterion 2: was "{WAS}", now "{NOW}"')
    assert pr_changes.UNCONFIRMED not in first_line
    assert second_line.startswith(f'- criterion 2: was "{NOW}", now "{WAS}"')
    assert second_line.endswith(pr_changes.UNCONFIRMED)
    assert BACK not in first_line + second_line
    assert first.id < second.id


def test_a_session_add_of_the_old_text_keeps_its_line_and_his_no_pairs_its_change_back(
    checkout: Path,
) -> None:
    """Plan talk, question 1: the removal of criterion 2, its old text added at 2 while his
    answer to the removal waits, then his No to the removal, which records its old text back
    at 3."""
    removal = Asked(how="removed", number=2, was=WAS, why="no word", decision=HELP)
    removal_ask = help_changes(checkout, removal)
    added = Asked(how="added", number=2, now=WAS, why="the text again", decision=HELP)
    added_ask = help_changes(checkout, added)
    answered(checkout, removal_ask, "No")
    record = world.read(checkout)
    removed, add, back = changes_of(record)
    assert (back.how, back.criterion, back.now) == ("added", 3, WAS)
    assert added_ask.change == add.id
    (reason,) = green.changed(record)
    assert reason.key.subject == str(add.id)
    assert reason.text is not None
    assert reason.text.endswith(green.WAITS)
    undone, add_line = pr_changes.lines(record)
    assert undone.startswith("- criterion 2: no change.")
    assert f"{BACK} (the owner answered No to the change of criterion 3" in undone
    assert f"(ask {removal_ask.id})" in undone
    assert add_line.startswith(f'- criterion 2: added, "{WAS}"')
    assert add_line.endswith(pr_changes.UNCONFIRMED)
    assert removed.id < add.id < back.id


def test_criterion_4_a_withdrawn_change_ask_says_so_and_keeps_the_request_from_green(
    checkout: Path,
) -> None:
    fake = FakePlannotator()
    third = Asked(
        how="changed",
        number=3,
        was=THIRD,
        now="An order with two gift notes has both.",
        why="the owner's help on breaker 1",
        decision=HELP,
    )
    criterion.recorded(checkout, world.SLUG, third, (Asking(claude=SESSION), fake))
    (ask,) = world.read(checkout).task.asks
    close.close(checkout, world.SLUG, (ask.id, "the breaker was replaced"), fake)
    record = world.read(checkout)
    (change,) = changes_of(record)
    (reason,) = green.changed(record)
    assert (reason.key.kind, reason.key.subject) == (
        "criterion-changed",
        str(change.id),
    )
    assert reason.text is not None
    assert not reason.text.endswith(green.WAITS)
    assert reason.text.endswith(green.WITHDRAWN)
    (line,) = pr_changes.lines(record)
    assert pr_changes.UNCONFIRMED not in line
    assert line.endswith(pr_changes.WITHDRAWN)
    again = Asked(
        how="changed",
        number=3,
        was="An order with two gift notes has both.",
        now="Two gift notes share one cell.",
        why="the lead's reading",
        by="lead",
    )
    criterion.recorded(checkout, world.SLUG, again, (Asking(claude=SESSION), fake))
    assert changes_of(world.read(checkout))[-1].now == "Two gift notes share one cell."
