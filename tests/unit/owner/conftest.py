"""Each case of the owner's step has a home of its own: his rule of a pick by time and the stamp
of his last message are Lem's home folder's, and two cases of one worker would read each
other's."""

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
