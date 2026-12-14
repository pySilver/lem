"""The lines a range removes, by file, which only git shows: the `Git` port gives each line of the
older commit that a range removes, a deleted file whole, with no pattern of paths and no
language, and a file whose diff git gives as binary by its path with no lines
(`GitChanges.removed`), in the CLI adapter and in the model of `tests/fakes/git.py`, so that the
first review round gets every test the change removes
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, criteria 4 and 5, rule D and task 4).

Each case runs the same story on real git in a throwaway repository and on `ModelGit`
(`ranges.py`).
"""

from typing import TYPE_CHECKING

import pytest

from contract import ranges

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git_changes import Removed

# A test file the branch deletes whole.
TEST_A = b"def test_a():\n    assert parse('2026-01-02')\n"
# A kept file of tests: the branch removes the case `test_b` and one row of a table.
TEST_B = b"""import pytest

ROWS = [
    ("mon", True),
    ("leap", False),
]


@pytest.mark.parametrize(("day", "kept"), ROWS)
def test_kept(day, kept):
    assert day


def test_b():
    assert refunds()
"""
TEST_B_AFTER = b"""import pytest

ROWS = [
    ("mon", True),
]


@pytest.mark.parametrize(("day", "kept"), ROWS)
def test_kept(day, kept):
    assert day
"""
# A kept file of tests in UTF-16, which git diffs as binary: the branch removes one of its cases.
WIDE = "def test_wide():\n    assert True\n\ndef test_gone():\n    assert True\n"
WIDE_AFTER = "def test_wide():\n    assert True\n"
FILES = {
    "tests/test_a.py": TEST_A,
    "tests/test_b.py": TEST_B,
    "tests/test_wide.py": WIDE.encode("utf-16"),
    "notes.md": b"Teh login.\n",
}


@pytest.fixture(params=ranges.KINDS)
def repository(request: pytest.FixtureRequest, tmp_path: Path) -> ranges.Repository:
    """The story's repository, on real git and on git's model."""
    return ranges.made(request.param, tmp_path)


def removed_by_file(
    repository: ranges.Repository, since: str, until: str
) -> dict[str, Removed]:
    """The removed lines of the range, by their file's path; each path once."""
    found = repository.port.removed(repository.where, since, until)
    by_path = {one.path: one for one in found}
    assert len(by_path) == len(found), found
    return by_path


def holds(lines: tuple[str, ...], text: str) -> bool:
    """Whether one of `lines` holds `text`."""
    return any(text in line for line in lines)


def test_each_removed_line_is_listed_by_file_and_a_binary_file_by_its_path(
    repository: ranges.Repository,
) -> None:
    base = ranges.tip_of(repository)
    repository.commit(dict(FILES), "test: the cases")
    setup = ranges.tip_of(repository)
    tip = repository.commit(
        {
            "tests/test_a.py": None,
            "tests/test_b.py": TEST_B_AFTER,
            "tests/test_wide.py": WIDE_AFTER.encode("utf-16"),
            "notes.md": b"The login.\n",
            "tests/test_new.py": b"def test_new():\n    assert True\n",
            "login.py": b"enabled = True\nlogged = True\n",
        },
        "refactor: fewer cases",
    )
    found = removed_by_file(repository, setup, tip)
    assert set(found) == {
        "tests/test_a.py",
        "tests/test_b.py",
        "tests/test_wide.py",
        "notes.md",
    }
    # a deleted file, whole
    for line in TEST_A.decode().splitlines():
        assert holds(found["tests/test_a.py"].lines, line), line
    # a case and a row removed from a kept file, and none of its kept lines
    kept_file = found["tests/test_b.py"].lines
    assert holds(kept_file, "def test_b():")
    assert holds(kept_file, "assert refunds()")
    assert holds(kept_file, '("leap", False),')
    assert not holds(kept_file, "def test_kept")
    assert not holds(kept_file, '("mon", True),')
    # a line of a file that is no test: the reviewer tells which lines are tests
    assert holds(found["notes.md"].lines, "Teh login.")
    assert not holds(found["notes.md"].lines, "The login.")
    # a file git diffs as binary: its path, with no lines
    assert found["tests/test_wide.py"].lines == ()
    # the range starts at its first commit: the setup's own lines are not the branch's
    assert removed_by_file(repository, base, setup) == {}


def test_a_range_that_only_adds_lines_removes_none(
    repository: ranges.Repository,
) -> None:
    base = ranges.tip_of(repository)
    tip = repository.commit(
        {
            "tests/test_new.py": b"def test_new():\n    assert True\n",
            "login.py": b"enabled = True\nlogged = True\n",
        },
        "feat: one more case",
    )
    assert repository.port.removed(repository.where, base, tip) == ()
