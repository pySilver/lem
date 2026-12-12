"""The launcher that `lem` and `lem-hook` start first (the plan fresh-lem-after-each-merge, task
2): an installed app whose switch in Lem's home folder says `main` replaces its own process with
the build of `main` that the link `current` names, with the same words; `lem use` always stays in
the release; a checkout, a build of `main` itself, and a Mac whose switch says `release` or that
has no switch run their own code; and when the switch says `main` and the build's command is not
there or not executable, `lem` refuses with the way back and `lem-hook` runs the release's own.

Each case makes Lem's home folder of the plan's "How it works" in a throwaway folder: the switch
`runs`, the build `main/builds/COMMIT/` with its `.venv/bin/lem` and `lem-hook`, and the link
`main/current`. The build's commands end with exit 3, as a build of a merge that breaks `lem`.
"""

import importlib
import json
import os
import sys
import tomllib
from pathlib import Path

import pytest

from lem import launch

COMMIT = "abc1234"
ROOT = Path(__file__).resolve().parents[3]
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


def build_command(environ: dict[str, str], program: str) -> str:
    """The real path of the command `program` of the build of `main`."""
    folder = Path(environ["XDG_CONFIG_HOME"]) / "lem" / "main" / "builds" / COMMIT
    return os.path.realpath(folder / ".venv" / "bin" / program)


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
    ("program", "words"),
    [
        pytest.param("lem", ["version"], id="lem version"),
        pytest.param(
            "lem", ["--repo", "/tmp/mybaze", "task", "list"], id="lem --repo task list"
        ),
        pytest.param("lem-hook", ["corrections"], id="lem-hook corrections"),
    ],
)
def test_an_installed_lem_whose_switch_says_main_runs_the_build_of_main(
    tmp_path: Path, program: str, words: list[str]
) -> None:
    tmp_path = tmp_path.resolve()
    environ = lem_home(tmp_path, "main")
    routed = launch.route(program, words, environ, installed(tmp_path))
    assert routed.act == "build"
    assert routed.path is not None
    assert os.path.realpath(routed.path) == build_command(environ, program)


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


def test_the_scripts_lem_and_lem_hook_start_the_launcher_which_replaces_its_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tmp_path = tmp_path.resolve()
    scripts = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]["scripts"]
    environ = lem_home(tmp_path, "main")
    for name, value in environ.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(launch, "PACKAGE", installed(tmp_path))
    calls: list[tuple[str, list[str]]] = []

    def replaced(path: str, args: list[str], *_rest: object) -> None:
        calls.append((os.path.realpath(path), list(args)[1:]))
        raise SystemExit(0)

    monkeypatch.setattr(os, "execv", replaced)
    monkeypatch.setattr(os, "execve", replaced)
    for program, word in (("lem", "version"), ("lem-hook", "corrections")):
        module, _, function = scripts[program].partition(":")
        assert module == launch.__name__, scripts[program]
        monkeypatch.setattr(sys, "argv", [f"/opt/homebrew/bin/{program}", word])
        with pytest.raises(SystemExit):
            getattr(importlib.import_module(module), function)()
    assert calls == [
        (build_command(environ, "lem"), ["version"]),
        (build_command(environ, "lem-hook"), ["corrections"]),
    ]


@pytest.mark.parametrize(
    "words",
    [
        pytest.param(["use", "release"], id="use release"),
        pytest.param(["use", "main"], id="use main"),
        pytest.param(["use"], id="use alone"),
        pytest.param(["--repo", "/tmp/mybaze", "use", "release"], id="--repo PATH use"),
        pytest.param(["--repo=/tmp/mybaze", "use", "release"], id="--repo=PATH use"),
    ],
)
def test_lem_use_stays_in_the_release_while_the_build_of_main_faults(
    tmp_path: Path, words: list[str]
) -> None:
    tmp_path = tmp_path.resolve()
    environ = lem_home(tmp_path, "main")
    routed = launch.route("lem", words, environ, installed(tmp_path))
    assert routed.act == "here"


@pytest.mark.parametrize("build", [NONE, NOT_EXECUTABLE])
def test_lem_refuses_with_the_way_back_when_the_switch_says_main_and_no_build_runs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
    build: str,
) -> None:
    tmp_path = tmp_path.resolve()
    environ = lem_home(tmp_path, "main", build)
    for name, value in environ.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(launch, "PACKAGE", installed(tmp_path))
    monkeypatch.setattr(sys, "argv", ["/opt/homebrew/bin/lem", "task", "list"])
    calls: list[str] = []

    def replaced(path: str, *_rest: object) -> None:
        calls.append(path)
        raise SystemExit(0)

    monkeypatch.setattr(os, "execv", replaced)
    monkeypatch.setattr(os, "execve", replaced)
    with pytest.raises(SystemExit) as ended:
        launch.lem()
    assert ended.value.code == 1
    assert calls == []
    printed = json.loads(capfd.readouterr().out)
    assert printed["ok"] is False
    assert printed["refusal"]["code"] == "no-main-build"
    assert "lem use release" in printed["refusal"]["fix"]


@pytest.mark.parametrize("build", [NONE, NOT_EXECUTABLE])
def test_lem_hook_runs_the_release_when_the_switch_says_main_and_no_build_runs(
    tmp_path: Path, build: str
) -> None:
    tmp_path = tmp_path.resolve()
    environ = lem_home(tmp_path, "main", build)
    routed = launch.route("lem-hook", ["corrections"], environ, installed(tmp_path))
    assert routed.act == "here"
