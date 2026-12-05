"""The asks of a talk as Lem 0.4.23 sent them to the Inbox, for the cases of the server's part in
an ask the Inbox holds (`unit.asks.world.as_before`)."""

import pytest

from unit.asks import world


@pytest.fixture
def asked_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each ask of a talk goes to the Inbox, as Lem 0.4.23 sent it (`world.as_before`)."""
    world.as_before(monkeypatch)
