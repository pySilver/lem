"""A task's folder is listed in one walk, each file stated once, with what the board listed of it
before: every regular file under it by its path, a link to one too, never the record, its lock or
the acts of its sessions, and no folder that a link leads to."""

import os
from typing import TYPE_CHECKING

from lem.board.views import folder

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_the_walk_lists_every_document_once_with_its_size(tmp_path: Path) -> None:
    task = tmp_path / "a-task"
    (task / "media" / "shots").mkdir(parents=True)
    (task / "task.json").write_text("{}", encoding="utf-8")
    (task / "session-acts.jsonl").write_text("", encoding="utf-8")
    (task / "report.md").write_text("four", encoding="utf-8")
    (task / "media" / "task.json").write_text("{}", encoding="utf-8")
    (task / "media" / "shots" / "one.png").write_bytes(b"\x89PNG")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "far.md").write_text("far", encoding="utf-8")
    (task / "linked.md").symlink_to(outside / "far.md")
    (task / "away").symlink_to(outside)
    (task / "gone.md").symlink_to(tmp_path / "nothing")
    found = folder.listed(task)
    assert [(stat.path, stat.size) for stat in found] == [
        ("linked.md", 3),
        ("media/shots/one.png", 4),
        ("media/task.json", 2),
        ("report.md", 4),
    ]


def test_a_folder_that_is_not_there_lists_nothing(tmp_path: Path) -> None:
    assert folder.listed(tmp_path / "no-task") == ()


def test_each_file_is_stated_once_and_no_path_is_asked_if_it_is_a_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    task = tmp_path / "a-task"
    (task / "logs").mkdir(parents=True)
    for name in ("a.md", "b.md", "logs/c.log"):
        (task / name).write_text(name, encoding="utf-8")
    asked: list[str] = []
    stated: list[str] = []
    real, kept = os.stat, folder.stat_of
    monkeypatch.setattr(
        os, "stat", lambda path, *a, **k: asked.append(str(path)) or real(path, *a, **k)
    )
    monkeypatch.setattr(
        folder, "stat_of", lambda path, name: stated.append(name) or kept(path, name)
    )
    assert [stat.path for stat in folder.listed(task)] == ["a.md", "b.md", "logs/c.log"]
    assert sorted(stated) == ["a.md", "b.md", "logs/c.log"]
    assert asked == []


def test_the_named_files_are_those_the_folder_holds(tmp_path: Path) -> None:
    (tmp_path / "criteria.md").write_text("one", encoding="utf-8")
    (tmp_path / "plan").mkdir()
    named = folder.named(tmp_path, ("criteria.md", "plan", "missing.md"))
    assert [(stat.path, stat.size) for stat in named] == [("criteria.md", 3)]


class Denied:
    """An entry whose type takes an `lstat` that its folder refuses: a folder with no search
    access, on a file system that gives no entry types."""

    name = "denied.md"
    path = "/nowhere/denied.md"

    def is_dir(self, *, follow_symlinks: bool) -> bool:
        raise PermissionError(13, "Permission denied", self.path)

    def is_file(self, *, follow_symlinks: bool = True) -> bool:
        raise PermissionError(13, "Permission denied", self.path)


def test_an_entry_whose_type_does_not_read_is_left_out_and_the_rest_listed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "report.md").write_text("four", encoding="utf-8")
    real = os.scandir
    monkeypatch.setattr(os, "scandir", lambda path: [*real(path), Denied()])
    assert [stat.path for stat in folder.listed(tmp_path)] == ["report.md"]
