"""What one page of the board reads, counted and never timed (`AGENTS.md`, "Checks"): a task's
panel walks the folder of its own task and of no other, so its work is the same in a workspace of
two tasks and of twelve; and the backlog is read again only when a file its read reads moved."""

import os
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pytest
from starlette.testclient import TestClient

from fakes.records import MOMENT, record
from lem.board import app, install, machine, workspaces
from lem.board.facts import Facts
from lem.board.serving import Serving
from lem.board.views import folder
from lem.board.views.backlog import read as backlog
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

OPEN = "the-open-task"
FRAME = {"Turbo-Frame": "task"}


@dataclass
class Board:
    """A served workspace: the client, the workspace's address, and its main checkout."""

    client: TestClient
    address: str
    checkout: Path


@dataclass
class Work:
    """The reads of a task folder that a request made: each folder listed, each path stated,
    and each file a walk stated."""

    tasks: str
    walks: list[str] = field(default_factory=list)
    stats: list[str] = field(default_factory=list)
    stated: list[str] = field(default_factory=list)

    def seen(self, path: object, into: list[str]) -> None:
        if str(path).startswith(self.tasks):
            into.append(str(path))

    def counts(self) -> tuple[int, int, int]:
        return len(self.walks), len(self.stats), len(self.stated)


def documents(state: Path, slug: str) -> None:
    """A task with its record and five documents, two in folders of their own."""
    tasks.create(state, record(slug, status="landed"))
    where = places.task_folder(state, slug)
    (where / "media").mkdir()
    (where / "reviews" / "first").mkdir(parents=True)
    for name in ("task.md", "report.md", "media/shot.png", "reviews/first/a.md"):
        (where / name).write_text(name, encoding="utf-8")


def served(folder_: Path, count: int) -> Board:
    """A board over a workspace of `count` landed tasks, `OPEN` the first, with its watch's
    first tick read, as the board server reads it before its pages."""
    home = folder_ / "lem-home"
    checkout = folder_ / "shop"
    (checkout / ".git").mkdir(parents=True)
    (checkout / ".lem").mkdir()
    (checkout / "docs" / "backlog").mkdir(parents=True)
    (checkout / "docs" / "backlog" / "tidy.md").write_text(
        "---\nworth: later\nwhere: code.py:tidy\n---\n# Tidy the code\n",
        encoding="utf-8",
    )
    (checkout / "code.py").write_text("def tidy():\n    pass\n", encoding="utf-8")
    state = places.state_of(checkout)
    for index in range(count):
        documents(state, OPEN if index == 0 else f"another-task-{index}")
    workspaces.noted(home, checkout)
    host = machine.machine_name()
    facts = Facts(
        pid=os.getpid(),
        port=4999,
        url="http://127.0.0.1:4999/",
        host=host,
        install=install.install_of(),
        home=str(home),
        started=MOMENT,
    )
    serving = Serving(
        home=home, environ=os.environ, listen="127.0.0.1", stop=lambda: None
    )
    made = app.made(facts, serving)
    made.state.boards.tick()
    client = TestClient(
        made, base_url="http://127.0.0.1:4999", client=("127.0.0.1", 50000)
    )
    return Board(client, f"/{host}/shop/", checkout)


def counted(board: Board, monkeypatch: pytest.MonkeyPatch, *, frame: bool) -> Work:
    """The reads of the task folders that the panel of `OPEN` made."""
    work = Work(tasks=f"{places.state_of(board.checkout) / 'tasks'}/")
    walk, stat, lstat, stated = os.scandir, os.stat, os.lstat, folder.stat_of
    with monkeypatch.context() as patched:
        patched.setattr(
            os, "scandir", lambda path=".": work.seen(path, work.walks) or walk(path)
        )
        patched.setattr(
            os,
            "stat",
            lambda path, *a, **k: work.seen(path, work.stats) or stat(path, *a, **k),
        )
        patched.setattr(
            os,
            "lstat",
            lambda path, *a, **k: work.seen(path, work.stats) or lstat(path, *a, **k),
        )
        patched.setattr(
            folder,
            "stat_of",
            lambda path, name: work.stated.append(name) or stated(path, name),
        )
        answer = board.client.get(
            f"{board.address}tasks/{OPEN}", headers=FRAME if frame else {}
        )
    assert answer.status_code == 200
    assert 'id="panel"' in answer.text
    return work


@pytest.mark.parametrize("frame", [True, False], ids=["frame", "whole page"])
def test_a_panel_reads_the_same_folders_in_a_workspace_of_two_tasks_and_of_twelve(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, frame: bool
) -> None:
    few = counted(served(tmp_path / "few", 2), monkeypatch, frame=frame)
    many = counted(served(tmp_path / "many", 12), monkeypatch, frame=frame)
    assert few.counts() == many.counts()
    # the walk of the open task's folder, then the size of the outcome its Overview shows
    assert (
        sorted(few.stated)
        == sorted(many.stated)
        == [
            "media/shot.png",
            "report.md",
            "reviews/first/a.md",
            "task.md",
            "task.md",
        ]
    )
    others = [path for path in (*many.walks, *many.stats) if f"/{OPEN}" not in path]
    assert others == []


def test_a_second_page_with_nothing_moved_reads_no_backlog_item(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = served(tmp_path, 2)
    read: list[str] = []
    entry = backlog.entry
    monkeypatch.setattr(
        backlog, "entry", lambda *each: read.append(each[1]) or entry(*each)
    )
    # the first page reads the item, the second the file its `where` names (`backlog/kept.py`)
    for _ in range(2):
        board.client.get(f"{board.address}tasks/{OPEN}", headers=FRAME)
    assert read == ["docs/backlog/tidy.md"] * 2
    board.client.get(f"{board.address}tasks/{OPEN}", headers=FRAME)
    board.client.get(board.address)
    assert read == ["docs/backlog/tidy.md"] * 2
