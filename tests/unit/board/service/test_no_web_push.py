"""Lem sends no Web Push, and the board stays whole without it (criteria 9 and 10 of the plan of
2026-12-05, "The merge and the messages in the Inbox, and no Web Push"): no notifications in the
server's answer, no worker and no push address, no watcher among the server's loops, no
`lem serve push-test` and no `pywebpush` among the app's dependencies; the manifest, a task's
picture and raw page, every view at the Mac and through the door still answer."""

import tomllib
from functools import partial
from http import HTTPStatus
from pathlib import Path
from typing import TYPE_CHECKING

from fakes.records import record
from lem.board import life
from lem.board.pages.routes import VIEWS
from lem.cli import lazy
from lem.store import tasks
from unit.board.service.given import DOOR, MAC, OWNER

if TYPE_CHECKING:
    import pytest

    from unit.board.service.given import Board

ROOT = Path(__file__).resolve().parents[4]
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 20
TASK = "/studio/shop/tasks/fix-the-login"
PUSH = ("/api/push/key", "/api/push/latest")
PUSH_ACTS = ("/api/push/subscribe", "/api/push/unsubscribe", "/api/push/test")


def test_the_server_says_no_notifications_and_serves_no_worker_and_no_push_address(
    opened: Board,
) -> None:
    told = opened.main().get("/api/server")
    assert told.status_code == 200
    assert "push" not in told.json()
    assert opened.main().get("/sw.js").status_code == 404
    for path in PUSH:
        assert opened.main().get(path).status_code == 404, path
    page = {"Origin": f"http://127.0.0.1:{opened.app.state.facts.port}"}
    for path in PUSH_ACTS:
        # A page's route of three parts takes the address with GET alone: no act takes a post.
        refused = opened.main().post(path, headers=page).status_code
        assert refused == HTTPStatus.METHOD_NOT_ALLOWED, path
    assert not hasattr(opened.app.state, "watcher")
    lifespan = opened.app.router.lifespan_context
    assert isinstance(lifespan, partial)
    watches = lifespan.keywords["watches"]
    named = [turn.name for turn in life.turns_of(opened.app, opened.home, watches)]
    assert not [name for name in named if "notification" in name], named


def test_the_board_stays_whole_at_the_mac_and_through_the_door(opened: Board) -> None:
    tasks.create(opened.state, record("fix-the-login"))
    folder = opened.state / "tasks" / "fix-the-login"
    (folder / "talk.html").write_text("<p>the talk</p>")
    (folder / "media").mkdir()
    (folder / "media" / "row-after.png").write_bytes(PNG)
    manifest = opened.main().get("/manifest.webmanifest")
    assert manifest.headers["content-type"] == "application/manifest+json"
    for icon in manifest.json()["icons"]:
        assert opened.main().get(icon["src"]).status_code == 200, icon
    own = {"Host": f"{MAC}:{DOOR}", "Tailscale-User-Login": OWNER}
    for client, headers in ((opened.main(), {}), (opened.door(), own)):
        board = client.get("/studio/shop/", headers=headers)
        assert board.status_code == 200
        assert 'rel="manifest" href="/manifest.webmanifest"' in board.text
        assert 'rel="apple-touch-icon"' in board.text
        assert 'data-controller="push"' not in board.text
        assert "push.css" not in board.text
        for view in VIEWS:
            shown = client.get(f"/studio/shop/{view}", headers=headers)
            assert shown.status_code == 200, view
        picture = client.get(f"{TASK}/media/row-after.png", headers=headers)
        assert (picture.status_code, picture.headers["content-type"]) == (
            200,
            "image/png",
        )
        raw = client.get(f"{TASK}/raw/talk.html", headers=headers)
        assert (raw.status_code, raw.text) == (200, "<p>the talk</p>")
        assert client.get(TASK, headers=headers).status_code == 200


def test_lem_serve_has_no_push_test(capsys: pytest.CaptureFixture[str]) -> None:
    code = lazy.main(["serve", "push-test"])
    _, err = capsys.readouterr()
    assert code == 2
    assert "No such command 'push-test'" in err


def test_the_app_does_not_depend_on_pywebpush() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    named = [line.split(">")[0].split("=")[0] for line in project["dependencies"]]
    assert "pywebpush" not in named
    locked = (ROOT / "uv.lock").read_text()
    assert 'name = "pywebpush"' not in locked
