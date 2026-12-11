"""The project cast: a persona's frontmatter and its copy, and a cast that is missing, stale or
only an index, on disposable Git."""

import os
from pathlib import Path

import pytest

from fakes.command import lem
from fakes.repo import RealRepo, run_git, write
from lem.addons.cast import person, project, setup
from lem.kernel.errors import Refusal

CAST = ".lem/personas/"
SELLER = CAST + "seller.md"
PROFILE = ".lem/profile.md"
SETTINGS = ".lem/settings.toml"
PERSON = b"# The seller\n\nSells gifts.\n"


def test_frontmatter_and_copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))
    path = tmp_path / "seller.md"
    state = tmp_path / "state"
    text = '---\n# A comment\n\nseats: ["claude/opus:high", "codex/gpt-6.2-sol:high"]\n---\n\n# The seller\n'
    path.write_text(text, encoding="utf-8")
    found = person.read(path, state)
    assert found.path == str(path)
    assert tuple(seat.name for seat in found.seats) == ("opus",)
    assert found.seats[0].effort == "high"
    assert tuple(seat.name for seat in found.left_out) == ("sol",)
    assert found.seats_from == "file"
    copy = Path(found.person)
    assert copy.read_text() == "# The seller\n"
    os.utime(copy, (1, 1))
    assert person.read(path, state).person == found.person
    assert copy.stat().st_mtime > 1
    path.write_bytes(PERSON)
    default = person.read(path, state)
    assert default.person == str(path)
    assert default.seats_from == "default"
    assert default.seats[0].name == "opus"
    assert default.left_out[0].name == "sol"


def test_missing_and_stale_cast_and_init(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"Test\n"})
    checkout, work = repo.checkout, tmp_path / "task"
    run_git(checkout, "worktree", "add", "-b", "task", str(work))
    with pytest.raises(Refusal, match="no personas"):
        project.resolve(work)
    built = setup.init(checkout)
    assert Path(built["dir"]).is_dir()
    with pytest.raises(Refusal, match="in use") as used:
        setup.init(checkout)
    assert used.value.fix == "the owner edits it there"
    assert project.resolve(checkout).profile is None
    write(checkout, {PROFILE: b"# Project\n"})
    run_git(checkout, "add", ".lem")
    run_git(checkout, "commit", "-m", "write the cast")
    found = project.resolve(work)
    assert found.personas and found.profile
    with pytest.raises(Refusal, match="default branch") as kept:
        setup.init(work)
    assert kept.value.fix == "the owner uses that cast"
    assert not (work / CAST).exists()


def test_index_only_and_invalid_settings_are_refused(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {CAST + "README.md": b"Index\n"})
    with pytest.raises(Refusal, match="no personas"):
        project.resolve(repo.checkout)
    with pytest.raises(Refusal, match="in use"):
        setup.init(repo.checkout)
    assert (repo.checkout / CAST / "README.md").read_text() == "Index\n"
    write(repo.checkout, {SETTINGS: b"[unrecognized]\nsetting = true\n"})
    with pytest.raises(Refusal, match="unrecognized"):
        project.resolve(repo.checkout)
    wrong = lem("--repo", str(tmp_path / "missing"), "cast")
    assert wrong.code == 2
