"""Criterion 3 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: a sentence over 25
words of a guide or the README fails no case of a landing, and the landing's last line names it as
a note (tests/sentences.py, `levels.sentences_named`, `levels.sentence_note`)."""

import shutil
from typing import TYPE_CHECKING

import levels
import sentences
from unit.core.scratch import (
    AT_NIGHT,
    FAST_NAMES,
    TESTS,
    choice_of,
    green,
    landing_scratch,
    run_entry,
    run_merged,
    scratch,
)

if TYPE_CHECKING:
    from pathlib import Path

# A sentence of 27 words, and its first five as the note gives them.
LONG = (
    "Lem gives each task of a repository its own session, its own branch and its own "
    "builder, and it lands each green change after one fresh review."
)
FIRST = "Lem gives each task of"
SHORT = "Lem runs each task in its own session."
# The site's nav of a scratch checkout: one page, docs/index.md.
NAV = '[project]\nnav = [{"Home" = "index.md"}]\n'
# The case of the 25-word rule, which a landing's unit level ran until this criterion.
RULE_CASE = "test_no_sentence_of_a_guide_or_the_readme_has_more_than_25_words"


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


def test_a_landing_that_adds_a_sentence_of_27_words_to_the_readme_passes_with_a_note(
    tmp_path: Path,
) -> None:
    # Step 2 of criterion 3. The page of the site's nav holds a long sentence of its own, which
    # the task does not change, so the note leaves it out.
    (tmp_path / "zensical.toml").write_text(NAV)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.md").write_text(f"{LONG}\n")
    landing_scratch(tmp_path, {"README.md": f"# Lem\n\n{SHORT} {LONG}\n"})
    shutil.copy(TESTS / "sentences.py", tmp_path / "tests" / "sentences.py")
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 0, ran.stdout
    # The note alone, so that the parts the stop and the task's own case files gave the line
    # (criteria 1 and 6) are not this case's concern.
    last = ran.stdout.splitlines()[-1]
    assert last.endswith(
        f'; over the 25-word rule: README.md: 27 words, "{FIRST} ..."'
    ), last
    assert "docs/index.md" not in last


def test_a_sentence_of_27_words_in_the_readme_fails_no_case_of_the_guides(
    tmp_path: Path,
) -> None:
    # The unit level's case file of the guides, as the checkout under test holds it, runs on a
    # scratch whose README has a sentence of 27 words. Its other cases read files the scratch
    # does not hold and are not this criterion's concern; the case of the 25-word rule is.
    tests = scratch(tmp_path)
    guides = tests / "unit" / "guides"
    guides.mkdir()
    shutil.copy(TESTS / "unit" / "guides" / "test_guides.py", guides / "test_guides.py")
    (tests / "unit" / "cli").mkdir()
    shutil.copy(
        TESTS / "unit" / "cli" / "reading.py", tests / "unit" / "cli" / "reading.py"
    )
    shutil.copy(TESTS / "sentences.py", tests / "sentences.py")
    (tmp_path / "zensical.toml").write_text(NAV)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.md").write_text(f"{SHORT}\n")
    (tmp_path / "README.md").write_text(f"# Lem\n\n{SHORT} {LONG}\n")
    ran = run_entry(tmp_path, "--level", "unit", "tests/unit/guides/test_guides.py")
    said = ran.stdout.splitlines()
    nav = "unit.guides.test_guides.test_each_page_of_the_nav_is_a_file_of_docs_and_"
    assert any(line.startswith(f"ok   {nav}") for line in said), ran.stdout + ran.stderr
    failed = [line for line in said if line.startswith("FAIL ")]
    assert [line for line in failed if RULE_CASE in line] == []
