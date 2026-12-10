"""C087 of the merged list: `BEFORE` is the release just before the version of
`.claude-plugin/plugin.json`, compared as numbers, with no number of a release in the test; and
X022, its input: `0.4.10` is after `0.4.9`.

A release that forgets to move `BEFORE` still leaves it older than the new version, so the order
alone cannot show the miss. The release before comes from the release tags of the checkout: it is
the greatest tag below the manifest's version. Between two releases the manifest names the newest
tag; in the release's own commit the new tag may not exist yet, and the greatest tag below the new
version is still the old release. A checkout with no tag below fails and names the fetch.

The case reads the manifest of this checkout through `kernel/release.py:named`, never the release
that `kernel/release.py:running` keeps for the process.
"""

import re
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from lem.kernel.release import named, newer, numbers
from lem.model.task.release import BEFORE

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

ROOT = Path(__file__).resolve().parents[3]
# A release tag: `v` and numbers joined by dots; a tag of another form is no release.
RELEASE = re.compile(r"v(\d+(?:\.\d+)*)")


def tags(root: Path) -> list[str]:
    """The releases the tags of the checkout at `root` name."""
    listed = subprocess.run(
        ["git", "-C", str(root), "tag", "--list", "v*"],
        capture_output=True,
        text=True,
        check=True,
    )
    found = (RELEASE.fullmatch(line.strip()) for line in listed.stdout.splitlines())
    return [one.group(1) for one in found if one]


def release_before(version: str, releases: Iterable[str]) -> str | None:
    """The greatest of `releases` below `version`, compared as numbers; none when no release is
    below it."""
    below = [one for one in releases if newer(version, one)]
    return max(below, key=numbers, default=None)


def row_c087_before_is_the_greatest_release_tag_below_the_version_of_plugin_json() -> (
    None
):
    version = named(ROOT)
    before = release_before(version, tags(ROOT))
    if before is None:
        pytest.fail(
            f"{ROOT} has no release tag below {version}: run `git fetch --tags` there, "
            "then run the case again",
            pytrace=False,
        )
    assert before == BEFORE


def row_x022_release_numbers_sort_as_numbers() -> None:
    assert release_before("0.4.11", ["0.4.9", "0.4.10", "0.4.11"]) == "0.4.10"
    assert newer("0.4.10", "0.4.9")


ROWS: tuple[Callable[[], None], ...] = (
    row_c087_before_is_the_greatest_release_tag_below_the_version_of_plugin_json,
    row_x022_release_numbers_sort_as_numbers,
)


@pytest.mark.parametrize(
    "row", ROWS, ids=[one.__name__.removeprefix("row_") for one in ROWS]
)
def test_release_before(row: Callable[[], None]) -> None:
    row()
