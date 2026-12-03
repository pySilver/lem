"""Criteria that the owner's Inbox would read with a code fence left open are refused before they
reach him: the walk of Plannotator's reading on its own (backtick fences only, display math and
the text after its close, `:::` lines passed over), then the grilling's start, which refuses such
criteria before it writes anything, with a seat or with none."""

from typing import TYPE_CHECKING

import pytest

from lem.app.criteria import grill_start
from lem.kernel.errors import Refusal
from lem.model.criteria import inbox_fences
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

# 13 lines of criteria, so that the next line is line 14.
HEAD = world.FULL + world.LOAD
LINE = 14
OPEN = f"{HEAD}\n```python\nprint(1)\n"
CLOSED = f"{OPEN}```\n"
SEAT = '[seats]\nexperts = ["claude/opus:high"]\nfallback = false\n'
NO_SEAT = '[seats]\nexperts = ["codex/gpt-6.2-astra:high"]\nfallback = false\n'


def refusal(text: str) -> Refusal:
    with pytest.raises(Refusal) as caught:
        inbox_fences.checked(text, "criteria.md")
    return caught.value


def test_the_head_ends_on_line_13() -> None:
    assert OPEN.split("\n").index("```python") + 1 == LINE


def test_a_fence_that_never_closes_is_refused_at_its_line() -> None:
    found = refusal(OPEN)
    assert found.code == "open-fence"
    assert f"criteria.md: line {LINE} (" in found.why
    assert "(```python)" in found.why
    assert "close the fence" in found.fix


def test_the_same_fence_closed_goes_on() -> None:
    inbox_fences.checked(CLOSED, "criteria.md")


def test_backticks_inside_a_closed_tilde_block_are_open_in_the_inbox() -> None:
    text = f"{HEAD}\n~~~markdown\n```\nan example\n~~~\n"
    found = refusal(text)
    assert (found.code, f"line {LINE + 1} (" in found.why) == ("open-fence", True)
    inbox_fences.checked(f"{HEAD}\n~~~markdown\n```\nan example\n```\n~~~\n", "a")


def test_a_longer_fence_holds_shorter_ones_and_a_closing_line_may_carry_text() -> None:
    inbox_fences.checked("````markdown\n```python\nx\n```\n````\n", "a")
    inbox_fences.checked("```\nx\n``` and words after\n", "a")
    assert refusal("````\n```\n").code == "open-fence"


def test_a_fence_indented_under_a_list_item_counts() -> None:
    text = "1. A rule:\n\n   ```python\n   print(1)\n"
    assert "line 3 (" in refusal(text).why
    inbox_fences.checked(f"{text}   ```\n", "a")


def test_a_byte_order_mark_before_a_fence_is_a_space_as_the_inbox_trims_it() -> None:
    found = refusal("\ufeff```python\nx\n")
    assert (found.code, "line 1 (```python)" in found.why) == ("open-fence", True)
    inbox_fences.checked("\ufeff```python\nx\n\ufeff```\n", "a")
    assert "line 1 (" in refusal("\ufeff$$x$$ ```python\nx\n").why


def test_a_fence_after_a_math_close_on_its_line_opens() -> None:
    found = refusal(f"{HEAD}\n$$x$$ ```python\nprint(1)\n")
    assert (found.code, f"line {LINE} (" in found.why) == ("open-fence", True)
    found = refusal("$$\nx\n$$ ```python\nprint(1)\n")
    assert (found.code, "line 3 (" in found.why) == ("open-fence", True)
    inbox_fences.checked("\\[x\\] ```python\nprint(1)\n```\n", "a")


def test_math_with_no_close_before_a_blank_line_is_a_line_as_any_other() -> None:
    inbox_fences.checked("$$ x\n\n```\ny\n```\n", "a")
    assert "line 2 (" in refusal("$$ x\n```\n\ny $$\n").why
    # math that closes passes over the backticks inside it
    inbox_fences.checked("$$\n```\n$$\n", "a")


def test_a_block_after_a_math_close_is_refused() -> None:
    found = refusal(f"{HEAD}\n$$x$$ :::note\n")
    assert found.code == "open-block"
    assert f"line {LINE} (" in found.why
    assert "::: text on a line of its own" in found.fix


def test_a_question_line_and_math_alone_go_on() -> None:
    text = f"{HEAD}\n   :::question\n   - [ ] Drop the column\n   :::\n$$x$$\n$$x$$ words\n"
    inbox_fences.checked(text, "criteria.md")


def started_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, seats: str, text: str
) -> Path:
    checkout = world.workspace(tmp_path / "repo")
    (checkout / ".lem" / "settings.toml").write_text(seats, encoding="utf-8")
    programs = tmp_path / "bin"
    programs.mkdir()
    monkeypatch.setenv("PATH", str(programs))
    world.task(checkout, hold=world.INTERVIEW)
    world.sheet(checkout, text)
    return checkout


@pytest.mark.parametrize("seats", [SEAT, NO_SEAT], ids=["a seat", "no seat"])
def test_the_grilling_refuses_an_open_fence_before_it_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, seats: str
) -> None:
    checkout = started_in(tmp_path, monkeypatch, seats, OPEN)
    before = world.read(checkout)
    with pytest.raises(Refusal) as caught:
        grill_start.started(checkout, world.SLUG)
    assert caught.value.code == "open-fence"
    assert f"line {LINE} (" in caught.value.why
    after = world.read(checkout)
    assert (after.revision, after.task.criteria.grilling) == (before.revision, None)


def test_the_grilling_of_the_same_criteria_closed_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = started_in(tmp_path, monkeypatch, SEAT, CLOSED)
    started = grill_start.started(checkout, world.SLUG)
    assert [one.number for one in started.seats] == [1]
    assert world.read(checkout).task.criteria.grilling is not None
