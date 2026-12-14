"""The board's read contract (rows C186 to C191 of area 12 of the merged list of 2026-12-08): the
door of each listener before any page, the session act only from this Mac, the routes that only
read, the pages that open on every state, and a task's files that never reach past the task's
folder.

Every request goes to the board's own app over one workspace in the test's folder, through
Starlette's test client or as one ASGI call of the app (`given.asked`) where the client cannot
send the request as the case writes it. No server listens and no session opens."""

import re
from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING, get_args

import pytest
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from fakes.records import noted, record
from lem.board.acts import session
from lem.board.door import Door
from lem.board.pages import render
from lem.board.pages.routes import TABS, VIEWS
from lem.records.task import Status
from lem.store import tasks
from unit.board.service.given import DOOR, MAC, MAIN, OWNER, Answer, asked, made

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from starlette.testclient import TestClient

    from lem.records.record import Record
    from unit.board.service.given import Board

ROOT = "/studio/shop"
SLUG = "export-notes"
TASK = f"{ROOT}/tasks/{SLUG}"
PAGE = f"{ROOT}/"
LOCAL = f"http://127.0.0.1:{MAIN}"
OWN = f"127.0.0.1:{MAIN}".encode()
# The address to open, which the Shield's line of a 403 names (`shield.host_refusal`).
REFUSED = f"http://127.0.0.1:{MAIN}/"
# The routes of the board that may answer a method other than GET and HEAD, each with the
# methods it may answer. A route of the list need not exist: `/api/busy` is on this branch, and
# commit 1cdc1ce84 of `main` removes it, after which its line is no longer needed. `/api/update`
# carries the overlay's GET and the owner's confirm of the update of Lem, the board's second
# act by his word of 2026-12-13 (`test_only_the_owners_confirm_starts_the_update`).
WRITES = {
    "/api/server/stop": {"POST"},
    "/{host}/{workspace}/tasks/{slug}/session": {"POST"},
    "/{host}/{workspace}/lines/{session}/session": {"POST"},
    "/{peer}/{workspace}/agterm/{session}": {"POST"},
    "/api/busy": {"GET", "HEAD", "POST"},
    "/api/update": {"GET", "HEAD", "POST"},
}
READS = {"GET", "HEAD"}
FORM = re.compile(r"<\s*form\b", re.IGNORECASE)


def answer_of(client: TestClient, path: str, **sent: object) -> Answer:
    """The answer of one request of the test client, a GET or, with `post`, a POST."""
    if sent.pop("post", False):
        got = client.post(path, headers=sent.get("headers"))
    else:
        got = client.get(path, headers=sent.get("headers"))
    return Answer(got.status_code, got.content)


def at_the_door(
    logins: list[str], *, funnel: bool = False
) -> Callable[[Board], Answer]:
    """The board's page asked through the door, as `tailscale serve` passes it on, with each
    login of `logins` and, with `funnel`, Funnel's mark."""
    headers = [("Host", f"{MAC}:{DOOR}")]
    headers += [("Tailscale-User-Login", login) for login in logins]
    if funnel:
        headers.append(("Tailscale-Funnel-Request", "1"))
    return lambda board: answer_of(board.door(), PAGE, headers=headers)


def named(host: str) -> Callable[[Board], Answer]:
    """The board's page asked on the main listener with the one `Host` `host`."""
    return lambda board: answer_of(board.main(), PAGE, headers={"Host": host})


def hosts(*names: bytes) -> Callable[[Board], Answer]:
    """The board's page asked on the main listener with each `Host` line of `names`."""
    return lambda board: asked(board.app, PAGE, [(b"host", name) for name in names])


def act(client: str, origin: str) -> Callable[[Board], Answer]:
    """The click "Open the session" on the task, from `client` with the `Origin` `origin`."""
    return lambda board: answer_of(
        board.main((client, 50000)),
        f"{TASK}/session",
        headers={"Origin": origin},
        post=True,
    )


@dataclass(frozen=True)
class Knock:
    """One request at the board: how it is sent, whether the door is open, the status it gets,
    the one value its answer must carry (a 403 of the door or of an act carries none but its
    status), and whether the act runs."""

    sent: Callable[[Board], Answer]
    status: int
    said: str | None
    door: bool = False
    acts: bool = False


DOOR_ROWS = [
    pytest.param(Knock(at_the_door([OWNER]), 200, SLUG, door=True), id="door-owner"),
    pytest.param(
        Knock(at_the_door([OWNER], funnel=True), 403, None, door=True),
        id="door-funnel",
    ),
    pytest.param(Knock(at_the_door([]), 403, None, door=True), id="door-no-login"),
    pytest.param(
        Knock(at_the_door([OWNER, OWNER]), 403, None, door=True),
        id="door-two-logins",
    ),
    pytest.param(
        Knock(at_the_door(["other@example.com"]), 403, None, door=True),
        id="door-another-login",
    ),
    pytest.param(Knock(named("evil.example"), 403, REFUSED), id="host-foreign"),
    pytest.param(Knock(hosts(), 403, REFUSED), id="host-missing"),
    pytest.param(Knock(hosts(OWN, OWN), 403, REFUSED), id="host-repeated"),
    pytest.param(Knock(named(OWN.decode()), 200, SLUG), id="host-own"),
    pytest.param(
        Knock(act("127.0.0.1", "http://other.example"), 403, None),
        id="act-foreign-origin",
    ),
    pytest.param(Knock(act("192.0.2.1", LOCAL), 403, None), id="act-not-local"),
    pytest.param(
        Knock(act("127.0.0.1", LOCAL), 200, "Selected", acts=True), id="act-local"
    ),
]


@pytest.mark.parametrize("knock", DOOR_ROWS)
def test_door_lets_in_only_the_request_its_listener_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, knock: Knock
) -> None:
    """C186, C187, C188: the door passes the owner's GET with his one login and refuses Funnel,
    no login, two logins and another login than the owner's; the main listener refuses a
    missing, a repeated and a foreign `Host` with the Shield's line before any page; a session
    act from a foreign origin or from a client that is not local gets 403 and its function is
    not called, which holds the rule, since that function is the act's one writer and a
    stand-in here; the task's record reads the same, so the door and the route write nothing of
    it either. The main listener passes its own `Host`, and a session act from this Mac
    runs."""
    door = Door(name=MAC, port=DOOR, owner=OWNER, reread=lambda before: before)
    board = made(tmp_path, door if knock.door else None)
    before = tasks.create(board.state, noted("The task opened.")(record(SLUG)))
    calls: list[tuple[Path, str, str]] = []

    def gone_to(checkout: Path, slug: str, via: str) -> str:
        calls.append((checkout, slug, via))
        return "Selected"

    monkeypatch.setattr(session, "gone_to", gone_to)
    answer = knock.sent(board)
    carried = knock.said is None or knock.said in answer.text
    assert (answer.status, carried) == (knock.status, True), answer.text
    if knock.status == 403:
        assert "<html" not in answer.text.lower()
    assert calls == ([(board.checkout, SLUG, "local")] if knock.acts else [])
    assert tasks.read(board.state, SLUG) == before


UPDATE = "/api/update"
# The owner's confirm as the overlay sends it: the release and the digest of the plan it showed.
CONFIRM = b'{"to": "0.4.33", "plan": "0123456789abcdef"}'
CONFIRMED = ["update", "--to", "0.4.33", "--plan", "0123456789abcdef", "--yes"]


@dataclass(frozen=True)
class Update:
    """One request at the update's routes: its method and path, the client and the `Origin` it
    comes with, the status it gets, and whether it starts `lem update`."""

    method: str
    path: str
    client: str
    origin: str | None
    status: int
    starts: bool = False


@pytest.mark.parametrize(
    "asked_for",
    [
        pytest.param(Update("GET", UPDATE, "127.0.0.1", None, 200), id="overlay"),
        pytest.param(
            Update("GET", f"{UPDATE}/state", "127.0.0.1", None, 200), id="state"
        ),
        pytest.param(
            Update("POST", UPDATE, "127.0.0.1", "http://other.example", 403),
            id="confirm-foreign-origin",
        ),
        pytest.param(
            Update("POST", UPDATE, "192.0.2.1", LOCAL, 403), id="confirm-not-local"
        ),
        pytest.param(
            Update("POST", UPDATE, "127.0.0.1", LOCAL, 200, starts=True), id="confirm"
        ),
    ],
)
def test_only_the_owners_confirm_starts_the_update(
    board: Board, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, asked_for: Update
) -> None:
    """Criterion 3 of the update of Lem (docs/plans/2026-12-13-board-offers-the-new-release-
    with-its-changelog.md): the overlay's body and the update's state, which a click on Update
    and an open overlay ask for, start no `lem update`; a confirm from a foreign origin or a
    client that is not local is refused and starts none; the owner's confirm from his page
    starts `lem update` with the release and the plan he confirmed, and `--yes`. A stand-in
    `lem update` writes the words it got and names its attempt."""
    started = tmp_path / "started"
    stand_in = tmp_path / "lem"
    stand_in.write_text(
        f"#!/bin/sh\necho \"$@\" > {started}\necho 'attempt: 20261214T090000Z-abcdef' >&2\n",
        encoding="utf-8",
    )
    stand_in.chmod(0o755)
    monkeypatch.setattr(
        "lem.board.acts.update_start.command_of", lambda _environ: stand_in
    )
    headers = {} if asked_for.origin is None else {"Origin": asked_for.origin}
    sent = CONFIRM if asked_for.method == "POST" else None
    got = board.main((asked_for.client, 50000)).request(
        asked_for.method, asked_for.path, content=sent, headers=headers
    )
    assert (got.status_code, started.is_file()) == (
        asked_for.status,
        asked_for.starts,
    ), got.text
    if asked_for.starts:
        assert started.read_text(encoding="utf-8").split() == CONFIRMED


def methods_only_read(board: Board) -> None:
    """C189: each route answers GET and HEAD only, but for the routes of WRITES, each of which
    answers no method its line does not name; the one mount is the installed files."""
    for route in board.app.routes:
        if isinstance(route, Mount):
            assert (route.path, type(route.app)) == ("/assets", StaticFiles)
            continue
        assert isinstance(route, Route), route
        allowed = WRITES.get(route.path, READS)
        assert route.methods is not None, route.path
        assert route.methods <= allowed, (route.path, route.methods)


def no_form(_board: Board) -> None:
    """C189: no template of the board holds a form."""
    loader = render.ENV.loader
    assert loader is not None
    for name in render.ENV.list_templates():
        source, _, _ = loader.get_source(render.ENV, name)
        assert not FORM.search(source), name


def files_of(root: Path) -> dict[str, tuple[int, bytes | None]]:
    """Each path below `root`, with its modification time and a file's bytes."""
    return {
        str(path.relative_to(root)): (
            path.stat().st_mtime_ns,
            path.read_bytes() if path.is_file() else None,
        )
        for path in sorted(root.rglob("*"))
    }


def opens(board: Board, made_record: Record) -> None:
    """C190: with the task of `made_record`, each view and each tab of the task answers 200,
    each tab names the task, and the GETs leave the workspace and Lem's home as they were."""
    slug = made_record.task.slug
    tasks.create(board.state, made_record)
    before = (files_of(board.checkout), files_of(board.home))
    client = board.main()
    for view in ("/", PAGE, *(f"{ROOT}/{name}" for name in VIEWS)):
        assert client.get(view).status_code == 200, view
    task = f"{ROOT}/tasks/{slug}"
    for tab in (task, *(f"{task}/{name}" for name in TABS)):
        got = client.get(tab)
        assert (got.status_code, slug in got.text) == (200, True), (tab, got.text)
    assert (files_of(board.checkout), files_of(board.home)) == before


def opened(status: Status) -> Record:
    """A task in `status` with the state entry that `lem task open` writes."""
    return noted("The task opened.")(record(f"notes-{status}", status=status))


# The new request of a task the release stop dropped, as `app/tasks/goes_on.py:as_request`
# publishes it: shaping, with an empty journal.
RESUMED = record("notes-resumed", status="shaping", resumed_from="notes-dropped")

ROUTE_ROWS = [
    pytest.param(methods_only_read, id="methods"),
    pytest.param(no_form, id="forms"),
    *(
        pytest.param(partial(opens, made_record=opened(status)), id=f"pages-{status}")
        for status in get_args(Status.__value__)
    ),
    pytest.param(partial(opens, made_record=RESUMED), id="pages-resumed"),
]


@pytest.mark.parametrize("check", ROUTE_ROWS)
def test_routes_only_read_and_each_page_opens_on_each_state(
    board: Board, check: Callable[[Board], None]
) -> None:
    """C189 and C190, one row each: the routes and templates, and the pages of one state."""
    check(board)


def outside(board: Board, tmp_path: Path) -> dict[str, Path]:
    """The task with its own `note.html` and a `link.html` that leads to another task's
    `note.html`; the file each spelling names, outside the task but for `note.html`."""
    tasks.create(board.state, noted("The task opened.")(record(SLUG)))
    tasks.create(board.state, noted("The task opened.")(record("other-task")))
    folder = board.state / "tasks" / SLUG
    (folder / "note.html").write_bytes(b"the task's own")
    other = board.state / "tasks" / "other-task" / "note.html"
    other.write_bytes(b"another task's")
    his = tmp_path / "his.html"
    his.write_bytes(b"his own")
    (folder / "link.html").symlink_to(other)
    return {
        "../other-task/note.html": other,
        str(his): his,
        "link.html": other,
        "note.html": folder / "note.html",
    }


@pytest.mark.parametrize(
    ("path", "status"),
    [
        pytest.param("../other-task/note.html", 404, id="dot-dot"),
        pytest.param("absolute", 404, id="absolute"),
        pytest.param("link.html", 404, id="link"),
        pytest.param("note.html", 200, id="plain"),
    ],
)
def test_a_task_file_reaches_no_file_outside_the_task(
    board: Board, tmp_path: Path, path: str, status: int
) -> None:
    """C191: a task's file asked with `..`, with the absolute path of his file, or by a link
    that leads to another task's file is not found; a plain name below the task gives it. Each
    named file is there, so a read that escapes gets 200."""
    files = outside(board, tmp_path)
    if path == "absolute":
        path = str(tmp_path / "his.html")
    assert files[path].is_file()
    answer = asked(board.app, f"{TASK}/raw/{path}", [(b"host", OWN)])
    assert answer.status == status, answer.text
    if status == 200:
        assert answer.body == files[path].read_bytes()
