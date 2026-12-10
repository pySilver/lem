"""The landing names a long sentence in its last line, and the guide cases pass it.

The scratch entry runs the code of the checkout under test. On the base, the entry has no
sentence parser of its own, and the guide cases still enforce the sentence limit.
"""

import shutil
from typing import TYPE_CHECKING

import pytest

from unit.core.scratch import (
    AT_NIGHT,
    ONE,
    TESTS,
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


def copy_sentence_parser(tests: Path) -> None:
    """Copy the checkout's parser when the scratch entry or guide cases use it."""
    parser = TESTS / "sentences.py"
    if parser.is_file():
        shutil.copy(parser, tests / parser.name)


def copy_guide_cases(tests: Path) -> None:
    """Copy the guide cases and their reading helper from the checkout under test."""
    for name in ("unit/guides/test_guides.py", "unit/cli/reading.py"):
        target = tests / name
        target.parent.mkdir()
        shutil.copy(TESTS / name, target)


def test_a_landing_that_adds_a_sentence_of_27_words_to_the_readme_passes_with_a_note(
    tmp_path: Path,
) -> None:
    # Step 2 of criterion 3. The page of the site's nav holds a long sentence of its own, which
    # the task does not change, so the note leaves it out.
    (tmp_path / "zensical.toml").write_text(NAV)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.md").write_text(f"{LONG}\n")
    tests = landing_scratch(tmp_path, {"README.md": f"# Lem\n\n{SHORT} {LONG}\n"})
    copy_sentence_parser(tests)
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
    copy_guide_cases(tests)
    copy_sentence_parser(tests)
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


@pytest.mark.parametrize("entry", ["{}", "7", '"index.md"'])
def test_a_bad_guide_entry_keeps_the_landing_failure_summary(
    tmp_path: Path, entry: str
) -> None:
    tests = landing_scratch(
        tmp_path, {"zensical.toml": f"[project]\nnav = [{entry}]\n"}
    )
    copy_guide_cases(tests)
    copy_sentence_parser(tests)
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 1, ran.stdout
    assert "collection failed: tests/unit/guides/test_guides.py" in ran.stdout
    last = ran.stdout.splitlines()[-1]
    assert last == (
        "total: collected 2, passed 2, skipped 0, failed 0, not collected 1 (unit 1); "
        f"ran gates ({ONE}), unit ({ONE}); "
        f"did not run: model, histories, contract, hooks; {AT_NIGHT}; against origin/main"
    ), ran.stdout
