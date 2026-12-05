"""The `Plannotator` port's contract (`tests/contract/suites/plannotator.py`) on its adapter.

The pages run the installed `plannotator` (`plannotator_program.py`), and the case acts as the
owner: it posts to the page's own endpoints with httpx and no `Origin` header, as the page's
script does. Every page a case opens ends through its endpoint, or its process is stopped in the
case's teardown. The Inbox that runs is the stand-in program of
`tests/unit/plannotator/stand_in.py`, which prints the receipts of Plannotator 0.29.17 and writes
each call it got, and, for a send from a shell that names a session and for the same send from
Lem's server, an Inbox of the installed program in the case's own data folder, which the case
stops; no case sends to the owner's Inbox
(the plan's decision 6). The calls with no
Inbox run on the stand-in whose status says `stopped`, and on the installed program with an
empty data folder, where no Inbox ever started.
"""

import json
import re
import time
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from contract.plannotator_program import Program
from contract.suites.plannotator import (
    CRITERIA,
    END_WAIT,
    Body,
    InboxContract,
    NoInboxContract,
    PagesContract,
    SessionInboxContract,
)
from lem.addons.inbox import client
from lem.addons.inbox.asks_port import ServerInbox
from lem.addons.inbox.messages import Door
from lem.ports.faults import Unanswered
from lem.ports.plannotator import PageFile
from lem.ports.plannotator_inbox import Message
from unit.plannotator.stand_in import StandIn, status_of
from unit.plannotator.test_records import CARD, SENT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.adapters.plannotator import PlannotatorCli
    from lem.ports.plannotator import Page

STATUS = ["inbox", "status", "--json"]
# The longest a post to a page may take, in seconds (an unmeasured estimate).
POST_WAIT = 10


def posted(page: Page, endpoint: str, body: Body | None) -> None:
    """The owner's act: a post to the page's own endpoint, which the page takes."""
    answer = httpx.post(f"{page.url}{endpoint}", json=body, timeout=POST_WAIT)
    assert answer.status_code == httpx.codes.OK, answer.text
    assert answer.json()["ok"] is True


class TestThePagesOfTheInstalledProgram(PagesContract):
    @pytest.fixture(autouse=True)
    def program(self, tmp_path: Path) -> Iterator[None]:
        self.installed = Program(tmp_path / "plannotator")
        yield
        self.installed.close()

    def plannotator(self, folder: Path) -> PlannotatorCli:
        return self.installed.adapter()

    def post(self, page: Page, endpoint: str, body: Body | None) -> None:
        posted(page, endpoint, body)


class TestAnInboxThatRunsOnTheStandIn(InboxContract):
    def inbox(self, folder: Path) -> PlannotatorCli:
        self.stand_in = StandIn(folder / "stand-in")
        plays = {"inbox call": SENT, "card create": CARD}
        self.stand_in.play(
            {
                "inbox status": {"out": status_of("running")},
                **{key: {"out": out} for key, out in plays.items()},
            }
        )
        return self.stand_in.adapter()

    def delivered(self) -> list[Body]:
        sends = [
            call
            for call in self.stand_in.calls()
            if call["args"] == ["inbox", "call", "send_message", "-"]
        ]
        return [json.loads(str(call["given"])) for call in sends]


class TestASendFromASessionToAnInboxOfTheInstalledProgram(SessionInboxContract):
    """The claim the interview left untested: a send through `plannotator inbox call
    send_message -` from a shell that names a session, with no `--session`, is filed under that
    session (`read_thread`), in an Inbox of the case's own data folder."""

    @pytest.fixture(autouse=True)
    def program(self, tmp_path: Path) -> Iterator[None]:
        self.installed = Program(tmp_path / "plannotator")
        yield
        self.installed.close()

    def inbox(self, folder: Path, session: str) -> PlannotatorCli:
        return self.installed.inbox(session)


class TestNoInboxOnTheStandIn(NoInboxContract):
    def stopped(self, folder: Path) -> PlannotatorCli:
        self.stand_in = StandIn(folder / "stand-in")
        plays = {"inbox call": SENT, "card create": CARD}
        self.stand_in.play(
            {
                "inbox status": {"out": status_of("stopped"), "code": 1},
                **{key: {"out": out} for key, out in plays.items()},
            }
        )
        return self.stand_in.adapter()

    def reached(self) -> list[str]:
        args = [call["args"] for call in self.stand_in.calls()]
        return [json.dumps(one) for one in args if one != STATUS]


class TestNoInboxOnTheInstalledProgram(NoInboxContract):
    @pytest.fixture(autouse=True)
    def program(self, tmp_path: Path) -> Iterator[None]:
        self.installed = Program(tmp_path / "plannotator")
        self.installed.wrap()
        yield
        self.installed.close()

    def stopped(self, folder: Path) -> PlannotatorCli:
        return self.installed.adapter()

    def reached(self) -> list[str]:
        return [" ".join(one) for one in self.installed.calls() if one != STATUS]


@pytest.fixture
def installed(tmp_path: Path) -> Iterator[Program]:
    """The installed program in the case's folder; every page it opened stops at the end."""
    program = Program(tmp_path / "plannotator")
    yield program
    program.close()


def test_a_release_that_renames_decision_fails_loudly_and_names_it(
    installed: Program, tmp_path: Path
) -> None:
    # A release of Plannotator that prints `"outcome"` in place of `"decision"` (criterion 7):
    # the wrapper renames the key in what the installed program prints at a page's end.
    installed.wrap('"decision":', '"outcome":')
    port = installed.adapter()
    where = PageFile(folder=str(tmp_path / "task" / "pages"), name="criteria")
    page = port.annotate(where, CRITERIA, tailscale=False)
    posted(page, "/api/approve", {})
    with pytest.raises(Unanswered) as raised:
        port.annotated(page, END_WAIT)
    said = str(raised.value)
    assert "`decision`" in said
    assert f"plannotator annotate {page.document} --gate --json" in said


@pytest.mark.parametrize("shell", [{}, {"PLANNOTATOR_URL_HOST": "elsewhere.localhost"}])
def test_a_page_is_at_127_0_0_1_whatever_host_the_owner_s_settings_name(
    installed: Program, tmp_path: Path, shell: dict[str, str]
) -> None:
    # The owner's `~/.plannotator/config.json` names `plannotator.localhost`, a host the agterm
    # overlay refuses on plain http (2026-12-05): the page is at 127.0.0.1 all the same, it
    # answers there, and his settings stay as they were. Plannotator reads `config.json` in its
    # data folder, the case's own here (`getConfigDir`).
    settings = installed.data / "config.json"
    settings.write_text('{\n  "urlHost": "plannotator.localhost"\n}\n')
    before = settings.read_bytes()
    where = PageFile(folder=str(tmp_path / "task" / "pages"), name="criteria")
    page = installed.adapter(**shell).annotate(where, CRITERIA, tailscale=False)
    assert re.fullmatch(r"http://127\.0\.0\.1:\d+", page.url), page.url
    with httpx.Client(trust_env=False, timeout=POST_WAIT) as http:
        answer = http.get(page.url)
    assert answer.status_code == httpx.codes.OK, answer.text
    assert settings.read_bytes() == before


def test_the_same_ask_from_a_session_and_from_lems_server_is_one_message(
    installed: Program,
) -> None:
    """A second send of an ask with its idempotency key returns the first message also when
    the other sender sent it (the plan's "Who sends", checked by task 6): the session's send
    through the program, then the server's own call of the Inbox with no session, is one
    message; the server first and the session after is one message too. An Inbox of the case's
    own data folder, which the case stops."""
    session = installed.inbox("sess-1")
    status = session.status()
    thread = "export-notes-in-order"
    message = Message(
        thread=thread,
        body="# The export form\n\n:::question-text\nWhich name does the file take?\n:::\n",
        subject="The export form",
        idempotency_key=f"lem-{thread}-q1-20261204T120000Z",
    )
    first = session.send(message)
    later = msgspec.structs.replace(
        message,
        body="# The empty cell\n\n:::question-text\nWhat stands in an empty cell?\n:::\n",
        idempotency_key=f"lem-{thread}-q2-20261204T120100Z",
    )
    with httpx.Client(trust_env=False, timeout=POST_WAIT) as http:
        service = client.Inbox(
            opened=Door(running=True, url=status.url),
            cwd=installed.checkout,
            http=http,
            until=time.monotonic() + POST_WAIT,
        )
        server = ServerInbox(service=service, pages=session)
        again = server.send(message)
        by_server = server.send(later)
        by_session = session.send(later)
        read = server.thread(first.thread_id)
    assert (again.replayed, again.message_id) == (True, first.message_id)
    assert (by_session.replayed, by_session.message_id) == (True, by_server.message_id)
    assert [one.id for one in read.messages] == [first.message_id, by_server.message_id]
    assert [one.author.session for one in read.messages] == ["sess-1", None]
