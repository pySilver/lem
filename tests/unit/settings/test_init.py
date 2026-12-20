"""`lem init`, `lem path` and `lem settings show` through the command, in a repository a test
makes: the team's file init writes, what it refuses, and the places Lem reads. The order in which init takes the base is a call of its function
(`setup.initialized`); the owner's ignore lines init keeps, and the import of the old team file,
are calls of the step init runs under its lock (`setup.initialized_in`)."""

import os
import re
import tomllib
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.command import lem
from fakes.repo import RealRepo, run_git
from lem.app.init import origin, setup, template
from lem.kernel import files
from lem.settings import described, places
from lem.settings.team import Team
from unit.settings.given import refusal_of, slug

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.init.setup import Initialized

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
    assert not (repo.checkout / ".lem").exists()


@pytest.mark.parametrize(
    ("named", "base"),
    [("release", "release"), (None, "trunk")],
    ids=("base-named", "origin-head"),
)
def test_init_takes_the_base_named_then_origins_default_never_the_checkouts_branch(
    tmp_path: Path, named: str | None, base: str
) -> None:
    checkout = tmp_path / "repo"
    run_git(tmp_path, "init", "--quiet", "--initial-branch=main", str(checkout))
    run_git(checkout, "remote", "add", "origin", GITHUB)
    remotes = checkout / ".git" / "refs" / "remotes" / "origin"
    remotes.mkdir(parents=True)
    (remotes / "HEAD").write_text("ref: refs/remotes/origin/trunk\n")
    made = setup.initialized(checkout, named, "yes", dict(os.environ))
    assert made.base == base
    written = tomllib.loads((checkout / ".lem" / "settings.toml").read_text())
    assert written["branch"]["base"] == base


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
    assert len(keys) == 28
    assert "fix_link_case" in held
    assert "fix_link_case" not in tables["branch"]
    assert "careful" not in written | set(held)
    assert "one_lab" in held
    assert "brainstorm" in held
    assert "brainstorm" not in tables["seats"]
    workers = {"builder", "tester", "writer"}
    assert workers <= set(held)
    assert not (workers | {"session"}) & set(tables["seats"])
    assert tables["seats"]["planner"] == "claude/opus:high"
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


def test_path_of_the_rulings_from_a_tasks_worktree_is_the_main_checkouts(
    tmp_path: Path,
) -> None:
    team = b"[branch]\nbase = 'main'\n[paths]\nrulings = 'notes/rulings.md'\n"
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": team})
    worktree = tmp_path / "task"
    run_git(repo.checkout, "worktree", "add", "--quiet", "-b", "lift", str(worktree))
    (worktree / ".lem" / "settings.toml").write_text(
        "[branch]\nbase = 'main'\n[paths]\nrulings = 'mine/rulings.md'\n"
    )
    run_git(worktree, "commit", "--quiet", "--all", "--message", "my own rulings")
    found = lem("path", "rulings", cwd=worktree).result()
    assert found == {
        "path": str((repo.checkout / "notes" / "rulings.md").resolve()),
        "exists": False,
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


def initialized_in(checkout: Path, base: str) -> Initialized:
    """The step `lem init` runs under its lock, with `base` named, in a folder that is no
    repository (so origin's one look at git finds none), and Lem's home in the test's own
    folder."""
    environ = {"PATH": os.environ["PATH"], "HOME": str(checkout.parent / "home")}
    return setup.initialized_in(checkout, base, "no", environ)


@pytest.mark.parametrize(
    "scope",
    [
        pytest.param(None, id="defaults"),
        pytest.param("home", id="home-seats"),
        pytest.param("local", id="local-seats"),
    ],
)
def test_init_keeps_the_owners_ignore_lines_and_adds_each_missing_line_of_lems_once(
    tmp_path: Path,
    scope: str | None,
) -> None:
    checkout = tmp_path / "checkout"
    ignore = checkout / ".lem" / ".gitignore"
    ignore.parent.mkdir(parents=True)
    ignore.write_text("# my exports\nexport-*\nstate/\n")
    if scope:
        path = (
            checkout / places.LOCAL
            if scope == "local"
            else tmp_path / "home" / ".config" / "lem" / places.HOME
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            '[seats]\nreviewer = "claude/fable:high"\nplanner = "codex/plan:high"\n'
            'experts = ["claude/opus:high"]\n'
        )
    made = initialized_in(checkout, "main")
    if scope:
        assert made.reviewer == "claude/fable:high"
        assert not {"experts", "reviewer", "planner"}.intersection(
            tomllib.loads((checkout / places.TEAM).read_text())["seats"]
        )
    assert made.ignore == str(ignore)
    assert ignore.read_text() == "# my exports\nexport-*\nstate/\nsettings.local.toml\n"


@pytest.mark.parametrize(
    ("home", "seats"),
    [
        pytest.param(
            None, '\n[seats]\nexperts = ["claude/fable:high"]\n', id="no-own-experts"
        ),
        pytest.param(
            '[seats]\nexperts = ["claude/opus:high"]\n', "", id="home-experts"
        ),
    ],
)
def test_an_import_keeps_the_owners_newer_choice_and_the_old_file_until_the_new_is_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, home: str | None, seats: str
) -> None:
    checkout = tmp_path / "checkout"
    if home is not None:
        settings = tmp_path / "home" / ".config" / "lem" / places.HOME
        settings.parent.mkdir(parents=True)
        settings.write_text(home)
    team = checkout / places.TEAM
    old = checkout / places.LEGACY_TEAM
    team.parent.mkdir(parents=True)
    team.write_text("# Mine\n[branch]\nbase = 'trunk'\n")
    old.write_text("[branch]\nbase = 'main'\nland = 'owner'\n")
    before = (team.read_bytes(), old.read_bytes())
    whole = files.write_whole

    def refused_for_the_team(path: Path, body: bytes) -> None:
        if path == team:
            raise OSError(28, "No space left on device", str(path))
        whole(path, body)

    with monkeypatch.context() as patched:
        patched.setattr(files, "write_whole", refused_for_the_team)
        with pytest.raises(OSError, match="No space left"):
            initialized_in(checkout, "release")
    assert (team.read_bytes(), old.read_bytes()) == before
    made = initialized_in(checkout, "release")
    # With no usable Codex, the import seats Claude experts where no file names them.
    assert (
        team.read_text()
        == f"# Mine\n[branch]\nbase = 'trunk'\nland = \"owner\"\n{seats}"
    )
    assert not old.exists()
    assert made.base == "trunk"
    assert made.migration is not None
    assert made.migration.kept == ("branch.base",)
    assert made.migration.imported == ("branch.land",)
