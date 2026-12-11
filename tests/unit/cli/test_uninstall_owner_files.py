"""`lem uninstall` and the owner's own things: the list names his two settings files in Lem's
home folder, and the plugin `lem@lem` and the marketplace `lem` go only where their source is
Lem's own GitHub repository, the `repository` of the plugin manifest the app ships.

Claude Code is a stand-in script on the PATH that logs each call, the board server's stop is a
stand-in, and cronn is not set up: what the real `claude` writes after a call is not checked here.
"""

import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from lem.adapters.git_cli import GitCli
from lem.board import stopping
from lem.board.facts import Stopped
from lem.cli import lazy, temp_pages
from lem.cli.uninstall import command, preview
from lem.cli.uninstall.found import Found, gathered
from lem.cli.uninstall.report import Report
from lem.kernel import paths
from lem.store import guard

SHELL = "Bash(lem *)"
CLAUDE = """#!/bin/sh
printf '%s|%s\\n' "$PWD" "$*" >> "$CLAUDE_LOG"
"""
LEMS = {"source": "github", "repo": "pySilver/lem"}
FORK = {"source": "github", "repo": "ania/lem-tools"}
UNINSTALL = "plugin uninstall lem@lem --scope"
MARKET_REMOVE = "plugin marketplace remove lem --scope"


def write_json(path: Path, body: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(body), encoding="utf-8")


class Machine:
    """A computer with Lem's home folder, Claude Code's files and a stand-in `claude`."""

    def __init__(self, tmp: Path) -> None:
        self.tmp = tmp
        self.user = Path(os.environ["HOME"])
        self.home = paths.home(os.environ)
        self.claude = self.user / ".claude"
        self.log = tmp / "claude.log"
        self.stops = 0

    def built(self) -> None:
        self.home.mkdir(parents=True)
        write_json(
            self.claude / "settings.json",
            {"permissions": {"allow": [SHELL, "Read(//x/**)"]}},
        )
        program = self.tmp / "bin" / "claude"
        program.parent.mkdir()
        program.write_text(CLAUDE)
        program.chmod(0o755)

    def installed(self, *rows: dict[str, str]) -> None:
        write_json(
            self.claude / "plugins" / "installed_plugins.json",
            {"version": 2, "plugins": {"lem@lem": list(rows)}},
        )

    def known(self, source: object) -> None:
        write_json(
            self.claude / "plugins" / "known_marketplaces.json",
            {"lem": {"source": source, "installLocation": "/nowhere"}},
        )

    def project(self, name: str, source: object | None) -> Path:
        """A repository on the board's list, whose shared settings declare `lem` from
        `source` (none with None)."""
        folder = self.tmp / name
        (folder / ".lem").mkdir(parents=True)
        listed = self.home / "workspaces.json"
        before = json.loads(listed.read_text()) if listed.exists() else []
        write_json(listed, [*before, str(folder)])
        if source is not None:
            declared(folder / ".claude" / "settings.json", source)
        return folder

    def calls(self) -> list[tuple[Path, str]]:
        if not self.log.exists():
            return []
        rows = (line.split("|") for line in self.log.read_text().splitlines())
        return [(Path(cwd).resolve(), words) for cwd, words in rows]

    def stop(self, _environ: object) -> Stopped:
        self.stops += 1
        return Stopped(stopped=True, pid=7)


def declared(path: Path, source: object) -> None:
    write_json(path, {"extraKnownMarketplaces": {"lem": {"source": source}}})


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Machine:
    for name in ("HOME", "XDG_CONFIG_HOME", "TMPDIR"):
        (tmp_path / name).mkdir()
        monkeypatch.setenv(name, str(tmp_path / name))
    monkeypatch.setattr("tempfile.tempdir", None)
    for name in ("CLAUDE_CONFIG_DIR", "CRONN_CONFIG_DIR"):
        monkeypatch.delenv(name, raising=False)
    stand = Machine(tmp_path.resolve())
    stand.built()
    monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}:/usr/bin:/bin")
    monkeypatch.setenv("CLAUDE_LOG", str(stand.log))
    monkeypatch.setattr(stopping, "stop", stand.stop)
    return stand


def called(capsys: pytest.CaptureFixture[str]) -> SimpleNamespace:
    code = lazy.main(["uninstall", "--yes"])
    said = capsys.readouterr()
    return SimpleNamespace(code=code, body=json.loads(said.out), lines=said.err)


def listed(found: Found) -> str:
    return "\n".join(preview.lines(found))


# Criterion 5: the list names the owner's settings files.


def test_the_list_names_the_owners_plain_settings_file_and_keeps_a_linked_ones_target(
    machine: Machine, capsys: pytest.CaptureFixture[str]
) -> None:
    dotfiles = machine.user / "dotfiles" / "lem" / "settings.toml"
    dotfiles.parent.mkdir(parents=True)
    dotfiles.write_text("# the owner's own seats\n")
    (machine.home / "settings.toml").symlink_to(dotfiles)
    (machine.home / "machine.toml").write_text("# this Mac\n")
    ran = called(capsys)
    assert ran.code == 0, ran.body
    pages = temp_pages.folder()
    assert (
        f"Lem removes Lem's home folder {machine.home} and Lem's folder of temporary pages "
        f"{pages}." in ran.lines
    )
    assert (
        f"Lem deletes the owner's settings file {machine.home / 'machine.toml'} with Lem's "
        "home folder." in ran.lines
    )
    assert (
        f"Lem removes the link {machine.home / 'settings.toml'} with Lem's home folder, and "
        f"only the link: the file it points to, {dotfiles.resolve()}, stays."
        in ran.lines
    )
    assert not machine.home.exists()
    assert dotfiles.read_text() == "# the owner's own seats\n"


def test_with_neither_file_the_line_names_the_two_folders_alone(
    machine: Machine,
) -> None:
    found = Found(home=machine.home, pages=temp_pages.folder(), repos=())
    said = listed(found)
    assert "settings.toml" not in said
    assert "machine.toml" not in said
    assert (
        f"Lem removes Lem's home folder {machine.home} and Lem's folder of temporary pages "
        f"{found.pages}." in said
    )


def test_a_link_whose_target_is_inside_the_home_goes_with_the_home(
    machine: Machine,
) -> None:
    target = machine.home.resolve() / "profiles" / "personal.toml"
    target.parent.mkdir()
    target.write_text("# personal\n")
    (machine.home / "settings.toml").symlink_to("profiles/personal.toml")
    said = listed(Found(home=machine.home, pages=temp_pages.folder(), repos=()))
    assert (
        f"Lem removes the link {machine.home / 'settings.toml'} with Lem's home folder, and "
        f"the owner's file it points to, {target}, goes with Lem's home folder too."
        in said
    )
    assert f"{target}, stays" not in said


def test_a_link_whose_target_is_inside_the_folder_of_temporary_pages_goes_with_it(
    machine: Machine,
) -> None:
    pages = temp_pages.folder()
    pages.mkdir()
    target = pages / "machine.toml"
    target.write_text("# copied\n")
    (machine.home / "machine.toml").symlink_to(target)
    said = listed(Found(home=machine.home, pages=pages, repos=()))
    assert (
        f"Lem removes the link {machine.home / 'machine.toml'} with Lem's home folder, and "
        f"the owner's file it points to, {target}, goes with Lem's folder of temporary pages "
        "too." in said
    )


def test_a_link_whose_target_is_gone_is_named_as_a_link(machine: Machine) -> None:
    gone = machine.user.resolve() / "dotfiles" / "lem" / "settings.toml"
    (machine.home / "settings.toml").symlink_to(gone)
    said = listed(Found(home=machine.home, pages=temp_pages.folder(), repos=()))
    assert (
        f"Lem removes the link {machine.home / 'settings.toml'} with Lem's home folder; the "
        f"file it points to, {gone}, is not there." in said
    )


def test_a_link_that_loops_is_named_as_a_link_to_no_file(machine: Machine) -> None:
    (machine.home / "machine.toml").symlink_to("machine.toml")
    said = listed(Found(home=machine.home, pages=temp_pages.folder(), repos=()))
    assert (
        f"Lem removes the link {machine.home / 'machine.toml'} with Lem's home folder; it "
        "leads to no file, since its links go round in a loop." in said
    )


def test_a_link_whose_target_is_in_a_repositorys_state_stays_with_yes_and_goes_with_all(
    machine: Machine,
) -> None:
    repo = machine.project("paper", None)
    target = repo / ".lem" / "state" / "settings.toml"
    # A state folder of this Lem, marked as its first write marks it: one with no marker
    # reads as the state of Lem 0.3, which the store refuses to read.
    guard.writable(target.parent)
    target.write_text("# kept here\n")
    (machine.home / "settings.toml").symlink_to(target)
    found = gathered(GitCli(environ=os.environ), Report(), force=False)
    said = listed(found)
    assert (
        f"Lem removes the link {machine.home / 'settings.toml'} with Lem's home folder; the "
        f"file it points to, {target}, stays with yes, and goes with all, with "
        f"{repo / '.lem' / 'state'}." in said
    )


# Criterion 6: the plugin and the marketplace go only from Lem's own repository.


def test_a_marketplace_lem_from_a_fork_stays_with_its_plugin(
    machine: Machine, capsys: pytest.CaptureFixture[str]
) -> None:
    machine.installed({"scope": "user"})
    machine.known(FORK)
    ran = called(capsys)
    assert ran.code == 0, ran.body
    assert (
        f"The plugin lem@lem and the marketplace lem of the user scope of {machine.user} "
        "stay, since the marketplace's source ania/lem-tools is not Lem's own GitHub "
        "repository pySilver/lem." in ran.lines
    )
    assert f"claude {UNINSTALL} user" in ran.lines
    assert f"claude {MARKET_REMOVE} user" in ran.lines
    assert machine.calls() == []
    assert machine.stops == 1
    settings = json.loads((machine.claude / "settings.json").read_text())
    assert settings["permissions"]["allow"] == ["Read(//x/**)"]
    assert not machine.home.exists()
    kept = ran.body["result"]["kept"]
    assert any("ania/lem-tools" in one for one in kept)


@pytest.mark.parametrize(
    "source",
    [
        {"source": "git", "url": "https://github.com/pySilver/lem.git"},
        {"source": "git", "url": "https://github.com/pysilver/LEM/"},
        {"source": "url", "url": "https://github.com/pySilver/lem"},
        {"source": "git", "url": "git@github.com:PySilver/lem.git"},
        {"source": "git", "url": "ssh://git@github.com/pySilver/lem"},
        {"source": "github", "repo": "PYSILVER/lem"},
    ],
)
def test_lems_own_marketplace_goes_and_a_forks_declaration_beside_it_stays(
    machine: Machine, capsys: pytest.CaptureFixture[str], source: dict[str, str]
) -> None:
    machine.installed({"scope": "user"})
    machine.known(source)
    other = machine.project("small boat", FORK)
    ran = called(capsys)
    assert ran.code == 0, ran.body
    assert machine.calls() == [
        (machine.user, f"{UNINSTALL} user"),
        (machine.user, f"{MARKET_REMOVE} user"),
    ]
    assert f"The marketplace lem of the project scope of {other} stays" in ran.lines


@pytest.mark.parametrize(
    "source",
    [
        {"source": "git", "url": "https://github.com.evil.example/pySilver/lem.git"},
        {"source": "git", "url": "https://gitlab.com/pySilver/lem.git"},
        {"source": "git", "url": "https://github.com/pySilver/lem-tools.git"},
        {"source": "url", "url": "https://github.com/pySilver/lem/archive/main.zip"},
        {"source": "directory", "path": "/Users/ania/lem"},
        {"source": "github", "repo": "pySilver"},
        {},
    ],
)
def test_a_source_that_names_another_place_keeps_both(
    machine: Machine, capsys: pytest.CaptureFixture[str], source: dict[str, str]
) -> None:
    machine.installed({"scope": "user"})
    machine.known(source)
    ran = called(capsys)
    assert ran.code == 0, ran.body
    assert machine.calls() == []
    assert "stay, since the marketplace's source" in ran.lines


def test_a_forks_install_in_one_project_keeps_both_items_of_a_project_that_is_all_lems(
    machine: Machine, capsys: pytest.CaptureFixture[str]
) -> None:
    machine.known(LEMS)
    first = machine.project("paper", LEMS)
    second = machine.project("small boat", FORK)
    machine.installed(
        {"scope": "project", "projectPath": str(first)},
        {"scope": "project", "projectPath": str(second)},
    )
    ran = called(capsys)
    assert ran.code == 0, ran.body
    assert machine.calls() == []
    assert (
        f"The plugin lem@lem and the marketplace lem of the project scope of {second} stay, "
        "since the marketplace's source ania/lem-tools is not Lem's own GitHub repository "
        "pySilver/lem." in ran.lines
    )
    assert (
        f"The plugin lem@lem and the marketplace lem of the project scope of {first} stay, "
        f"since the plugin lem@lem stays in the project scope of {second}" in ran.lines
    )
    assert f"claude {UNINSTALL} project" in ran.lines


def test_an_install_with_no_known_entry_and_no_declaration_stays(
    machine: Machine, capsys: pytest.CaptureFixture[str]
) -> None:
    machine.installed({"scope": "user"})
    ran = called(capsys)
    assert ran.code == 0, ran.body
    assert machine.calls() == []
    assert (
        f"The plugin lem@lem of the user scope of {machine.user} stays, since no source of "
        "the marketplace lem names Lem's own GitHub repository pySilver/lem."
        in ran.lines
    )


def test_a_declaration_that_changes_after_the_list_keeps_both_items(
    machine: Machine, capsys: pytest.CaptureFixture[str]
) -> None:
    machine.known(LEMS)
    folder = machine.project("paper", LEMS)
    machine.installed({"scope": "project", "projectPath": str(folder)})
    found = gathered(GitCli(environ=os.environ), Report(), force=False)
    assert "Lem removes the plugin lem@lem from the project scope" in listed(found)
    declared(folder / ".claude" / "settings.json", FORK)
    report = Report()
    command.removed_claude(found, report)
    capsys.readouterr()
    assert machine.calls() == []
    assert not report.removed
    assert any(
        "plugin lem@lem" in one and "ania/lem-tools" in one for one in report.kept
    )
    assert any("marketplace lem" in one for one in report.kept)


def test_a_fork_of_lem_takes_its_own_repository_from_its_manifest(
    machine: Machine,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    shipped = machine.tmp / "fork"
    write_json(
        shipped / ".claude-plugin" / "plugin.json",
        {"name": "lem", "repository": "https://github.com/ania/lem-tools"},
    )
    monkeypatch.setattr(paths, "root", lambda: shipped)
    machine.installed({"scope": "user"})
    machine.known(FORK)
    upstream = machine.project("small boat", LEMS)
    ran = called(capsys)
    assert ran.code == 0, ran.body
    assert machine.calls() == [
        (machine.user, f"{UNINSTALL} user"),
        (machine.user, f"{MARKET_REMOVE} user"),
    ]
    assert (
        f"The marketplace lem of the project scope of {upstream} stays, since the "
        "marketplace's source pySilver/lem is not Lem's own GitHub repository "
        "ania/lem-tools." in ran.lines
    )
