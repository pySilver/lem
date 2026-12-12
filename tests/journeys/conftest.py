"""Each journey has a home folder of Lem of its own, with places its runs do not fill.

The entry gives each pytest process one home (`tests/conftest.py`). The gate keeps the machine's
line and its places there (`app/landing/checks_gate.py`), so one journey could wait behind
another on the same worker. Each journey starts with a home of its own whose `machine.toml` sets
`[load] slots = 2`: its landings, syncs, `lem fence` and `lem serial` take and free real places,
a run inside another meets `checks_place.inside`, and no run of one journey fills a count. A
journey that tests the gate sets its own count there (`tests/journeys/landing/test_checks.py`,
`machine`).

Each journey's Claude Code loads the skill plannotator-visual-explainer from its own folder
(`CLAUDE_CONFIG_DIR`), as on a machine that `lem doctor` finds whole, so that the step
`explainer` names its builder (`app/landing/explainer_round.py`).
"""

import os
import socket
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from lem.board import machine
from lem.kernel import fence, folders

if TYPE_CHECKING:
    from collections.abc import Callable

OWN_PLACES = "[load]\nslots = 2\n"
SKILL = Path("skills") / "plannotator-visual-explainer" / "SKILL.md"


@pytest.fixture(autouse=True)
def own_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home folder of Lem for this journey alone, whose machine has 2 places of each kind."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "own-config"))
    home = folders.home_for_writing({"XDG_CONFIG_HOME": str(tmp_path / "own-config")})
    (home / "machine.toml").write_text(OWN_PLACES)
    return home


@pytest.fixture(autouse=True)
def explainer_skill(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The folder of Claude Code of this journey, which holds the skill of the explainer
    page."""
    claude = tmp_path / "claude"
    (claude / SKILL).parent.mkdir(parents=True, exist_ok=True)
    (claude / SKILL).write_text("# plannotator-visual-explainer\n", encoding="utf-8")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(claude))
    return claude


@pytest.fixture
def free_port() -> Callable[[], int]:
    """Give each server a loopback port the tests keep for it until the run ends."""
    claims = Path(os.environ[fence.TEST_ROOT]) / "journey-ports"
    claims.mkdir(exist_ok=True)

    def claim() -> int:
        # The child takes a port number, so the socket closes before the child binds.
        # Claim the number while the socket is bound so another worker cannot take it.
        while True:
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
                if port in {machine.PORT, machine.DOOR_PORT}:
                    continue
                try:
                    (claims / str(port)).touch(exist_ok=False)
                except FileExistsError:
                    continue
                return port

    return claim
