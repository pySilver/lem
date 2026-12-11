"""`lem init`, `lem path` and `lem settings show` through the command, in a repository a test
makes: the team's file init writes, what it refuses, the places Lem reads, and the settings
where Lem is not set up."""

import os
import re
import tomllib
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.command import lem
from fakes.repo import RealRepo, run_git
from lem.app.init import origin, template
from lem.settings import described
from lem.settings.team import Team
from unit.settings.given import refusal_of, slug

if TYPE_CHECKING:
    from pathlib import Path

GITHUB = "git@github.com:owner/repo.git"
# A key the template leaves as a comment, with its table: `# merger = "agent/model:effort"`.
COMMENTED = re.compile(r"^# (\w+) = ", re.MULTILINE)


def repository(
    folder: Path, *, url: str | None = GITHUB, head: bool = True
) -> RealRepo:
    """A repository with one commit, origin at `url` (none with None), and origin's default
    branch when `head`."""
    repo = RealRepo.init(folder / "repo", {"README.md": b"hello\n"})
    if url is None:
        run_git(repo.checkout, "remote", "remove", "origin")
    else:
        run_git(repo.checkout, "remote", "set-url", "origin", url)
    if not head and url is not None:
        run_git(repo.checkout, "remote", "set-head", "origin", "--delete")
    return repo


def test_init_refuses_a_settings_file_that_exists_and_changes_nothing(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path)
    (repo.checkout / ".lem").mkdir()
    (repo.checkout / ".lem" / "settings.toml").write_text("# mine\n")
    ran = lem("init", cwd=repo.checkout)
    assert ran.code == 1
    assert refusal_of(ran)["code"] == "settings-exist"
    assert (repo.checkout / ".lem" / "settings.toml").read_text() == "# mine\n"


def test_init_refuses_a_checkout_whose_base_it_cannot_tell(tmp_path: Path) -> None:
    repo = repository(tmp_path, head=False)
    ran = lem("init", cwd=repo.checkout)
    assert refusal_of(ran)["code"] == "no-base"
    assert "--base" in refusal_of(ran)["fix"]


def test_init_over_another_tools_cast_links_and_moves_nothing(tmp_path: Path) -> None:
    repo = repository(tmp_path)
    cast = repo.checkout / ".personas" / "cast"
    cast.mkdir(parents=True)
    (cast / "ana.md").write_text("Ana\n")
    assert lem("init", cwd=repo.checkout).code == 0
    assert (cast / "ana.md").read_text() == "Ana\n"
    assert sorted(path.name for path in (repo.checkout / ".lem").iterdir()) == [
        ".gitignore",
        "settings.toml",
    ]
    shown = lem("settings", "show", cwd=repo.checkout).result()
    assert isinstance(shown, dict)
    assert shown["places"]["personas"]["exists"] is False
    assert shown["places"]["personas"]["path"] == str(
        (repo.checkout / ".lem" / "personas").resolve()
    )


def test_the_file_init_writes_holds_every_key_of_the_teams_file() -> None:
    text = template.written("main", "yes")
    held = COMMENTED.findall(text)
    tables = tomllib.loads(text)
    written = {key for table in tables.values() for key in table}
    keys = {
        key
        for field in msgspec.structs.fields(Team)
        for key in described.keys_of(Team, field.name)
    }
    assert written | set(held) == keys
    assert len(keys) == 24
    assert "careful" not in written | set(held)
    assert "one_lab" in held
    assert "brainstorm" in held
    assert "brainstorm" not in tables["seats"]
    assert set(tables["checks"]) == {"commands", "setup", "serial"}
    assert "tests" in held
    assert "built" not in tables
    assert "[built]" not in text


@pytest.mark.parametrize(
    ("name", "relative"),
    [
        ("profile", ".lem/profile.md"),
        ("personas", ".lem/personas"),
        ("cast", ".lem/personas"),
        ("lessons", ".lem/lessons.md"),
        ("worktrees", ".lem/worktrees"),
        ("state", ".lem/state"),
        ("rules", ".claude/rules"),
        ("review", ".revmux"),
        ("backlog", "docs/backlog"),
        ("plans", "notes/plans"),
        ("rulings", "notes/rulings.md"),
    ],
    ids=slug,
)
def test_path_gives_one_absolute_path_from_any_folder_of_the_checkout(
    tmp_path: Path, name: str, relative: str
) -> None:
    team = b"[paths]\nplans = 'notes/plans'\nrulings = 'notes/rulings.md'\n"
    repo = RealRepo.init(
        tmp_path / "repo", {".lem/settings.toml": team, "src/a.py": b""}
    )
    found = lem("path", name, cwd=repo.checkout / "src").result()
    assert found == {
        "path": str((repo.checkout / relative).resolve()),
        "exists": (repo.checkout / relative).exists(),
    }


def test_origin_is_the_checkouts_own_whatever_the_environment_names(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path)
    other = repository(tmp_path / "other", url="https://gitlab.com/x/y.git")
    shared = tmp_path / "global.gitconfig"
    shared.write_text('[remote "origin"]\n\turl = https://gitlab.com/a/b.git\n')
    environ = {
        **os.environ,
        "GIT_DIR": str(other.checkout / ".git"),
        "GIT_CONFIG_GLOBAL": str(shared),
    }
    assert origin.origin_url(repo.checkout, environ) == GITHUB
    bare = repository(tmp_path / "bare", url=None)
    assert origin.origin_url(bare.checkout, environ) is None


def test_init_refuses_a_lem_folder_that_leads_out_of_the_checkout(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (repo.checkout / ".lem").symlink_to(elsewhere)
    ran = lem("init", cwd=repo.checkout)
    assert refusal_of(ran)["code"] == "lem-folder"
    assert list(elsewhere.iterdir()) == []
