"""Each case of the owner's step has a home of its own: what Lem's home folder holds (the owner's
settings, the server's files) is one case's, and two cases of one worker would read each
other's."""

from typing import TYPE_CHECKING

import pytest

from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


@pytest.fixture
def asked_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each ask of a talk goes to the Inbox, as Lem 0.4.23 sent it (`world.as_before`)."""
    world.as_before(monkeypatch)
