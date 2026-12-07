"""The words the owner reads of the session's text, and the limit of a page the session writes
whole: `lem ask put SLUG --file FILE` refuses one over 300 words outside its closed folds, and a
question that is one line meets no limit (criteria 6, its last part, and 11 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`; the count,
`model/asks/words_read.py`)."""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import checked
from lem.kernel.errors import Refusal
from lem.model.asks import reading, words_read
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def words(count: int) -> str:
    """A paragraph of `count` words."""
    return " ".join(["word"] * count)


def fold(inside: str, *, opened: bool = False) -> str:
    """A fold with the title "The detail" and `inside` under it, closed unless `opened`."""
    tag = "<details open>" if opened else "<details>"
    return f"{tag}\n<summary>The detail</summary>\n\n{inside}\n\n</details>\n"


def test_a_text_counts_as_wc_counts_it() -> None:
    assert words_read.counted("Approve the  criteria\nof export-notes-in-order?\n") == 5


def test_a_closed_fold_counts_nothing_and_an_open_one_counts_its_words() -> None:
    text = f"{words(3)}\n\n{fold(words(500))}\n{fold(words(7), opened=True)}"
    # The open fold's title, "The detail", is two words it shows; its tags are none.
    assert words_read.counted(text) == 3 + 2 + 7


def test_a_fold_on_one_line_and_a_fold_inside_a_closed_one_count_nothing() -> None:
    nested = (
        f"<details><summary>Outer</summary>\n{fold(words(9), opened=True)}</details>"
    )
    text = f"<details><summary>One line</summary> {words(40)} </details> {words(2)}\n{nested}"
    assert words_read.counted(text) == 2


def test_a_fold_tag_in_inline_code_is_text_and_opens_no_fold() -> None:
    text = "Move the detail into a `<details>` fold, and the rest ``</details> <details>`` too."
    assert words_read.counted(text) == len(text.split())
    words_read.balanced(text, "cards.md", "ask-words")


def test_a_chart_counts_the_words_of_its_labels_and_no_arrow() -> None:
    chart = (
        "```mermaid\n"
        "flowchart TD\n"
        '  A["The question first"] --> B{"Which question?"}\n'
        '  B -->|"a breaker"| C["Help, Park or Drop"]\n'
        "```\n"
    )
    # `A["The`, `question`, `first"]`, `B{"Which`, `question?"}`; `B`, `-->|"a`, `breaker"|`,
    # `C["Help,`, `Park`, `or`, `Drop"]`: each token with a letter, and none for a bare `-->` or
    # the line `flowchart TD`.
    assert words_read.counted(chart) == 5 + 7


def test_a_code_fence_counts_its_words_and_not_its_marks() -> None:
    assert words_read.counted("```bash\nlem ask put SLUG --file FILE\n```\n") == 6


def test_a_fold_inside_a_code_fence_is_code() -> None:
    sample = "```markdown\n<details>\nkept\n</details>\n```\nafter it\n"
    assert words_read.counted(sample) == 3 + 2


def test_the_limits_are_in_the_code() -> None:
    assert (words_read.CARD, words_read.CARDS_OTHER, words_read.WHOLE) == (80, 150, 300)


# A page of one question with options that say what each causes, and `count` words of context.
def page(count: int, folded: str = "") -> str:
    """A page whose text outside its title and its block holds `count` words."""
    return (
        "# The export of notes in order\n\n"
        ":::question\n"
        "Which export form?\n\n"
        "- [ ] A — one file for every note\n"
        "- [ ] B — one file for each day\n\n"
        "Recommended: A\n"
        ":::\n\n"
        f"{words(count)}\n\n{folded}"
    )


def counted_ask(text: str) -> int:
    """The words `lem ask put` counts of the ask `text`."""
    return checked.counted_of(text, reading.read(text, "ask.md"))


def test_a_page_over_300_words_outside_its_closed_folds_is_refused_and_nothing_goes_out(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    text = page(400)
    # The block as `wc -w` splits it: its two marks, its question (3), two options with what
    # each causes (10 each, `-`, `[` and `]` too) and its guess (2): 27 words.
    assert counted_ask(text) == 427
    path = world.ask_file(tmp_path / "session", text)
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, path)
    assert refused.value.code == "ask-words"
    assert refused.value.why == (
        f"{path}: the page has 427 words outside its closed folds, 300 at most"
    )
    assert "closed fold" in refused.value.fix
    assert world.read(checkout).task.asks == ()
    assert fake.messages == []


def test_a_page_with_its_detail_in_a_closed_fold_goes_out(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    text = page(273, fold(words(400)))
    assert counted_ask(text) == 300
    said = world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text))
    assert said.kind == "page"


def test_a_line_counts_none_so_a_one_line_question_meets_no_limit(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    long = world.LINE_ASK.replace(
        "Keep the empty cell for a missing note?", f"Keep {words(320)}?"
    )
    in_words = (
        "# The name\n\n:::question-text\nWhat should the export be called?\n:::\n"
    )
    assert [counted_ask(one) for one in (world.LINE_ASK, in_words, long)] == [0, 0, 0]
    said = world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", long))
    assert said.kind == "line"


def test_the_lines_inside_a_line_s_block_past_its_prompt_and_options_count(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """Review 1, should 1: only the marks, the prompt, the options and the guess of a line's
    block are what the terminal says; prose between them is read in the Inbox, and counts."""
    text = world.LINE_ASK.replace(
        "Keep the empty cell for a missing note?\n",
        f"Keep the empty cell for a missing note?\n{words(500)}\n",
    )
    assert counted_ask(text) == 500
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text))
    assert refused.value.code == "ask-words"
    assert "the page has 500 words outside its closed folds, 300 at most" in (
        refused.value.why
    )
    assert fake.messages == []


def test_a_file_of_prose_around_one_bare_yes_or_no_counts_as_a_page(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    text = world.LINE_ASK.replace(
        "# The empty cell\n", f"# The empty cell\n\n{words(301)}\n"
    )
    assert counted_ask(text) == 301
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text))
    assert refused.value.code == "ask-words"
    assert "the page has 301 words outside its closed folds, 300 at most" in (
        refused.value.why
    )
