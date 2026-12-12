"""The project cast: a persona's frontmatter and its copy."""

import os
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from fakes.command import lem
from fakes.repo import RealRepo
from lem.addons.cast import person
from lem.store import places

if TYPE_CHECKING:
    import pytest

SETTINGS = ".lem/settings.toml"
PERSON = b"# The seller\n\nSells gifts.\n"


def programs(folder: Path, *names: str) -> str:
    """A folder of stand-in programs named `names`, for a `PATH` that finds only them."""
    folder.mkdir()
    for name in names:
        program = folder / name
        program.write_text("#!/bin/sh\n")
        program.chmod(0o755)
    return str(folder)


def test_frontmatter_and_copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", programs(tmp_path / "bin", "claude"))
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


def test_a_claude_seat_on_a_mac_with_only_codex_is_left_out_and_never_asked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Claude seat is here only when `claude` answers, as a Codex seat only when `codex`
    does: on a Mac with only Codex it goes to `left_out`, never to the seats that answer."""
    monkeypatch.setenv("PATH", programs(tmp_path / "bin", "codex"))
    path = tmp_path / "seller.md"
    path.write_text('---\nseats: ["claude/opus:high", "codex/gpt-6.2-sol:high"]\n---\n')
    found = person.read(path, tmp_path / "state")
    assert tuple(seat.name for seat in found.seats) == ("sol",)
    assert tuple(seat.name for seat in found.left_out) == ("opus",)


def test_the_panel_of_a_codex_leads_task_reads_on_its_sessions_family(
    tmp_path: Path,
) -> None:
    """The criteria read runs on the family of the task's newest session line and the model
    of its seat, never on the settings' seat, which may change while the session runs."""
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"Test\n"})
    folder = places.state_of(repo.checkout) / "tasks" / "one-task"
    folder.mkdir(parents=True)
    first = '{"v":1,"at":"2026-12-11T09:00:00Z","source":"startup","claude":"s1",'
    first += '"transcript":"/t1","pane":null,"task":"one-task"}'
    newest = '{"v":1,"at":"2026-12-11T10:00:00Z","source":"startup","agent":"codex",'
    newest += '"claude":"t2","transcript":"/t2","pane":null,"task":"one-task",'
    newest += '"seat":"codex/gpt-6.2-sol:high"}'
    (folder / "sessions.jsonl").write_text(f"\n{first}\n\n{newest}\n")
    (repo.checkout / SETTINGS).write_text('[seats]\nsession = "claude/opus:high"\n')
    day = datetime.now().astimezone().date()
    panel = lem("--repo", str(repo.checkout), "cast", "run-dir", "one-task")
    assert panel.code == 0
    first_dir = str(repo.checkout / ".lem/state/panels" / f"{day}-one-task")
    assert panel.result() == {
        "dir": first_dir,
        "family": "codex",
        "seat": "codex/gpt-6.2-sol:high",
    }
    # A second read of the day, after a criterion changed, names the task by its own slug too.
    again = lem("--repo", str(repo.checkout), "cast", "run-dir", "one-task")
    assert again.code == 0
    assert again.result() == {
        "dir": f"{first_dir}-2",
        "family": "codex",
        "seat": "codex/gpt-6.2-sol:high",
    }
