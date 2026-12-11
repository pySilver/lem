"""The board server's replace rule on a Mac with a switch (the plan fresh-lem-after-each-merge,
task 4): the switch in Lem's home folder alone decides. The install it names now, the build that
the link `current` names for `main` or the installed app for `release`, replaces a running server
of another install; an install it does not name replaces none, whatever its release. With no
switch file, the rule of today: another install replaces only at a higher release. A server of an
install the switch does not name runs no merge from its start (decision 16 of the task's log): the
look at its start shuts its gate of merges, so a late `serve ensure` of the release on a Mac that
runs `main` cannot run a merge whose save drops a key that `main` added.

Each case lays out Lem's home folder of the plan's "How it works" in a throwaway folder: the
switch `runs`, two builds of `main` under `main/builds/`, the older and the one `current` names,
and an installed app, as Homebrew's, whose package holds `data`.
"""

import threading
from pathlib import Path
from typing import NamedTuple

import pytest

from lem.board import handover, install
from lem.board.duties.memory import Memory
from lem.board.facts import Install
from lem.kernel import paths

OLDER = "aaa1111"
CURRENT = "bbb2222"
RELEASE_COMMIT = "20d124433"


class Row(NamedTuple):
    """One case: the switch (None for no file), the install that asks and its release, the
    install whose server runs and its release, and whether the one replaces the other."""

    switch: str | None
    mine: str
    mine_version: str
    theirs: str
    theirs_version: str
    replaces: bool


ROWS = (
    pytest.param(
        Row("main", "current", "0.4.29", "release", "0.4.29", replaces=True),
        id="main: the merge's build takes the board from the release at one release",
    ),
    pytest.param(
        Row("main", "current", "0.4.29", "older", "0.4.29", replaces=True),
        id="main: the merge's build takes the board from the build before it",
    ),
    pytest.param(
        Row("main", "older", "0.4.29", "current", "0.4.29", replaces=False),
        id="main: the build before takes nothing back",
    ),
    pytest.param(
        Row("main", "release", "0.4.31", "current", "0.4.30", replaces=False),
        id="main: a higher release that the switch does not name replaces none",
    ),
    pytest.param(
        Row("release", "release", "0.4.29", "current", "0.4.30", replaces=True),
        id="release: the release takes the board from a higher build of main",
    ),
    pytest.param(
        Row("release", "current", "0.4.30", "release", "0.4.29", replaces=False),
        id="release: a late serve ensure of main 0.4.30 does not take it back",
    ),
    pytest.param(
        Row(None, "release", "0.4.30", "current", "0.4.29", replaces=True),
        id="no switch: a higher release replaces",
    ),
    pytest.param(
        Row(None, "current", "0.4.29", "release", "0.4.30", replaces=False),
        id="no switch: a lower release does not",
    ),
)


def lem_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, switch: str | None
) -> dict[str, Install]:
    """Lem's home folder of this process under `tmp_path`, with the switch `switch`, the two
    builds and the link `current`, and an installed app; each install by its name, at a
    release 0.0.0 that each row sets (`at`)."""
    config = tmp_path / "config"
    home = config / "lem"
    home.mkdir(parents=True)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    if switch is not None:
        (home / "runs").write_text(f"{switch}\n", encoding="utf-8")
    builds = home / "main" / "builds"
    found: dict[str, Install] = {}
    for name, commit in (("older", OLDER), ("current", CURRENT)):
        package = builds / commit / "src" / "lem"
        package.mkdir(parents=True)
        (builds / commit / "built").write_text(f"{commit}\n", encoding="utf-8")
        found[name] = Install(version="0.0.0", package=str(package), stamp=1)
    (home / "main" / "current").symlink_to(builds / CURRENT)
    release = tmp_path / "cellar" / "lem" / "libexec" / "site-packages" / "lem"
    (release / "data").mkdir(parents=True)
    found["release"] = Install(
        version="0.0.0", commit=RELEASE_COMMIT, package=str(release)
    )
    return found


def at(one: Install, version: str) -> Install:
    """The install `one` at the release `version`."""
    return Install(
        version=version, commit=one.commit, package=one.package, stamp=one.stamp
    )


@pytest.mark.parametrize("row", ROWS)
def test_on_a_mac_with_a_switch_only_the_install_it_names_replaces_another(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, row: Row
) -> None:
    installs = lem_home(tmp_path.resolve(), monkeypatch, row.switch)
    mine = at(installs[row.mine], row.mine_version)
    theirs = at(installs[row.theirs], row.theirs_version)
    assert install.replaces(mine, theirs, settings_differ=False) is row.replaces


def test_a_server_of_an_install_the_switch_does_not_name_runs_no_merge_from_its_start(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    installs = lem_home(tmp_path.resolve(), monkeypatch, "main")
    memory = Memory()
    monkeypatch.setattr(handover, "MEMORY", memory, raising=False)
    for name, merges in (("release", False), ("current", True)):
        monkeypatch.setattr(paths, "PACKAGE", Path(installs[name].package))
        handover.watching(tmp_path / "board-home")
        kept = memory.of(tmp_path / f"shop-{name}")
        merge = threading.Thread(target=lambda: None)
        assert kept.start_merge("gift-note", merge) is merges, name
