"""The question for one more fact after a bug was not reproduced (criterion 4 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 3): its one place is the board's server's
message in the owner's Inbox, which shows the hold's line, so `lem task investigated
--call not-reproduced` takes the question and keeps it in that line; its `say` is the one line
the session shows, with the board's address of the task's thread, and the session asks nothing
in the terminal."""

from datetime import date
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, cast

import pytest

from fakes.command import lem
from fakes.records import MOMENT
from fakes.served import served
from lem.records.holds import OwnerHold
from unit.task import spaces

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from fakes.command import Ran

SLUG = "invoice-total"
QUESTION = (
    "I ran the export of order 1042 twice and the refund of order 1043 once, and each total "
    "was right: which order showed the wrong total?"
)
FIX = (
    *("task", "investigated", SLUG, "--kind", "fix", "--call", "not-reproduced"),
    *("--line", "the totals I ran were right", "--not-reproduced"),
)


def why_of(ran: Ran) -> str:
    """The why of the refusal the command printed."""
    refusal = cast("dict[str, Any]", ran.envelope()["refusal"])
    return str(refusal["why"])


def test_criterion_4_the_fact_question_is_the_holds_line_and_the_sessions_one_line(
    tmp_path: Path,
) -> None:
    where = spaces.workspace(tmp_path / "shop")
    spaces.made(where, SLUG, status="building")
    board = served(where.checkout)
    ran = lem(*FIX, "--question", QUESTION, cwd=where.checkout)
    assert ran.code == 0, ran
    hold = spaces.read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert (hold.on, hold.line) == (
        "fact",
        f"the investigation waits for one more fact: {QUESTION}",
    )
    assert ran.envelope()["say"] == (
        f"The investigation waits for one more fact: {QUESTION} Answer in the Inbox "
        f"({board}/inbox/{SLUG}), or type your answer here."
    )


def test_not_reproduced_needs_its_question_and_no_other_call_takes_one(
    tmp_path: Path,
) -> None:
    where = spaces.workspace(tmp_path / "shop")
    spaces.made(where, SLUG, status="building")
    bare = lem(*FIX, cwd=where.checkout)
    assert bare.code == 1
    assert "question is one line" in why_of(bare)
    assert spaces.read(where, SLUG).task.hold is None
    plain = lem(
        *("task", "investigated", SLUG, "--kind", "fix", "--call", "full"),
        *("--line", "the refund counts twice", "--reproduced"),
        *("--where", "billing/invoice.py:total", "--question", QUESTION),
        cwd=where.checkout,
    )
    assert plain.code == 1
    assert "question goes with the call not-reproduced" in why_of(plain)


# The way a task runs, as its open writes it: the key `--auto`, and a night's open.
KEYED = MappingProxyType({"autonomous": True, "mode": "alone", "mode_since": MOMENT})
NIGHTS = MappingProxyType({**KEYED, "night": date(2026, 12, 7)})


@pytest.mark.parametrize(
    ("way", "held"), [(KEYED, False), (NIGHTS, True)], ids=["auto", "night"]
)
def test_a_task_the_key_opened_holds_nothing_for_the_fact_and_a_night_still_does(
    tmp_path: Path, way: Mapping[str, object], *, held: bool
) -> None:
    """Criterion 2 of `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`: an
    autonomous task asks the owner nothing, so a bug it did not reproduce puts no `fact` hold
    and says no line of his Inbox; a night's task keeps its hold and its Inbox send."""
    where = spaces.workspace(tmp_path / "shop")
    spaces.made(where, SLUG, status="building", **way)
    served(where.checkout)
    ran = lem(*FIX, "--question", QUESTION, cwd=where.checkout)
    assert ran.code == 0, ran
    hold = spaces.read(where, SLUG).task.hold
    assert (isinstance(hold, OwnerHold) and hold.on == "fact") is held
    assert (ran.envelope().get("say") is not None) is held
    assert spaces.read(where, SLUG).task.investigation is not None
