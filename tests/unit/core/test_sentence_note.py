"""The sentence parser and the landing note for criterion 3 of
`docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md`. The scratch landing and guide
cases live in `test_sentence_note_landing.py`.
"""

from typing import TYPE_CHECKING

import levels
import sentences
from unit.core.scratch import AT_NIGHT, FAST_NAMES, choice_of, green
from unit.core.test_sentence_note_landing import FIRST, LONG, NAV, SHORT

if TYPE_CHECKING:
    from pathlib import Path


def test_a_plain_sentence_of_27_words_is_long() -> None:
    assert sentences.words(LONG) == 27
    assert sentences.long_of("README.md", f"# Lem\n\n{SHORT} {LONG}\n") == [
        sentences.Long("README.md", 27, FIRST)
    ]


def test_a_paragraph_that_is_one_bold_sentence_is_that_sentence() -> None:
    # A bold run with no word after it is no lead-in: it is the sentence, and it counts.
    text = f"- **{LONG}**\n\n**{LONG}**\n"
    assert sentences.long_of("docs/index.md", text) == [
        sentences.Long("docs/index.md", 27, FIRST),
        sentences.Long("docs/index.md", 27, FIRST),
    ]


def test_a_bold_lead_in_counts_with_no_sentence() -> None:
    assert sentences.sentences(f"**The bar.** {LONG}") == [LONG]
    assert sentences.long_of("README.md", f"- **The bar.** {LONG}\n") == [
        sentences.Long("README.md", 27, FIRST)
    ]


def test_a_file_with_two_long_sentences_names_each_apart() -> None:
    other = LONG.replace("Lem gives", "Lem shows")
    text = f"{LONG} {SHORT}\n\n- {other}\n"
    assert sentences.long_of("README.md", text) == [
        sentences.Long("README.md", 27, FIRST),
        sentences.Long("README.md", 27, "Lem shows each task of"),
    ]


def test_a_colon_does_not_split_a_sentence() -> None:
    line = "The check names the missing part: GitHub Issues is off."
    assert sentences.sentences(line) == [line]


def test_the_guides_are_the_pages_of_the_sites_nav_and_the_readme(
    tmp_path: Path,
) -> None:
    (tmp_path / "zensical.toml").write_text(NAV)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.md").write_text(f"{LONG}\n")
    (tmp_path / "docs" / "plan.md").write_text(f"{LONG}\n")
    (tmp_path / "README.md").write_text(f"{SHORT}\n")
    assert sentences.guides(tmp_path) == ["docs/index.md", "README.md"]
    assert sentences.long_sentences(tmp_path) == [
        sentences.Long("docs/index.md", 27, FIRST)
    ]


def test_the_note_names_the_long_sentences_the_diff_changes_and_all_of_an_unread_diff() -> (
    None
):
    readme = sentences.Long("README.md", 27, FIRST)
    page = sentences.Long("docs/index.md", 31, "The board shows each task")
    found = (readme, page)
    changed = levels.Diff("origin/main", ("README.md", "src/lem/a.py"))
    assert levels.sentences_named(found, changed) == (readme,)
    assert levels.sentences_named(found, levels.Diff("origin/main", ())) == ()
    assert levels.sentences_named(found, levels.Diff(why="no base")) == found
    assert levels.sentence_note(()) == ""
    assert levels.sentence_note(found) == (
        f'over the 25-word rule: README.md: 27 words, "{FIRST} ..."; '
        'docs/index.md: 31 words, "The board shows each task ..."'
    )


def test_a_landing_line_ends_with_the_note_of_the_long_sentences(
    tmp_path: Path,
) -> None:
    choice = choice_of(tmp_path, "README.md")
    long = (sentences.Long("README.md", 27, FIRST),)
    assert levels.landing_line(green(*levels.FAST), choice, 0, None, long) == (
        f"total: collected 6, passed 6, skipped 0, failed 0; ran {FAST_NAMES}; "
        f"{AT_NIGHT}; against origin/main; "
        f'over the 25-word rule: README.md: 27 words, "{FIRST} ..."'
    )
