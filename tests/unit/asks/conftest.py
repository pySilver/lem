"""Each case of the asks has a home folder of its own: what a case writes there (the log of a
command it runs) never reaches another case of the same worker."""

from typing import TYPE_CHECKING

import pytest

from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Point Lem's home folder into the case's own folder."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


@pytest.fixture
def asked_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each ask of a talk goes to the Inbox, as Lem 0.4.23 sent it (`world.as_before`)."""
    world.as_before(monkeypatch)
