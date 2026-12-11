"""The look `lem` takes before a command (`board/look.py`): which commands start the board's
server when none lives."""

from typing import TYPE_CHECKING

from lem.board import look

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    import pytest


def test_the_corrections_worker_starts_no_server_and_a_task_list_starts_it_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With no server alive, the correction hook's background worker leaves none started, and
    the next command the owner types starts it."""
    environ = {"XDG_CONFIG_HOME": str(tmp_path / "config")}
    starts: list[Path] = []

    def recorded(home: Path, _environ: Mapping[str, str]) -> None:
        starts.append(home)

    monkeypatch.setattr(look, "started", recorded)
    look.looked(["corrections", "worker", str(tmp_path / "payload.json")], environ)
    assert starts == []
    look.looked(["task", "list"], environ)
    assert starts == [tmp_path / "config" / "lem"]
