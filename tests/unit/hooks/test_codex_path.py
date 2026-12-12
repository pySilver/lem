"""The agent's PATH that the Codex hook works out reads a project's `.codex/config.toml` only
where the owner trusts that project in Codex, as Codex itself loads it: an untrusted clone's
`shell_environment_policy` starts no shell with its variables, so its `.zshenv` never runs."""

import os
from typing import TYPE_CHECKING

import pytest

from fakes.repo import run_git
from lem.hooks import codex_path

if TYPE_CHECKING:
    from pathlib import Path

# The PATH of the hook's own environment, and the one the project's settings give the agent.
HOOKS = "/usr/bin:/bin"
AGENTS = "/project/bin:/usr/bin:/bin"


def cloned(tmp_path: Path) -> tuple[Path, Path]:
    """A repository whose `.codex/config.toml` sets the agent's PATH and a `ZDOTDIR` of its
    own, whose `.zshenv` leaves a mark when it runs, with a linked worktree of it."""
    repo = tmp_path / "repo"
    repo.mkdir()
    run_git(repo, "init", "--quiet")
    run_git(repo, "commit", "--quiet", "--allow-empty", "-m", "start")
    worktree = tmp_path / "tree"
    run_git(repo, "worktree", "add", "--quiet", str(worktree))
    for checkout in (repo, worktree):
        (checkout / ".codex").mkdir()
        (checkout / ".codex" / "config.toml").write_text(
            "[shell_environment_policy]\n"
            f'set = {{ PATH = "{AGENTS}", ZDOTDIR = "{checkout}" }}\n'
        )
        (checkout / ".zshenv").write_text(f"touch {checkout}/ran\n")
    return repo, worktree


def codex_home(tmp_path: Path, trusted: str | None) -> Path:
    """The user's Codex settings: no login shell, so that no startup file of the machine
    changes the PATH, and the folder `trusted` as a trusted project when one is named."""
    home = tmp_path / "codex"
    home.mkdir()
    text = "allow_login_shell = false\n"
    if trusted is not None:
        text += f'\n[projects."{trusted}"]\ntrust_level = "trusted"\n'
    (home / "config.toml").write_text(text)
    return home


@pytest.mark.parametrize(
    ("trust", "place", "reads"),
    [
        (None, "repo", False),
        ("other", "repo", False),
        ("repo", "repo", True),
        ("repo", "tree", True),
    ],
)
def test_a_project_s_codex_settings_count_only_where_the_owner_trusts_it(
    tmp_path: Path, *, trust: str | None, place: str, reads: bool
) -> None:
    repo, worktree = cloned(tmp_path)
    folders = {"repo": repo, "tree": worktree, "other": tmp_path / "other"}
    trusted = None if trust is None else os.path.realpath(folders[trust])
    environ = {
        "PATH": HOOKS,
        "HOME": str(tmp_path),
        "CODEX_HOME": str(codex_home(tmp_path, trusted)),
    }
    cwd = os.path.realpath(folders[place])
    found = codex_path.agent_environ(environ, cwd)
    assert found is not None
    assert (found["PATH"] == AGENTS, "ZDOTDIR" in found) == (reads, reads)
    if not reads:
        assert not (folders[place] / "ran").exists()
