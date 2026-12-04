"""`lem ask page` on the adapters, each on its stand-in: the page starts with its sharing off, with
`--tailscale` for a session another Mac presents and without it for one this Mac shows, opens in
the session's overlay with no call that selects a session or takes the focus, marks the session
as waiting, and is taken down at its end (criteria 3, 8 and 12 of
`docs/plans/2026-12-04-questions-on-plannotator.md`)."""

from typing import TYPE_CHECKING

import pytest

from contract.agterm_standin import Standin, install
from fakes.plannotator import FakePlannotator
from lem.adapters.terminal_agterm import AgtermTerminal
from lem.app.asks import page
from lem.app.asks.at_mac import Mac
from unit.asks import world
from unit.plannotator.stand_in import READY, StandIn

if TYPE_CHECKING:
    from pathlib import Path

SESSION = "S-1"
# The owner closed the page inside it, a moment after it opened: Plannotator's own end.
CLOSED: dict[str, object] = {
    "ready": READY,
    "sleep": 0.3,
    "out": '{"decision":"dismissed"}\n',
}


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


def asked(checkout: Path, tmp_path: Path) -> str:
    """An ask of two questions, sent to the Inbox of the fake."""
    inbox = FakePlannotator(session=world.SESSION)
    world.put_ask(checkout, inbox, world.ask_file(tmp_path / "session", world.TWO_ASK))
    return world.ask_of(checkout).id


def agterm_of(tmp_path: Path, *, presented: bool) -> Standin:
    """agterm with the task's session, which another Mac presents or not."""
    node: dict[str, object] = {"id": SESSION, "workspace": "W-1", "status": "active"}
    if presented:
        node["presenters"] = {"presenter": True, "mirrors": 0, "viewers": 1}
    return install(tmp_path / "agterm", [node])


def args_of(tmp_path: Path) -> list[str]:
    """The arguments of the one page the stand-in of Plannotator started."""
    (call,) = StandIn(tmp_path / "plannotator").calls()
    found = call["args"]
    assert isinstance(found, list)
    return [str(one) for one in found]


def shown(checkout: Path, ask: str, tmp_path: Path, agterm: Standin) -> page.Paged:
    """`lem ask page` with both adapters on their stand-ins."""
    plannotator = StandIn(tmp_path / "plannotator")
    plannotator.play({"annotate": CLOSED})
    terminal = AgtermTerminal(agterm.environ(AGTERM_SESSION_ID=SESSION))
    mac = Mac(
        plannotator=plannotator.adapter(PLANNOTATOR_SHARE="on"),
        terminal=terminal,
        session=SESSION,
        temporary=str(tmp_path / "tmp"),
    )
    paged = page.page(checkout, world.SLUG, (ask, False), mac)
    (call,) = plannotator.calls()
    args, environ = call["args"], call["environ"]
    assert isinstance(args, list)
    assert isinstance(environ, dict)
    assert environ["PLANNOTATOR_SHARE"] == "disabled"
    assert paged.ended == "dismissed"
    return paged


def test_a_session_another_mac_presents_gets_its_page_on_the_tailnet(
    checkout: Path, tmp_path: Path
) -> None:
    ask = asked(checkout, tmp_path)
    paged = shown(checkout, ask, tmp_path, agterm_of(tmp_path, presented=True))
    assert args_of(tmp_path)[-1] == "--tailscale"
    assert paged.address == "http://localhost:61201"


def test_a_session_this_mac_shows_gets_its_page_off_the_tailnet(
    checkout: Path, tmp_path: Path
) -> None:
    ask = asked(checkout, tmp_path)
    shown(checkout, ask, tmp_path, agterm_of(tmp_path, presented=False))
    assert "--tailscale" not in args_of(tmp_path)


def test_the_page_opens_over_the_session_with_no_call_that_selects_or_takes_the_focus(
    checkout: Path, tmp_path: Path
) -> None:
    ask = asked(checkout, tmp_path)
    agterm = agterm_of(tmp_path, presented=False)
    shown(checkout, ask, tmp_path, agterm)
    calls = agterm.calls()
    assert not [call for call in calls if call[:2] == ["session", "select"]]
    assert not [call for call in calls if "--follow" in call]
    opens = [call for call in calls if call[:3] == ["session", "overlay", "open"]]
    assert opens == [
        [
            "session",
            "overlay",
            "open",
            "--url",
            "http://localhost:61201",
            "--persistent",
            "--js",
            "--target",
            SESSION,
            "--json",
        ]
    ]
    assert ["session", "status", "blocked", "--target", SESSION] in calls
    # At its end the page is taken down: its overlay closes.
    assert ["session", "overlay", "close", "--target", SESSION] in calls
    (node,) = agterm.sessions()
    assert node["htmlOverlays"] == []
