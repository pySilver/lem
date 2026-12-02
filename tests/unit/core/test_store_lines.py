"""The framed lines of `sessions.jsonl`, read past a torn, damaged or newer line."""

import json
import threading
from typing import TYPE_CHECKING

from fakes import sessions as on_record
from fakes.records import MOMENT
from lem.records.sessions import SessionLine
from lem.store import guard, sessions

if TYPE_CHECKING:
    from pathlib import Path


def task_dir(state: Path) -> Path:
    """The folder of the task fix-the-login in the state folder `state`, made as the store
    makes it: the folder's marker first."""
    guard.writable(state)
    folder = state / "tasks" / "fix-the-login"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def line(number: int) -> SessionLine:
    """The session `number` of a task."""
    return SessionLine(
        at=MOMENT,
        source="startup",
        claude=f"claude-{number}",
        transcript=f"/t/{number}.jsonl",
        pane=f"pane-{number}",
        task="fix-the-login",
    )


def test_a_framed_line_reads_back_and_carries_its_form(tmp_path: Path) -> None:
    on_record.append(task_dir(tmp_path), line(1))
    written = (task_dir(tmp_path) / "sessions.jsonl").read_bytes()
    assert written.startswith(b'\n{"v":1,')
    assert written.endswith(b"}\n")
    assert sessions.read(task_dir(tmp_path)) == (line(1),)


def test_a_torn_line_a_damaged_one_and_a_newer_form_are_skipped(
    tmp_path: Path,
) -> None:
    on_record.append(task_dir(tmp_path), line(1))
    newer = {"v": 2, "at": "2026-11-25T10:00:00Z", "pane": "the next form"}
    with (task_dir(tmp_path) / "sessions.jsonl").open("a") as stream:
        stream.write('\n{"v":1,"at":"2026-11-25T10:00:00Z","sour')  # a writer cut off
        stream.write("\nnot json at all\n")
        stream.write(f"\n{json.dumps(newer)}\n")
    on_record.append(task_dir(tmp_path), line(2))
    assert sessions.read(task_dir(tmp_path)) == (line(1), line(2))


def test_writers_at_once_never_mix_their_lines(tmp_path: Path) -> None:
    threads = [
        threading.Thread(
            target=on_record.append, args=(task_dir(tmp_path), line(number))
        )
        for number in range(40)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    read = sessions.read(task_dir(tmp_path))
    assert sorted(found.claude for found in read) == sorted(
        f"claude-{number}" for number in range(40)
    )


def test_no_sessions_file_is_no_session(tmp_path: Path) -> None:
    assert sessions.read(task_dir(tmp_path)) == ()


def test_a_line_with_a_separator_python_splits_at_reads_back_whole(
    tmp_path: Path,
) -> None:
    odd = SessionLine(
        at=MOMENT,
        source="resume",
        claude="claude-\u2028x",
        transcript="/t/a\u2029b\u0085.jsonl",
        task="fix-the-login",
    )
    on_record.append(task_dir(tmp_path), odd)
    on_record.append(task_dir(tmp_path), line(2))
    assert sessions.read(task_dir(tmp_path)) == (odd, line(2))
