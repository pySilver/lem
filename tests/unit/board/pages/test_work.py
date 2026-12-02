"""What one page of the board reads, counted and never timed (`AGENTS.md`, "Checks"): a task's
panel walks, states and opens the files of its own task and of no other, but for each task's
session acts (`gather.py`), so its work is the same in a workspace of two tasks and of twelve; a
stream's draw over Waits for you reads no file of another task, not even the criterion that waits
for the owner's yes; and the backlog is read again only when a file its read reads moved."""

import builtins
import io
import os
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import anyio
import pytest
from msgspec.structs import replace
from starlette.requests import Request
from starlette.testclient import TestClient

from fakes.records import MOMENT, record
from lem.app.sessions import log
from lem.board import app, install, machine, workspaces
from lem.board.facts import Facts
from lem.board.pages import address, place
from lem.board.serving import Serving
from lem.board.views import folder
from lem.board.views.backlog import read as backlog
from lem.model.criteria import waits
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

OPEN = "the-open-task"
ASKED = "the-asked-task"
FRAME = {"Turbo-Frame": "task"}
CRITERION = "The export holds the gift note."
# The files of every task that each draw reads or stamps, whatever task it opens.
EVERY_TASK = frozenset((tasks.RECORD, "sessions.jsonl", log.ACTS))


@dataclass
class Board:
    """A served workspace: the client, the workspace's address, and its main checkout."""

    client: TestClient
    address: str
    checkout: Path


@dataclass
class Work:
    """The reads in task folders that a request made, by their path in the tasks' folder:
    each folder listed, each path stated, each file a walk stated, and each file opened."""

    tasks: str
    walks: list[str] = field(default_factory=list)
    stats: list[str] = field(default_factory=list)
    stated: list[str] = field(default_factory=list)
    opens: list[str] = field(default_factory=list)

    def seen(self, path: object, into: list[str]) -> None:
        if str(path).startswith(self.tasks):
            into.append(str(path).removeprefix(self.tasks).rstrip("/"))

    def counts(self) -> tuple[int, int, int, int]:
        return len(self.walks), len(self.stats), len(self.stated), len(self.opens)

    def read(self) -> list[str]:
        """Every file of a task listed, stated or opened, but the files every draw reads of
        each task: its session acts (`gather.py`), and the files whose stamps make the board's
        version, which a stream's draw takes again to know that it is settled (`watched.py`)."""
        found = (*self.walks, *self.stats, *self.opens)
        return sorted(
            path
            for path in found
            if "/" in path and path.rpartition("/")[2] not in EVERY_TASK
        )


def documents(state: Path, slug: str) -> None:
    """A task with its record and five documents, two in folders of their own."""
    tasks.create(state, record(slug, status="landed"))
    where = places.task_folder(state, slug)
    (where / "media").mkdir()
    (where / "reviews" / "first").mkdir(parents=True)
    for name in ("task.md", "report.md", "media/shot.png", "reviews/first/a.md"):
        (where / name).write_text(name, encoding="utf-8")


def asked(state: Path) -> None:
    """A fast task someone else asked, which waits for the owner's yes to its criterion, with
    its criterion and two more documents."""
    hold = OwnerHold(on="criteria", line="approve the criterion", since=MOMENT)
    shape = Shape(type="fix", why="a fix", track="small", someone_else=True)
    made = record(ASKED, status="building", shape=shape, hold=hold)
    question = waits.question(made.task, MOMENT, None)
    tasks.create(state, replace(made, task=replace(made.task, questions=(question,))))
    where = places.task_folder(state, ASKED)
    (where / "criteria.md").write_text(CRITERION, encoding="utf-8")
    (where / "task.md").write_text("task.md", encoding="utf-8")
    (where / "report.md").write_text("report.md", encoding="utf-8")


def served(folder_: Path, count: int, *, waiting: bool = False) -> Board:
    """A board over a workspace of `count` landed tasks, `OPEN` the first, and the task
    `ASKED` when `waiting`, with its watch's first tick read, as the board server reads it
    before its pages."""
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
    if waiting:
        asked(state)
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


@contextmanager
def watching(board: Board, monkeypatch: pytest.MonkeyPatch) -> Iterator[Work]:
    """Count the reads in the task folders of `board` while the block runs: `os.scandir`,
    `os.stat`, `os.lstat`, a walk's `folder.stat_of`, and every open of a file, by `open`,
    `io.open` (which `Path.read_text` and `read_bytes` call) or `os.open`."""
    work = Work(tasks=f"{places.state_of(board.checkout) / 'tasks'}/")
    walk, stat, lstat, stated = os.scandir, os.stat, os.lstat, folder.stat_of
    opened, low = io.open, os.open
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
        for module in (io, builtins):
            patched.setattr(
                module,
                "open",
                lambda path, *a, **k: (
                    work.seen(path, work.opens) or opened(path, *a, **k)
                ),
            )
        patched.setattr(
            os,
            "open",
            lambda path, *a, **k: work.seen(path, work.opens) or low(path, *a, **k),
        )
        yield work


def counted(board: Board, monkeypatch: pytest.MonkeyPatch, *, frame: bool) -> Work:
    """The reads in the task folders that the panel of `OPEN` made."""
    with watching(board, monkeypatch) as work:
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
    assert few.read() == many.read()
    assert few.counts()[:3] == many.counts()[:3]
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
    assert [path for path in many.read() if not path.startswith(OPEN)] == []
    assert f"{OPEN}/task.md" in many.opens


def test_a_streams_draw_over_waits_for_you_reads_no_file_of_another_task(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = served(tmp_path, 3, waiting=True)
    server = board.client.app
    host = board.address.split("/")[1]
    path = f"{board.address}stream"
    stream = Request(
        {
            "type": "http",
            "method": "GET",
            "scheme": "http",
            "http_version": "1.1",
            "server": ("127.0.0.1", 4999),
            "client": ("127.0.0.1", 50000),
            "root_path": "",
            "path": path,
            "raw_path": path.encode(),
            "query_string": b"",
            "headers": [(b"host", b"127.0.0.1:4999")],
            "app": server,
            "path_params": {"host": host, "workspace": "shop"},
            "state": {},
        }
    )
    page = address.at(
        stream, place.workspace(stream), f"{board.address}tasks/{OPEN}?in=waits"
    )
    assert page is not None
    with watching(board, monkeypatch) as work:
        seen = anyio.run(anyio.to_thread.run_sync, page.seen)
    assert seen.drawn is not None
    assert not any(CRITERION in part.html for part in seen.drawn.parts.values())
    assert not {path for path in work.read() if not path.startswith(f"{OPEN}/")}
    assert f"{ASKED}/criteria.md" not in work.opens


def test_a_second_page_with_nothing_moved_reads_no_backlog_item(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = served(tmp_path, 2)
    read: list[str] = []
    entry = backlog.entry
    monkeypatch.setattr(
        backlog,
        "entry",
        lambda *each, **named: read.append(each[1]) or entry(*each, **named),
    )
    # the first page reads the item, the second the file its `where` names (`backlog/kept.py`)
    for _ in range(2):
        board.client.get(f"{board.address}tasks/{OPEN}", headers=FRAME)
    assert read == ["docs/backlog/tidy.md"] * 2
    board.client.get(f"{board.address}tasks/{OPEN}", headers=FRAME)
    board.client.get(board.address)
    assert read == ["docs/backlog/tidy.md"] * 2
