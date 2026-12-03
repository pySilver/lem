"""The server's own addresses, through the test client: who it is, its stop, the workspaces as
data, the board as an app, a task's raw page and pictures, and the addresses that go to the page
they mean. Each GET answers HEAD with its headers alone."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT, record
from lem.app import wiring
from lem.app.asking import form, saved
from lem.app.sessions import log
from lem.app.sessions.acts import Open
from lem.board import counts
from lem.board.facts import HEADER, MARK
from lem.kernel import clock
from lem.kernel.folders import MARKER
from lem.records.holds import OwnerHold
from lem.store import places, tasks
from unit.board.pages.markup import Parsed
from unit.owner import looked

if TYPE_CHECKING:
    from pathlib import Path

    from unit.board.service.given import Board

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 20
WEBP = b"RIFF\x1a\x00\x00\x00WEBPVP8 " + b"\x00" * 14
OWN_PAGE = {"Origin": "http://127.0.0.1:4999"}


def test_api_server_names_the_server_of_this_home_folder_with_its_own_header(
    board: Board,
) -> None:
    answer = board.main().get("/api/server")
    assert answer.headers[HEADER] == MARK
    told = answer.json()
    assert (told["home"], told["host"], told["aliases"]) == (
        str(board.home),
        "studio",
        ["old-name"],
    )
    assert told["push"] == {}
    head = board.main().head("/api/server")
    assert (head.status_code, head.content) == (200, b"")


def test_the_stop_is_taken_from_a_program_here_and_refused_from_a_page_or_elsewhere(
    board: Board,
) -> None:
    assert board.main().post("/api/server/stop", headers=OWN_PAGE).status_code == 403
    assert board.main(("10.0.0.9", 50000)).post("/api/server/stop").status_code == 403
    assert board.stops == []
    assert board.main().post("/api/server/stop").status_code == 200
    assert board.stops == ["stop"]


def test_a_board_page_limits_referrers_and_refuses_a_null_origin(board: Board) -> None:
    client = board.main()
    root = "/studio/shop/"
    page = client.get(root)
    assert page.status_code == 200
    assert page.headers["referrer-policy"] == "same-origin"
    tasks.create(board.state, record("fix-the-login", status="building"))
    response = client.post(
        f"{root}tasks/fix-the-login/session", headers={"Origin": "null"}
    )
    assert response.status_code == 403
    assert tasks.read(board.state, "fix-the-login").journal == ()


def test_api_workspaces_counts_the_tasks_that_wait_and_build(board: Board) -> None:
    tasks.create(board.state, record("fix-the-login", status="building"))
    tasks.create(board.state, record("add-a-flag", status="landing"))
    [row] = board.main().get("/api/workspaces").json()
    assert row["name"] == "shop"
    assert row["url"] == "/studio/shop/"
    assert row["path"] == str(board.checkout)
    assert (row["building"], row["checks"], row["running"]) == (1, 1, 2)
    assert isinstance(row["waits"], int)
    assert board.main().head("/api/workspaces").status_code == 200


def wait_counts(board: Board) -> tuple[int, int, int]:
    client = board.main()
    html = Parsed(client.get("/studio/shop/").text).root
    phone = html.one(cls="m-waits").one(tag="span").words()
    side = html.one(id_="side").all(cls="side-head")[0].one(tag="em").words()
    [row] = client.get("/api/workspaces").json()
    return int(phone), int(side), row["waits"]


def test_the_board_and_its_counts_name_a_damaged_record(board: Board) -> None:
    tasks.create(board.state, record("fix-the-login", status="building"))
    tasks.create(board.state, record("add-a-flag", status="landing"))
    damaged = board.state / "tasks/add-a-flag/task.json"
    damaged.write_text("{")

    client = board.main()
    page = client.get("/studio/shop/")
    assert page.status_code == 200
    assert "fix-the-login" in page.text
    assert str(damaged) in page.text
    [row] = client.get("/api/workspaces").json()
    assert (row["building"], row["checks"]) == (1, 0)
    assert str(damaged) in row["problem"]


def test_api_workspace_counts_use_the_demo_session_that_owns_an_open_card(
    board: Board,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(clock, "now", lambda: MOMENT)
    monkeypatch.setattr(counts, "FRESH", 0)
    git = ModelGit.init(board.checkout, {})
    monkeypatch.setattr(wiring, "bound", lambda _: fake_ports(git, LocalForge(git)))
    slug = "fix-the-login"
    tasks.create(board.state, record(slug, status="building"))
    (board.state / "demo").touch()
    folder = places.task_folder(board.state, slug)
    log.reached(
        folder,
        Open(at=MOMENT, session="S1", name=slug, phase="build", why="owner"),
    )
    saved.keep(
        folder, form.metadata({"prompt": "Keep this note?"}, "P1", "S1"), b"card"
    )
    assert wait_counts(board) == (1, 1, 1)
    log.reached(
        folder,
        Open(
            at=MOMENT + timedelta(seconds=1),
            session="S2",
            name=slug,
            phase="build",
            why="owner",
        ),
    )
    assert wait_counts(board) == (0, 0, 0)


def test_api_workspace_counts_use_the_current_base_for_a_merge_review(
    board: Board,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(clock, "now", lambda: MOMENT)
    git = ModelGit.init(
        board.checkout, {".lem/settings.toml": b'[branch]\nbase = "main"\n'}
    )
    monkeypatch.setattr(wiring, "bound", lambda _: fake_ports(git, LocalForge(git)))
    # a read that says merge, of another base, for a merge that is the merge agent's: the
    # merge agent reads the base of now first, and nothing waits for the owner
    task = looked.opened(
        proposed=looked.proposed(), reads=(looked.read("merge"),)
    ).record
    tasks.create(board.state, task)
    assert wait_counts(board) == (0, 0, 0)


def test_the_board_as_an_app_and_its_worker_at_the_root(board: Board) -> None:
    manifest = board.main().get("/manifest.webmanifest")
    assert manifest.headers["content-type"] == "application/manifest+json"
    assert manifest.json()["start_url"] == "/"
    icons = [icon["src"] for icon in manifest.json()["icons"]]
    for icon in icons:
        assert board.main().get(icon).status_code == 200
    worker = board.main().get("/sw.js")
    assert worker.headers["service-worker-allowed"] == "/"
    assert "/api/push/latest" in worker.text
    assert board.main().head("/sw.js").status_code == 200
    assert board.main().head("/manifest.webmanifest").status_code == 200


def test_a_tasks_html_page_comes_only_from_the_raw_route_under_a_sandbox(
    board: Board,
) -> None:
    tasks.create(board.state, record("fix-the-login"))
    folder = board.state / "tasks" / "fix-the-login"
    (folder / "talk.html").write_text("<p>the talk</p>")
    (folder / "notes.md").write_text("# notes")
    (folder / ".lock").write_text("")
    base = "/studio/shop/tasks/fix-the-login/raw/"
    page = board.main().get(f"{base}talk.html")
    assert page.status_code == 200
    assert page.headers["content-security-policy"].startswith("sandbox")
    for path in (
        "notes.md",
        ".lock",
        "task.json",
        "../../../shop/.git",
        "nothing.html",
    ):
        assert board.main().get(f"{base}{path}").status_code == 404, path
    assert board.main().head(f"{base}talk.html").status_code == 200
    unknown = board.main().get("/studio/shop/tasks/no-such-task/raw/talk.html")
    assert unknown.status_code == 404


def test_a_tasks_picture_comes_from_its_media_route_and_nothing_else_does(
    board: Board,
) -> None:
    tasks.create(board.state, record("fix-the-login"))
    media = board.state / "tasks" / "fix-the-login" / "media"
    media.mkdir()
    (media / "shot.png").write_bytes(PNG)
    (media / "shot.svg").write_text("<svg onload='x()'/>")
    (media / "fake.png").write_text("not a picture")
    (board.state / "tasks" / "fix-the-login" / "outside.png").write_bytes(PNG)
    base = "/studio/shop/tasks/fix-the-login/media/"
    shot = board.main().get(f"{base}shot.png")
    assert (shot.status_code, shot.headers["content-type"]) == (200, "image/png")
    assert "sandbox" in shot.headers["content-security-policy"]
    for path in ("shot.svg", "fake.png", "../outside.png", ".hidden.png"):
        assert board.main().get(f"{base}{path}").status_code == 404, path
    assert board.main().head(f"{base}shot.png").status_code == 200


def test_the_overview_shows_each_image_of_the_tasks_media_and_the_board_serves_it(
    board: Board,
) -> None:
    tasks.create(board.state, record("fix-the-login"))
    media = board.state / "tasks" / "fix-the-login" / "media"
    media.mkdir()
    (media / "image-1.png").write_bytes(PNG)
    (media / "image-2.webp").write_bytes(WEBP)
    client = board.main()
    page = Parsed(client.get("/studio/shop/tasks/fix-the-login").text).root
    card = page.one(id_="images")
    shown = [(one.attrs["src"], one.attrs["alt"]) for one in card.all(tag="img")]
    base = "/studio/shop/tasks/fix-the-login/media/"
    assert shown == [
        (f"{base}image-1.png", "image-1.png"),
        (f"{base}image-2.webp", "image-2.webp"),
    ]
    assert [link.attrs["href"] for link in card.all(tag="a")] == [
        src for src, _alt in shown
    ]
    served = [client.get(str(src)) for src, _alt in shown]
    assert [(one.status_code, one.headers["content-type"]) for one in served] == [
        (200, "image/png"),
        (200, "image/webp"),
    ]


@pytest.mark.parametrize("link", ["task", "media", "other-task"])
def test_task_files_refuse_a_root_link_outside_its_boundary(
    board: Board,
    tmp_path: Path,
    link: str,
) -> None:
    tasks.create(board.state, record("fix-the-login"))
    folder = board.state / "tasks" / "fix-the-login"
    outside = (folder.parent if link == "other-task" else tmp_path) / "outside"
    outside.mkdir()
    if link == "task":
        (outside / "talk.html").write_text("<p>outside</p>")
        folder.rename(folder.with_name("moved"))
        folder.symlink_to(outside, target_is_directory=True)
        path = "raw/talk.html"
    else:
        (outside / "shot.png").write_bytes(PNG)
        (folder / "media").symlink_to(outside, target_is_directory=True)
        path = "media/shot.png"
    url = f"/studio/shop/tasks/fix-the-login/{path}"
    assert board.main().get(url).status_code == 404
    assert board.main().head(url).status_code == 404


def test_task_files_refuse_a_slot_that_links_to_a_sibling_task(board: Board) -> None:
    tasks.create(board.state, record("fix-the-login"))
    root = board.state / "tasks"
    task = root / "fix-the-login"
    (root / "update-docs").symlink_to(task, target_is_directory=True)
    (task / "talk.html").write_text("<p>the login report</p>")
    (task / "media").mkdir()
    (task / "media" / "shot.png").write_bytes(PNG)
    for artifact in ("raw/talk.html", "media/shot.png"):
        assert (
            board.main().get(f"/studio/shop/tasks/fix-the-login/{artifact}").status_code
            == 200
        )
        linked = f"/studio/shop/tasks/update-docs/{artifact}"
        assert board.main().get(linked).status_code == 404
        assert board.main().head(linked).status_code == 404


@pytest.mark.parametrize("state", ["old", "linked"])
def test_raw_and_media_refuse_old_or_relocated_state(
    board: Board, tmp_path: Path, state: str
) -> None:
    tasks.create(board.state, record("fix-the-login"))
    folder = board.state / "tasks" / "fix-the-login"
    (folder / "talk.html").write_text("<p>the talk</p>")
    (folder / "media").mkdir()
    (folder / "media" / "shot.png").write_bytes(PNG)
    if state == "old":
        (board.state / MARKER).unlink()
    else:
        outside = tmp_path / "other-checkout" / ".lem"
        outside.mkdir(parents=True)
        moved = board.state.rename(outside / "state")
        board.state.symlink_to(moved, target_is_directory=True)
    urls = [
        f"/studio/shop/tasks/fix-the-login/{artifact}"
        for artifact in ("raw/talk.html", "media/shot.png")
    ]
    assert [board.main().get(url).status_code for url in urls] == [404, 404]


@pytest.mark.parametrize(
    ("asked", "goes"),
    [
        ("/old-name/shop/waits?q=1", "/studio/shop/waits?q=1"),
        ("/old-name", "/studio/"),
        ("/old-name/", "/studio/"),
        ("/studio/shop", "/studio/shop/"),
        ("/shop/tasks/fix-the-login", "/studio/shop/tasks/fix-the-login"),
        ("/shop/backlog?filter=x", "/studio/shop/backlog?filter=x"),
        ("/shop/no-such-view?x=1", "/studio/shop/"),
        ("/shop", "/studio/shop/"),
    ],
)
def test_the_machines_other_name_and_an_address_with_no_machines_name_go_to_the_same_page(
    board: Board, asked: str, goes: str
) -> None:
    answer = board.main().get(asked, follow_redirects=False)
    assert (answer.status_code, answer.headers["location"]) == (302, goes)
    assert board.main().head(asked, follow_redirects=False).status_code == 302


@pytest.mark.parametrize("asked", ["/nowhere/", "/studio/nowhere", "/nowhere"])
def test_an_address_no_page_means_is_404(board: Board, asked: str) -> None:
    assert board.main().get(asked, follow_redirects=False).status_code == 404


def test_the_main_listener_reads_nothing_for_a_host_that_is_none_of_its_own_names(
    board: Board,
) -> None:
    refused = board.main().get("/api/server", headers={"Host": "evil.example:4999"})
    assert refused.status_code == 403
    assert "open it as http://127.0.0.1:4999/" in refused.text
    for host in ("127.0.0.1", "localhost:4999", "[::1]:4999"):
        assert (
            board.main().get("/api/server", headers={"Host": host}).status_code == 200
        )


def test_a_task_held_for_the_owner_is_one_thing_that_waits(board: Board) -> None:
    held = OwnerHold(on="criteria", line="approve the criteria", since=MOMENT)
    tasks.create(board.state, record("add-a-flag", status="building", hold=held))
    [row] = board.main().get("/api/workspaces").json()
    assert row["waits"] == 1
