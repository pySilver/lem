"""The board server's start and its replace (rows X091, X093 and X094 of area 12 of the merged
list of 2026-12-08): which install replaces a running server, with the owner's ruling "A newer
install replaces Lem's server at once" (2026-11-27) as a row of its own; the hand-over of a server
whose Homebrew keg an update moved, one successor for each reason; and the server's start, which
drops the variables of the session that started it.

No case starts a process or listens on a port. The hand-over's `launched` is a stand-in that
records its call and gives a child that ended. The start's socket is bound to port 0 with no
listen, and its serve is a stand-in that returns at once."""

import json
import os
import socket
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.board import handover, install, listening, opening, replaced, server
from lem.board.facts import Install
from lem.kernel import release

if TYPE_CHECKING:
    from collections.abc import Mapping

    from starlette.applications import Starlette

# The install of the running server, a build and a checkout, and the folder of another install.
RUNNING = Install(version="0.4.2", commit="a1b2c3d", package="/lem/one/lem")
CHECKOUT = replace(RUNNING, commit=None, stamp=1)
OTHER = "/lem/two/lem"
# The releases of three kegs of Homebrew, and the commit each was built from.
KEGS = {"0.4.1": "1111111", "0.4.2": "2222222", "0.4.3": "3333333"}
# Homebrew's place of a keg's package folder, below the keg.
SITE = Path("libexec") / "lib" / "python3.14" / "site-packages" / "lem"
# The variables of the session that started the server (`opening.SESSION`), each with a value.
SESSION = {
    "AGTERM_SESSION_ID": "a7f3",
    "AGT_SESSION_ID": "a7f3",
    "AGT_SOCKET": "/tmp/agterm.sock",
    "LEM_TASK": "export-notes",
    "LEM_PLUGIN_ROOT": "/lem/plugin",
    "CLAUDE_PLUGIN_ROOT": "/lem/plugin",
}


@dataclass(frozen=True, kw_only=True)
class Replace:
    """A row of the replace rule: the install that starts, the install of the running server,
    whether their settings differ, and whether the one replaces the other."""

    mine: Install
    theirs: Install = RUNNING
    settings_differ: bool = False
    replaces: bool


ROWS = {
    "another-install-at-a-higher-release": Replace(
        mine=replace(RUNNING, version="0.4.3", package=OTHER), replaces=True
    ),
    "another-install-at-the-same-release": Replace(
        mine=replace(RUNNING, package=OTHER), replaces=False
    ),
    "another-install-at-a-lower-release": Replace(
        mine=replace(RUNNING, version="0.4.1", package=OTHER), replaces=False
    ),
    "another-install-at-a-lower-release-with-other-settings": Replace(
        mine=replace(RUNNING, version="0.4.1", package=OTHER),
        settings_differ=True,
        replaces=False,
    ),
    "the-same-install-with-another-stamp": Replace(
        mine=replace(CHECKOUT, stamp=2), theirs=CHECKOUT, replaces=True
    ),
    "the-same-install-with-another-commit": Replace(
        mine=replace(RUNNING, commit="e4f5a6b"), replaces=True
    ),
    "the-same-install-with-other-settings": Replace(
        mine=RUNNING, settings_differ=True, replaces=True
    ),
    "the-same-install-with-the-same-code-and-settings": Replace(
        mine=RUNNING, replaces=False
    ),
}


@pytest.mark.parametrize("row", ROWS.values(), ids=ROWS.keys())
def test_replaces(row: Replace) -> None:
    """X091: another install replaces the running server only at a higher release; the same
    install replaces it when its code or its settings changed."""
    found = install.replaces(row.mine, row.theirs, settings_differ=row.settings_differ)
    assert found is row.replaces


@dataclass(frozen=True)
class Ended:
    """The child of a hand-over that ended at once, as the `ensure` that leaves the server."""

    def poll(self) -> int:
        """Its exit status: it ended."""
        return 0


def keg(prefix: Path, version: str) -> Path:
    """A keg of Lem at `version` in Homebrew's `prefix`, built from its commit of KEGS: its
    package folder, with the plugin's manifest and the build's commit, and its `bin/lem`; the
    package folder."""
    root = prefix / "Cellar" / "lem" / version
    package = root / SITE
    manifest = package / "data" / release.MANIFEST
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps({"version": version}), encoding="utf-8")
    (package / install.BUILD_COMMIT).write_text(KEGS[version], encoding="utf-8")
    command = root / replaced.COMMAND
    command.parent.mkdir(parents=True)
    command.touch(mode=0o755)
    return package


def pointed(prefix: Path, version: str) -> None:
    """Homebrew's `opt/lem` of `prefix` made a link to the keg of `version`, as an update
    with its clean-up off leaves it."""
    opt = prefix / replaced.OPT
    opt.parent.mkdir(exist_ok=True)
    if opt.is_symlink():
        opt.unlink()
    opt.symlink_to(Path("..") / "Cellar" / "lem" / version)


def test_a_moved_keg_hands_over_once_for_each_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """X093: while the install is there, no successor starts; an update that moves `opt/lem`
    to a new keg, the old keg still there, starts one over three looks, for the reason the
    install's look gave; a move to a third keg starts one more."""
    prefix = tmp_path / "homebrew"
    for version in KEGS:
        keg(prefix, version)
    package = prefix / "Cellar" / "lem" / "0.4.1" / SITE
    stdlib = tmp_path / "python"
    stdlib.mkdir()
    pointed(prefix, "0.4.1")
    started: list[Path] = []

    def launched(command: Path, home: Path, environ: Mapping[str, str]) -> Ended:
        started.append(command)
        return Ended()

    monkeypatch.setattr(handover, "launched", launched)
    held = handover.Handover(
        version="0.4.1",
        commit=KEGS["0.4.1"],
        package=package,
        stdlib=stdlib,
        executable=tmp_path / "python" / "bin" / "python3",
        home=tmp_path,
        environ={},
    )
    held.look()
    assert (held.why, started) == (None, [])
    pointed(prefix, "0.4.2")
    for _ in range(3):
        held.look()
    why = replaced.replaced("0.4.1", KEGS["0.4.1"], package, stdlib)
    assert why is not None
    assert str((prefix / "Cellar" / "lem" / "0.4.2").resolve()) in why
    successor = prefix / replaced.OPT / replaced.COMMAND
    assert (started, held.why, held.handed) == ([successor], why, {why})
    pointed(prefix, "0.4.3")
    held.look()
    assert started == [successor, successor]
    assert len(held.handed) == 2


def test_the_start_drops_the_variables_of_the_session_that_started_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """X094: the server's start, on an environment with the six variables of a session and
    `PATH`, serves with an environment that lost each of the six and kept every other name with
    its value. A name of the pattern that the shell of the run holds (agterm's `AGT_WINDOW_ID`,
    which `tests/conftest.py` does not clear) goes first, by the monkeypatch, which puts it back
    after the case: the start drops it from `os.environ` itself."""
    for name in tuple(filter(opening.SESSION.fullmatch, os.environ)):
        monkeypatch.delenv(name)
    for name, word in SESSION.items():
        monkeypatch.setenv(name, word)
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    kept = {name: word for name, word in os.environ.items() if name not in SESSION}
    apps: list[Starlette] = []
    with socket.socket() as sock:
        sock.bind((listening.HOST, 0))
        monkeypatch.setattr(listening, "sockets", lambda host, port, door: [sock])
        monkeypatch.setattr(server, "served", lambda board, held: None)
        server.run(0, verbose=False, home=tmp_path, bind=apps.append)
    [app] = apps
    assert dict(app.state.environ) == kept
