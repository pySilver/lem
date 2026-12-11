"""The project cast, worktree selection and its scratch folders, on disposable Git."""

import os
from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.cast import person

if TYPE_CHECKING:
    import pytest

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
