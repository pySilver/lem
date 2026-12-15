"""The tree of the tag of `BEFORE` (`before.py`): the folders a case names, extracted by `git
archive` (no checkout, no worktree, no branch) into a folder the case gives, for a child Python
that reads with the code of the release before.

The session fixture `release_src` of `tests/contract/conftest.py` extracts it once in each test
process, with `src`, `skills` and `agents`, and the cases of the release before share that copy
and only read it: `tests/contract/test_open_line_read_by_release.py`,
`tests/contract/test_split_read_by_release.py`, `tests/contract/test_review_read_by_release.py`,
`tests/contract/test_explainer_read_by_release.py` and
`tests/contract/test_again_read_by_release.py`. `move_before.py` keeps its own archive, since it
reads the tag of the release it is given, not `BEFORE`.

A case may read the tag of another release with `tag`: `newest` names the newest release tag the
checkout's `HEAD` holds, the release a Mac goes back to from `main` (`lem use release`), which
reads what an unreleased change on `main` writes while `BEFORE` still names the release before it
(`tests/contract/test_mockup_read_by_release.py`).
"""

import subprocess
import tarfile
from io import BytesIO
from pathlib import Path

import pytest

from fakes.repo import git_env
from unit.store.before import BEFORE

ROOT = Path(__file__).resolve().parents[3]
TAG = f"v{BEFORE}"


def newest() -> str:
    """The newest release tag `vX.Y.Z` that the checkout's `HEAD` holds; the case fails, with
    `git fetch --tags` as its fix, when git finds none."""
    ran = subprocess.run(
        [
            "git",
            "-C",
            str(ROOT),
            "describe",
            "--tags",
            "--abbrev=0",
            "--match",
            "v*.*.*",
        ],
        capture_output=True,
        env=git_env(),
        check=False,
        timeout=120,
        text=True,
    )
    if ran.returncode:
        pytest.fail(
            f"git describe found no release tag in {ROOT}: {ran.stderr.strip()}; run "
            "`git fetch --tags` there, then run the case again",
            pytrace=False,
        )
    return ran.stdout.strip()


def tree(folder: Path, names: tuple[str, ...], tag: str = TAG) -> Path:
    """The folders `names` of the tag `tag`, that of `BEFORE` by default, extracted into
    `folder`; `folder` itself. The case fails, with `git fetch --tags` as its fix, when git
    cannot archive the tag."""
    ran = subprocess.run(
        ["git", "-C", str(ROOT), "archive", "--format=tar", tag, *names],
        capture_output=True,
        env=git_env(),
        check=False,
        timeout=120,
    )
    if ran.returncode:
        said = ran.stderr.decode(errors="replace").strip()
        pytest.fail(
            f"git archive {tag} {' '.join(names)} failed in {ROOT}: {said}; run "
            "`git fetch --tags` there, then run the case again",
            pytrace=False,
        )
    with tarfile.open(fileobj=BytesIO(ran.stdout)) as archive:
        archive.extractall(folder, filter="data")
    return folder
