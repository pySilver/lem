"""The launcher that `lem` and `lem-hook` start first (the plan fresh-lem-after-each-merge, task
2): a checkout, a build of `main` itself, and a Mac whose switch in Lem's home folder says
`release` or that has no switch, as every developer's Mac, run their own code; and when the switch
says `main` and the build's `lem-hook` is not there or not executable, `lem-hook` runs the
release's own, so the hooks of a session never fail for it.

Each case makes Lem's home folder of the plan's "How it works" in a throwaway folder: the switch
`runs`, the build `main/builds/COMMIT/` with its `.venv/bin/lem` and `lem-hook`, and the link
`main/current`. The build's commands end with exit 3, as a build of a merge that breaks `lem`.
"""

from typing import TYPE_CHECKING

import pytest

from lem import launch

if TYPE_CHECKING:
    from pathlib import Path

COMMIT = "abc1234"
# What the build's `.venv/bin` holds for each command, in each state of a case.
WHOLE = "whole"
NOT_EXECUTABLE = "not executable"
NONE = "none"


def lem_home(tmp_path: Path, switch: str | None, build: str = WHOLE) -> dict[str, str]:
    """Lem's home folder under `tmp_path` with the switch `switch` (no file for None) and the
    build of `main` in the state `build`; the environment that names it."""
    config = tmp_path / "config"
    home = config / "lem"
    home.mkdir(parents=True)
    if switch is not None:
        (home / "runs").write_text(f"{switch}\n", encoding="utf-8")
    if build != NONE:
        folder = home / "main" / "builds" / COMMIT
        commands = folder / ".venv" / "bin"
        commands.mkdir(parents=True)
        for name in ("lem", "lem-hook"):
            command = commands / name
            command.write_text("#!/bin/sh\nexit 3\n", encoding="utf-8")
            command.chmod(0o755 if build == WHOLE else 0o644)
        (folder / "built").write_text(f"{COMMIT}\n", encoding="utf-8")
        (home / "main" / "current").symlink_to(folder)
    return {"XDG_CONFIG_HOME": str(config), "HOME": str(tmp_path / "user")}


def installed(tmp_path: Path) -> str:
    """The package folder of an installed app, as Homebrew's: it holds `data`."""
    package = tmp_path / "cellar" / "lem" / "libexec" / "site-packages" / "lem"
    (package / "data").mkdir(parents=True)
    return str(package)


def checkout(folder: Path) -> str:
    """The package folder `src/lem` of a checkout of Lem's repository at `folder`."""
    (folder / "skills" / "lem").mkdir(parents=True)
    (folder / "skills" / "lem" / "SKILL.md").write_text("# lem\n", encoding="utf-8")
    package = folder / "src" / "lem"
    package.mkdir(parents=True)
    return str(package)


@pytest.mark.parametrize(
    ("switch", "app"),
    [
        pytest.param("release", "installed", id="the switch says release"),
        pytest.param(None, "installed", id="no switch, as on every other Mac"),
        pytest.param("main", "worktree", id="a worktree's own .venv"),
        pytest.param("main", "build", id="the build of main itself"),
    ],
)
def test_the_release_a_mac_with_no_switch_a_checkout_and_the_build_run_their_own_code(
    tmp_path: Path, switch: str | None, app: str
) -> None:
    tmp_path = tmp_path.resolve()
    environ = lem_home(tmp_path, switch)
    packages = {
        "installed": lambda: installed(tmp_path),
        "worktree": lambda: checkout(tmp_path / "worktree"),
        "build": lambda: checkout(
            tmp_path / "config" / "lem" / "main" / "builds" / COMMIT
        ),
    }
    package = packages[app]()
    for program, words in (("lem", ["version"]), ("lem-hook", ["corrections"])):
        routed = launch.route(program, words, environ, package)
        assert routed.act == "here", (program, routed)


@pytest.mark.parametrize("build", [NONE, NOT_EXECUTABLE])
def test_lem_hook_runs_the_release_when_the_switch_says_main_and_no_build_runs(
    tmp_path: Path, build: str
) -> None:
    tmp_path = tmp_path.resolve()
    environ = lem_home(tmp_path, "main", build)
    routed = launch.route("lem-hook", ["corrections"], environ, installed(tmp_path))
    assert routed.act == "here"
