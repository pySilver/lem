"""The owner's "busy" and "back" reach each joined machine in either direction, and a machine that
did not answer takes the newest of the two words when it answers again (criterion 9 of
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 4): the take of a joined
machine's word, the address `/api/busy` that a joined board reads and sends to, and the look of
a joined machine that keeps the newer word on both sides. The same "busy" on both sides sweeps
again, at each look, each task that still owes the owner a question or an effect, and nothing
else (criterion 2 of `docs/plans/2026-12-05-go-alone-review-fixes.md`, task 2); it wakes a task's
session only when it changed the task, while a newer "busy" wakes each that goes alone by it
(criterion 2 of `docs/plans/2026-12-05-go-alone-second-review-fixes.md`, task 2)."""

import asyncio
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import partial
from http import HTTPStatus
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest
from msgspec.structs import replace

from fakes.peers import looked
from lem.addons.peers import busy_take, busy_word, registry, table
from lem.app import wiring
from lem.app.decisions.writing import updated
from lem.app.owner import busy as owner_busy
from lem.app.sessions import opening
from lem.app.tasks import alone_reach, alone_read
from lem.board import machine, workspaces
from lem.kernel import clock, folders, paths
from lem.kernel.errors import Refusal
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.busy import Busy
from lem.records.decisions import Taken
from lem.records.holds import ReleaseHold
from lem.store import busy, places
from unit.asks import world as asks
from unit.board.acts.conftest import board_of
from unit.owner import alone_world

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from lem.app.tasks.alone_reach import Reach
    from lem.ports.place import Place
    from unit.board.acts.conftest import Board
    from unit.owner.alone_world import World

EXPORT = alone_world.SLUG
# The minute of the case's pages, and the owner's "busy" at 08:00 of that day on this Mac's
# clock, so that the board, which shows the local time, says 08:00 in every zone.
NINE = datetime(2026, 12, 5, 9, 0, tzinfo=UTC)
EIGHT = NINE.astimezone().replace(hour=8, minute=0, second=0).astimezone(UTC)
NOON = EIGHT + timedelta(hours=4)
BUSY_LINE = "No longer asked: you are busy"
PEER = "desk"
PORT = 19037
DOOR = "https://studio.test:4998"


def word(said: str, at: datetime, heard_on: str = "macbook") -> Busy:
    return msgspec.convert({"word": said, "at": at, "machine": heard_on}, Busy)


@dataclass
class Mac:
    """A machine: Lem's home folder, and one repository on its board with export-notes-in-order
    in its interview, whose question waits in the owner's Inbox."""

    home: Path
    shop: World

    def bind(self, folder: Path) -> Reach:
        assert folder.resolve() == self.shop.checkout.resolve()
        return self.shop.reach

    @property
    def take(self) -> busy_take.Take:
        return partial(busy_take.taken, self.home, self.bind)

    def alone(self) -> bool:
        """Whether export-notes-in-order goes alone by the word of this machine's file."""
        found = alone_read.read_of(self.shop.read().task, busy.read(self.home))
        return found.alone

    def withdrawn(self) -> list[str]:
        return [m.body for _, m in self.shop.inbox.messages if m.supersedes]

    def states(self) -> list[str]:
        """The state of each question of export-notes-in-order's ask."""
        return [one.state for one in self.shop.read().task.asks[0].questions]

    def picks(self) -> list[str]:
        """Each option Lem took for the owner on export-notes-in-order."""
        return [
            one.chose
            for one in self.shop.read().task.decisions
            if isinstance(one, Taken) and one.by == "lem"
        ]


def mac_of(home: Path, checkout: Path) -> Mac:
    folders.home_marked(home)
    shop = alone_world.world_of(checkout)
    asks.task(shop.checkout)
    shop.put()
    workspaces.changed(home, str(shop.checkout), add=True)
    return Mac(home=home, shop=shop)


def served(mac: Mac, monkeypatch: pytest.MonkeyPatch) -> None:
    """The board server of `mac` reaches its repository through the case's fakes."""

    def reach_of(folder: Path, environ: Mapping[str, str]) -> Reach:
        assert paths.home(environ) == mac.home
        return mac.bind(folder)

    monkeypatch.setattr(alone_reach, "served", reach_of)


@pytest.fixture
def mini(tmp_path: Path) -> Mac:
    return mac_of(tmp_path / "mini-home", tmp_path / "mini")


def test_a_joined_machines_word_reaches_a_repository_in_no_session_and_with_no_caller(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = tmp_path / "shop"
    (checkout / ".git").mkdir(parents=True)
    (checkout / ".lem").mkdir()
    places: dict[str, Place] = {}

    def adapter(module: str, place: Place) -> str:
        places[module] = place
        return module

    monkeypatch.setattr(wiring, "adapter", adapter)
    config = str(tmp_path / "config")
    environ = {"XDG_CONFIG_HOME": config, "PLANNOTATOR_SESSION_TAG": "claude-code:his"}
    reach = alone_reach.served(checkout, environ)
    home = paths.home(environ)
    assert reach.here.caller is None
    assert reach.here.home == home
    assert reach.here.where.checkout == checkout.resolve()
    assert reach.inbox == "lem.adapters.plannotator"
    inbox = places["lem.adapters.plannotator"]
    assert dict(inbox.environ) == {"XDG_CONFIG_HOME": config}
    assert (inbox.home, places["lem.adapters.git_cli"].home) == (home, home)


@pytest.mark.usefixtures("asked_as_before")
def test_a_newer_word_of_a_joined_machine_is_taken_as_the_owners_command_takes_it(
    mini: Mac,
) -> None:
    heard = word("busy", EIGHT)
    assert mini.take(heard)
    assert busy.read(mini.home) == heard
    assert mini.shop.read().task.owner_review == EIGHT
    assert mini.withdrawn() == [BUSY_LINE]
    assert mini.alone()
    assert not mini.take(heard)
    assert not mini.take(word("back", EIGHT - timedelta(minutes=1), "mini"))
    assert busy.read(mini.home) == heard
    back = word("back", NOON)
    assert mini.take(back)
    assert busy.read(mini.home) == back
    assert not mini.alone()
    assert mini.shop.read().task.owner_review == EIGHT


def test_the_main_listener_takes_no_word_and_answers_a_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = board_of(tmp_path, monkeypatch, door=False)
    sent = msgspec.json.encode(word("busy", EIGHT))
    refused = board.client.post(busy_word.PATH, content=sent)
    assert refused.status_code == HTTPStatus.FORBIDDEN
    assert "lem owner busy" in refused.text
    assert busy.read(board.home) is None
    assert board.client.get(busy_word.PATH).json() is None
    busy.said(board.home, word("back", NOON))
    assert board.client.get(busy_word.PATH).json()["word"] == "back"


@pytest.mark.usefixtures("asked_as_before")
def test_the_door_takes_a_newer_word_and_answers_the_word_in_force(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    door = board_of(tmp_path, monkeypatch, door=True)
    here = mac_of(door.home, door.checkout)
    served(here, monkeypatch)
    heard = word("busy", EIGHT)

    def posted(body: bytes) -> httpx.Response:
        return door.client.post(busy_word.PATH, content=body)

    answer = posted(msgspec.json.encode(heard))
    assert answer.status_code == HTTPStatus.OK
    assert msgspec.json.decode(answer.content, type=Busy) == heard
    assert here.alone()
    assert here.withdrawn() == [BUSY_LINE]
    older = posted(msgspec.json.encode(word("back", EIGHT - timedelta(hours=1))))
    assert msgspec.json.decode(older.content, type=Busy) == heard
    assert busy.read(door.home) == heard
    assert posted(b'{"word": "away"}').status_code == HTTPStatus.BAD_REQUEST
    long = b" " * 5000 + msgspec.json.encode(heard)
    assert posted(long).status_code == HTTPStatus.REQUEST_ENTITY_TOO_LARGE
    assert busy.read(door.home) == heard


class Desk:
    """A joined board as the network shows it: asleep or awake, with or without the address of
    the owner's word (a release before this one has none), its word, and each word it was
    sent."""

    def __init__(self, *, knows_words: bool = True) -> None:
        self.awake = False
        self.knows_words = knows_words
        self.word: Busy | None = None
        self.sent: list[Busy] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        if not self.awake:
            raise httpx.ConnectError("asleep", request=request)
        if request.url.path == "/api/workspaces":
            return httpx.Response(200, json=[])
        if not self.knows_words:
            return httpx.Response(HTTPStatus.NOT_FOUND, text="Not Found")
        if request.method == "POST":
            heard = msgspec.json.decode(request.content, type=Busy)
            self.sent.append(heard)
            if busy_take.newer(heard, self.word):
                self.word = heard
        return httpx.Response(200, content=msgspec.json.encode(self.word))


async def address(host: str, port: int) -> str:
    assert (host, port) == (PEER, PORT)
    return f"https://{PEER}.test.invalid:{PORT}"


@dataclass
class Joined:
    """This machine's registry, joined to the desk."""

    peers: registry.Registry
    desk: Desk

    def look(self) -> None:
        """One look at the desk, due at once."""
        self.peers.reload()[PEER].tried = float("-inf")
        asyncio.run(looked(self.peers))


def joined_to(mac: Mac, desk: Desk) -> Joined:
    table.change(mac.home, PEER, PORT)
    peers = registry.Registry(
        home=mac.home,
        own="macbook",
        address=address,
        transport=httpx.MockTransport(desk.handle),
        take=mac.take,
    )
    return Joined(peers=peers, desk=desk)


def test_a_sleeping_machine_takes_the_newer_word_when_it_answers_and_the_same_busy_goes_each_look(
    tmp_path: Path,
) -> None:
    mac = mac_of(tmp_path / "home", tmp_path / "shop")
    seen = joined_to(mac, Desk())
    heard = word("busy", EIGHT)
    owner_busy.busied(mac.home, (mac.shop.checkout,), heard, mac.bind)
    seen.look()
    assert (seen.desk.word, seen.desk.sent) == (None, [])
    assert not seen.peers.known[PEER].seen.reachable
    seen.desk.awake = True
    seen.look()
    assert seen.desk.word == heard
    seen.look()
    assert seen.desk.sent == [heard, heard]


def test_a_same_back_goes_nowhere_and_runs_nothing(tmp_path: Path) -> None:
    mac = mac_of(tmp_path / "home", tmp_path / "shop")
    seen = joined_to(mac, Desk())
    seen.desk.awake = True
    back = word("back", NOON)
    busy.said(mac.home, back)
    seen.desk.word = back
    before = mac.shop.read().revision
    seen.look()
    assert seen.desk.sent == []
    assert mac.shop.read().revision == before
    assert mac.states() == ["open", "open", "open"]


class Reads:
    """Each call of the fake Inbox, by its name."""

    def __init__(self, mac: Mac, monkeypatch: pytest.MonkeyPatch) -> None:
        self.calls: list[str] = []
        inbox = mac.shop.inbox
        for name in ("thread", "listed", "status", "send"):
            monkeypatch.setattr(inbox, name, self.counted(name, getattr(inbox, name)))

    def counted[**Args, Out](
        self, name: str, call: Callable[Args, Out]
    ) -> Callable[Args, Out]:
        def kept(*args: Args.args, **kwargs: Args.kwargs) -> Out:
            self.calls.append(name)
            return call(*args, **kwargs)

        return kept


def test_the_same_busy_with_nothing_owed_reads_no_inbox_and_writes_no_record(
    mini: Mac, monkeypatch: pytest.MonkeyPatch
) -> None:
    heard = word("busy", EIGHT)
    assert mini.take(heard)
    assert mini.states() == ["withdrawn", "withdrawn", "withdrawn"]
    assert not mini.shop.read().task.asks[0].due
    asks.task(
        mini.shop.checkout, slug="gift-note-in-export", status="building", hold=None
    )
    revisions = {
        slug: mini.shop.read(slug).revision for slug in (EXPORT, "gift-note-in-export")
    }
    reads = Reads(mini, monkeypatch)
    assert not mini.take(heard)
    assert not mini.take(heard)
    assert reads.calls == []
    for slug, revision in revisions.items():
        assert mini.shop.read(slug).revision == revision
    assert mini.shop.read("gift-note-in-export").task.owner_review is None


def test_the_same_busy_over_a_question_his_own_words_answer_writes_and_wakes_nothing(
    mini: Mac,
) -> None:
    opening.open_session(mini.shop.reach.here, EXPORT, "new", None, EIGHT)
    words = ThreadAnswer(other="Only for a note older than a day")
    mini.shop.inbox.owner_answers("msg_1", {"msg_1/q-2": words}, "Answered 1 question.")
    heard = word("busy", EIGHT)
    assert mini.take(heard)
    assert mini.states() == ["withdrawn", "open", "withdrawn"]
    woke = [
        line for _, line in mini.shop.terminal.told if line == f"lem: {EXPORT} owner"
    ]
    assert len(woke) == 1
    revision = mini.shop.read().revision
    assert not mini.take(heard)
    assert not mini.take(heard)
    assert mini.states() == ["withdrawn", "open", "withdrawn"]
    again = [
        line for _, line in mini.shop.terminal.told if line == f"lem: {EXPORT} owner"
    ]
    assert again == woke
    assert mini.shop.read().revision == revision


def stopped(message: object) -> None:
    raise Refusal("plannotator-no-inbox", "the Inbox stopped", "start it")


def woke(mac: Mac, slug: str = EXPORT) -> int:
    """How many times the task's live session got `lem: SLUG owner`."""
    return sum(1 for _, line in mac.shop.terminal.told if line == f"lem: {slug} owner")


def test_a_withdrawal_the_sweep_could_not_send_goes_at_the_next_take_of_the_same_busy(
    mini: Mac, monkeypatch: pytest.MonkeyPatch
) -> None:
    opening.open_session(mini.shop.reach.here, EXPORT, "new", None, EIGHT)
    heard = word("busy", EIGHT)
    inbox = mini.shop.inbox
    with monkeypatch.context() as down:
        down.setattr(inbox, "send", stopped)
        assert mini.take(heard)
    assert mini.states() == ["withdrawn", "withdrawn", "withdrawn"]
    assert mini.picks() == ["A", "Yes"]
    assert mini.withdrawn() == []
    assert mini.shop.read().task.asks[0].due
    assert woke(mini) == 1
    assert not mini.take(heard)
    assert mini.withdrawn() == [BUSY_LINE]
    assert not mini.shop.read().task.asks[0].due
    assert mini.picks() == ["A", "Yes"]
    assert woke(mini) == 2
    assert not mini.take(heard)
    assert woke(mini) == 2


def test_a_withdrawal_that_fails_again_at_the_same_busy_wakes_no_session(
    mini: Mac, monkeypatch: pytest.MonkeyPatch
) -> None:
    opening.open_session(mini.shop.reach.here, EXPORT, "new", None, EIGHT)
    heard = word("busy", EIGHT)
    monkeypatch.setattr(mini.shop.inbox, "send", stopped)
    assert mini.take(heard)
    assert woke(mini) == 1
    assert not mini.take(heard)
    assert not mini.take(heard)
    assert mini.shop.read().task.asks[0].due
    assert mini.withdrawn() == []
    assert woke(mini) == 1


def building_mac(home: Path, checkout: Path) -> Mac:
    """A machine whose export-notes-in-order is in its build, its session live, and owes the
    owner no question and no effect."""
    folders.home_marked(home)
    shop = alone_world.world_of(checkout)
    asks.task(shop.checkout, status="building", hold=None)
    workspaces.changed(home, str(shop.checkout), add=True)
    opening.open_session(shop.reach.here, EXPORT, "new", None, EIGHT)
    return Mac(home=home, shop=shop)


def test_criterion_2_the_same_busy_taken_again_wakes_no_session_of_a_task_that_owes_nothing(
    tmp_path: Path,
) -> None:
    mini = building_mac(tmp_path / "mini-home", tmp_path / "mini")
    heard = word("busy", EIGHT)
    assert mini.take(heard)
    assert mini.alone()
    assert woke(mini) == 1
    revision = mini.shop.read().revision
    assert not mini.take(heard)
    assert not mini.take(heard)
    assert woke(mini) == 1
    assert mini.shop.read().revision == revision


def test_a_second_take_of_a_newer_busy_that_lost_the_race_to_the_file_wakes_no_session(
    tmp_path: Path,
) -> None:
    mini = building_mac(tmp_path / "mini-home", tmp_path / "mini")
    heard = word("busy", EIGHT)
    assert mini.take(heard)
    assert woke(mini) == 1
    # The second take read the file before the first wrote it, so it runs the take of a newer
    # word too, after the first take's write.
    late = owner_busy.busied(mini.home, (mini.shop.checkout,), heard, mini.bind)
    assert late.written is False
    assert woke(mini) == 1


def test_the_same_busy_runs_no_due_effect_of_a_task_begun_two_releases_back(
    mini: Mac, monkeypatch: pytest.MonkeyPatch
) -> None:
    heard = word("busy", EIGHT)
    inbox = mini.shop.inbox
    with monkeypatch.context() as down:
        down.setattr(inbox, "send", stopped)
        assert mini.take(heard)
    assert mini.shop.read().task.asks[0].due
    state = mini.shop.checkout / places.STATE
    updated(state, EXPORT, lambda record: replace(record, release="0.4.22"))
    assert not mini.take(heard)
    assert mini.withdrawn() == []
    after = mini.shop.read()
    assert after.task.asks[0].due
    assert isinstance(after.task.hold, ReleaseHold)


def test_criterion_2_the_mini_takes_the_same_busy_again_when_the_macbook_joined_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    door = board_of(tmp_path / "mini", monkeypatch, door=True)
    monkeypatch.setattr(clock, "now", lambda: NINE)
    mini = mac_of(door.home, door.checkout)
    served(mini, monkeypatch)
    book = mac_of(tmp_path / "macbook-home", tmp_path / "macbook")
    name = machine.machine_name()
    table.change(book.home, name, 4998)
    tailnet = ThroughTheDoor(door)
    peers = registry.Registry(
        home=book.home,
        own="macbook",
        address=at_door,
        transport=tailnet,
        take=book.take,
    )
    heard = word("busy", EIGHT)
    owner_busy.busied(book.home, (book.shop.checkout,), heard, book.bind)
    mini.shop.inbox.inbox_runs = False
    tailnet.awake = True
    asyncio.run(looked(peers))
    assert busy.read(mini.home) == heard
    assert mini.states() == ["open", "open", "open"]
    assert mini.withdrawn() == []
    mini.shop.inbox.inbox_runs = True
    peers.reload()[name].tried = float("-inf")
    asyncio.run(looked(peers))
    assert mini.withdrawn() == [BUSY_LINE]
    assert mini.states() == ["withdrawn", "withdrawn", "withdrawn"]
    assert mini.picks() == ["A", "Yes"]


def test_criterion_2_the_mini_takes_the_same_busy_again_when_it_joined_the_macbook(
    mini: Mac,
) -> None:
    heard = word("busy", EIGHT)
    macbook = Desk()
    macbook.awake = True
    macbook.word = heard
    seen = joined_to(mini, macbook)
    mini.shop.inbox.inbox_runs = False
    seen.look()
    assert busy.read(mini.home) == heard
    assert mini.states() == ["open", "open", "open"]
    assert mini.withdrawn() == []
    mini.shop.inbox.inbox_runs = True
    seen.look()
    assert mini.withdrawn() == [BUSY_LINE]
    assert mini.states() == ["withdrawn", "withdrawn", "withdrawn"]
    assert mini.picks() == ["A", "Yes"]
    assert macbook.sent == [heard]


def test_back_said_on_the_joined_machine_reaches_this_one_and_brings_its_tasks_back(
    tmp_path: Path,
) -> None:
    mac = mac_of(tmp_path / "home", tmp_path / "shop")
    seen = joined_to(mac, Desk())
    seen.desk.awake = True
    owner_busy.busied(mac.home, (mac.shop.checkout,), word("busy", EIGHT), mac.bind)
    assert mac.alone()
    back = word("back", NOON, "mini")
    seen.desk.word = back
    seen.look()
    assert busy.read(mac.home) == back
    assert not mac.alone()
    assert seen.desk.sent == []


def test_a_joined_machine_with_no_address_for_the_word_is_still_looked_at(
    tmp_path: Path,
) -> None:
    mac = mac_of(tmp_path / "home", tmp_path / "shop")
    seen = joined_to(mac, Desk(knows_words=False))
    seen.desk.awake = True
    busy.said(mac.home, word("busy", EIGHT))
    seen.look()
    peer = seen.peers.known[PEER]
    assert peer.seen.reachable and peer.seen.said == ""
    assert seen.desk.sent == []
    assert busy.read(mac.home) == word("busy", EIGHT)


class ThroughTheDoor(httpx.AsyncBaseTransport):
    """The tailnet between the MacBook and the mini's door: nothing while the mini sleeps; then
    each request with the owner's Tailscale login, as `tailscale serve` adds it."""

    def __init__(self, door: Board) -> None:
        self.awake = False
        self.app = httpx.ASGITransport(app=door.client.app, client=("127.0.0.1", 50000))

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        if not self.awake:
            raise httpx.ConnectError("the mini sleeps", request=request)
        request.headers["Tailscale-User-Login"] = "owner"
        return await self.app.handle_async_request(request)


async def at_door(host: str, port: int) -> str:
    return DOOR


@pytest.mark.usefixtures("asked_as_before")
def test_criterion_9_the_mini_wakes_at_nine_and_takes_the_busy_the_macbook_heard_at_eight(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    door = board_of(tmp_path / "mini", monkeypatch, door=True)
    monkeypatch.setattr(clock, "now", lambda: NINE)
    mini = mac_of(door.home, door.checkout)
    served(mini, monkeypatch)
    book = mac_of(tmp_path / "macbook-home", tmp_path / "macbook")
    name = machine.machine_name()
    table.change(book.home, name, 4998)
    tailnet = ThroughTheDoor(door)
    peers = registry.Registry(
        home=book.home,
        own="macbook",
        address=at_door,
        transport=tailnet,
        take=book.take,
    )
    heard = word("busy", EIGHT)
    owner_busy.busied(book.home, (book.shop.checkout,), heard, book.bind)
    asyncio.run(looked(peers))
    assert busy.read(mini.home) is None
    assert not mini.alone()
    tailnet.awake = True
    peers.reload()[name].tried = float("-inf")
    asyncio.run(looked(peers))
    assert busy.read(mini.home) == heard
    assert mini.alone()
    assert mini.withdrawn() == [BUSY_LINE]
    assert mini.shop.read().task.owner_review == EIGHT
    page = door.client.get(f"{door.base}/")
    assert page.status_code == HTTPStatus.OK
    assert "You are busy since 08:00." in page.text
