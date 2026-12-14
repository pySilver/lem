"""The scan's findings get one review of their own in the Inbox project of Lem's home folder
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, criterion 1; tasks 2 and 3).

Joe has Lem and the repositories shop and blog. One scan finds a cause in each, and files one
proposal in each, which the judge of each repository passes. `lem scan review` chooses both, by
their labels `NAME in REPOSITORY`, and `lem scan tell` with the agent's page sends them as one
review, in the one thread `proposals-scan-review`, with the run's told file: no run sends a
message of its own. The next scan, whose choice is the same, sends nothing. The verbs run as the
stage runs them (`unit.scan.world.Mac`), on the fake Inbox.

The Inbox project is the folder the Inbox is bound to, which the fake does not hold, so the second
case reads the two bindings themselves: the Inbox of `lem scan review` and `lem scan tell`
(`cli/scan/bound.inbox`), whose `send` gives its checkout as `project_path`, and the call of the
Inbox that the board server's home look builds (`addons/inbox/home_picks.taken`), whose
`read_thread` gives its `cwd` as `project_path`. Each binding runs from shop's folder, so a binding
to the folder the command runs in, or to a repository of the list, files the review under shop,
and the case fails.
"""

import datetime as dt
import json
from typing import TYPE_CHECKING

import httpx
import msgspec

from fakes import inbox as inbox_wire
from lem.adapters.plannotator_inbox import InboxCalls
from lem.addons.inbox import home_picks
from lem.addons.inbox.messages import Door
from lem.addons.proposals import review_sent, verdicting, verdicts
from lem.cli.scan import bound
from lem.ports.plannotator_inbox import Message, Sent
from lem.store import places
from unit.scan.world import NEXT, SCAN, SECOND, Mac, finding, run_of

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.addons.scan import home_due, telling

# The name the scan's first proposal of the day gets in each repository.
NAME = "scan of 2026-12-08 #1"
# The home review's thread in the Inbox project of Lem's home folder.
THREAD = "proposals-scan-review"
# The moment of the scan's task sessions, before the scan.
AT = dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC)
OPEN = Door(running=True, url="http://127.0.0.1:19080")


def came_back(mac: Mac, checkout: Path, cause: str) -> dict[str, object]:
    """A finding of `cause`, owned by `checkout` and seen in two of its tasks, so the scan
    files its proposal there."""
    first = mac.session(checkout, "gift-note", AT, f"{checkout.name}-gift")
    second = mac.session(checkout, "export-order", AT, f"{checkout.name}-export")
    return finding(checkout, [(checkout, first), (checkout, second)], cause)


def passed(checkout: Path, name: str) -> None:
    """The judge of `checkout` passes its proposal `name`."""
    given = verdicts.VerdictGiven(
        proposal=name, passed="checks", harm=4, why=f"{name} costs a run"
    )
    verdicts_given = verdicts.VerdictsGiven(verdicts=(given,))
    verdicting.judged(places.state_of(checkout), verdicts_given, SCAN.date())


def page_of(mac: Mac, reviewed: home_due.Reviewed) -> str:
    """The agent's explainer page of the chosen review, which names each finding by its
    label; its path."""
    labels = "".join(f"<li>{one.label}</li>" for one in reviewed.findings)
    path = mac.root / "page-1.html"
    path.write_text(f"<html><body><ul>{labels}</ul></body></html>", "utf-8")
    return str(path)


def scanned(mac: Mac) -> tuple[Path, Path, telling.Telling]:
    """Joe's scan: a cause in shop and one in blog, each filed and passed, then `lem scan
    review` and `lem scan tell` with the page; shop, blog and what the tell did."""
    shop = mac.checkout("shop")
    blog = mac.checkout("blog")
    in_shop = came_back(mac, shop, "the checks ran from the main checkout")
    in_blog = came_back(mac, blog, "the docs build skipped the plans")
    mac.begin(SCAN)
    mac.end(run_of(in_shop, in_blog), SCAN)
    passed(shop, NAME)
    passed(blog, NAME)
    reviewed = mac.review(SECOND)
    assert reviewed.due == "review", reviewed
    return shop, blog, mac.tell(SECOND, page_of(mac, reviewed))


def test_two_repositories_findings_go_as_one_review_and_the_same_choice_sends_nothing(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)

    shop, blog, told = scanned(mac)

    assert told.went == "review"
    assert set(told.asked) == {f"{NAME} in shop", f"{NAME} in blog"}
    ((sent, message),) = mac.inbox.messages
    assert message.thread == THREAD
    assert len(sent.questions) == 2
    (run,) = told.sent
    assert run.path in message.attachments
    entry = review_sent.read(mac.home).of(1)
    assert entry.state == "sent"
    assert {one.pair for one in entry.findings} == {
        (str(shop), NAME),
        (str(blog), NAME),
    }
    for checkout in (shop, blog):
        assert not review_sent.path_of(places.state_of(checkout)).exists()
    sends = len(mac.inbox.sends)
    # The next day's scan finds nothing new: its choice is the review Joe has.
    mac.begin(NEXT)
    mac.end(run_of(), NEXT)

    again = mac.review(NEXT)
    quiet = mac.tell(NEXT)

    assert (again.due, quiet.went) == ("nothing", "nothing")
    assert len(mac.inbox.sends) == sends


def test_the_scan_s_inbox_and_the_board_s_home_look_bind_lem_s_home_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mac = Mac(tmp_path)
    shop, _, told = scanned(mac)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(mac.home.parent))
    monkeypatch.chdir(shop)
    given: list[dict[str, object]] = []

    def called(_: InboxCalls, action: str, said: dict[str, object]) -> str:
        given.append({"action": action, **said})
        receipt = Sent(
            message_id="msg_9",
            thread_id="msg_1",
            new_thread=False,
            url="http://localhost:4600/t/msg_1",
            questions=(),
            replayed=False,
        )
        return msgspec.json.encode(receipt).decode()

    monkeypatch.setattr(InboxCalls, "called", called)
    # The folder each call of the home look names, as `project_path` and as its working folder.
    asked: list[tuple[str, str]] = []

    def answered(request: httpx.Request) -> httpx.Response:
        call = json.loads(request.content)["params"]
        named = call["arguments"]
        asked.append(
            (named["project_path"], call["_meta"]["ai.plannotator/working-folder"])
        )
        thread = mac.inbox.thread(str(named["thread_id"]))
        result = {"thread": msgspec.to_builtins(thread)}
        reply = {"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": result}}
        return httpx.Response(200, json=reply)

    monkeypatch.setattr(home_picks.door, "status", lambda: OPEN)
    transport = httpx.MockTransport(inbox_wire.answering(answered))

    bound.inbox().send(Message(thread=THREAD, body="The scan's review"))
    home_picks.taken(mac.home, SECOND.date(), transport)

    assert told.went == "review"
    assert [(one["action"], one["project_path"]) for one in given] == [
        ("send_message", str(mac.home))
    ]
    assert asked, "the home look read no thread"
    assert set(asked) == {(str(mac.home), str(mac.home))}
