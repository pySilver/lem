"""The git runner aims each git at the folder it names, whatever the caller's environment says
(C070): with real git over two repositories, a variable that names the second one changes no
answer git gives in the first, on both paths of the runner."""

from typing import TYPE_CHECKING

import pytest

from fakes.repo import git_env, run_git
from lem.adapters.git_cli_shell import Shell

if TYPE_CHECKING:
    from pathlib import Path

# Each variable, what it names in the second repository, and the read whose answer it changes
# (each checked by hand, git 2.55.0, 2026-12-11), with that answer in the first, and the path of
# the runner that reads it: each variable once, and each path twice.
AIMED = (
    ("GIT_DIR", ".git", ("rev-parse", "--absolute-git-dir"), ".git", "said"),
    ("GIT_WORK_TREE", ".", ("rev-parse", "--show-toplevel"), ".", "output"),
    ("GIT_COMMON_DIR", ".git", ("rev-parse", "--git-common-dir"), ".git", "said"),
    (
        "GIT_INDEX_FILE",
        ".git/index",
        ("rev-parse", "--git-path", "index"),
        ".git/index",
        "output",
    ),
)


def said(shell: Shell, where: Path, args: tuple[str, ...], path: str) -> str:
    """The answer of git through `Shell.said`, or through `Shell.output`."""
    if path == "said":
        return shell.said(where, *args)
    return shell.output(where, *args).decode().rstrip("\n")


@pytest.mark.parametrize(
    ("variable", "named", "args", "answer", "path"),
    AIMED,
    ids=[f"{row[0]}-{row[4]}" for row in AIMED],
)
def test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named(
    tmp_path: Path,
    variable: str,
    named: str,
    args: tuple[str, ...],
    answer: str,
    path: str,
) -> None:
    first, second = tmp_path / "a", tmp_path / "b"
    for repository in (first, second):
        repository.mkdir()
        run_git(repository, "init", "--quiet", "--initial-branch=main")
    shell = Shell(environ={**git_env(), variable: str(second / named)})
    found = said(shell, first, args, path)
    assert (first / found).resolve() == (first / answer).resolve()
