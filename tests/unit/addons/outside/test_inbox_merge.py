"""A merge review in the owner's Inbox: the question it sends with the merge agent's review
attached, and the event document of each pick by time that its lines name, and the withdrawal
after an answer at the Mac, also of a card's question that the release before put there."""

import dataclasses
import json
import math
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from fakes import inbox, records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import client, prepare, rules, source
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door, Sent
from lem.addons.inbox.records import Entry, Look, Record, Wait
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import MergeBasis, Row, Session
from lem.store import guard, places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.landing.record import Landing

# The explainer page is off in these cases (`branch.explainer = false`): its own are in
# `test_inbox_explainer.py`.
NO_PAGE = MergeBasis(explainer=False)

OPEN = Door(
    running=True, url="http://127.0.0.1:19080", tailnet_url="https://phone.test.invalid"
)
NOW = clock.now()
LATER = NOW + rules.HOLD
# The task's live session is the one that asked.
LIVE = {"shop": "first"}
SLUG = "shop"
# The key of a card's wait as the release before stored it.
OLD_CARD = f"card:{SLUG}:card:p-store"


def here_of(tmp_path: Path) -> Here:
    """A workspace whose task `shop` builds."""
    state = tmp_path / ".lem" / "state"
    guard.writable(state)
    git = ModelGit(checkout=tmp_path)
    tasks.create(state, records.record(SLUG, status="building"))
    return Here(
        where=places.Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )


def test_an_answer_at_the_mac_withdraws_an_old_cards_and_the_merges_question(
    tmp_path: Path,
) -> None:
    card = Wait(
        key=OLD_CARD,
        task=SLUG,
        kind="card",
        since=NOW,
        asks=True,
        session="first",
    )
    merge = Wait(
        key=f"merge:{SLUG}",
        task=SLUG,
        kind="merge",
        since=NOW,
        asks=True,
        session="first",
        tip="b" * 40,
    )
    entries = tuple(
        Entry(wait=wait, key=wait.key, sent=Sent(message_id=f"msg_{wait.kind}"))
        for wait in (card, merge)
    )
    actions = rules.decide(Look(now=LATER, door=OPEN, waits=()), entries)
    assert actions.withdraw == entries
    withdrawn: list[dict[str, object]] = []

    def request(sent: httpx.Request) -> httpx.Response:
        call = json.loads(sent.content)["params"]
        assert call["name"] == "send_message"
        withdrawn.append(call["arguments"])
        receipt = {"message_id": "gone", "url": "/thread/1"}
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": receipt}},
        )

    guard.writable(tmp_path)
    with httpx.Client(transport=httpx.MockTransport(inbox.answering(request))) as http:
        delivery = Delivery(
            state=tmp_path,
            now=LATER,
            service=client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf),
            wake=lambda task: True,
            prepare=lambda wait: pytest.fail("Nothing new is sent"),
            saved=Record(entries=entries),
        )
        done = delivery.run(Look(now=LATER, door=OPEN, waits=()), LIVE)
    assert not done.entries
    assert [one["supersedes"] for one in withdrawn] == [["msg_card"], ["msg_merge"]]
    assert all(one["agent_session"] == "first" for one in withdrawn)


def test_a_merge_question_attaches_the_merge_agents_review_and_names_it_above_the_block(
    tmp_path: Path,
) -> None:
    from lem.records.landing.propose import MergeRead, Proposed
    from lem.records.landing.record import Landing, Pull

    here = here_of(tmp_path)
    folder = here.folder(SLUG)
    tip, base = "b" * 40, "a" * 40
    head = (
        "Verdict: call. This is your merge: the request is careful.\n"
        "Base: safe. The one commit that moved touches no file of this change."
    )
    (folder / "merge-review-1.md").write_text(
        f"{head}\n\n## What was built, and why\n\nThe long part.", encoding="utf-8"
    )
    review = MergeRead(
        tip=tip,
        base=base,
        base_tree=base,
        verdict="call",
        why="This is your merge: the request is careful.",
        review="merge-review-1.md",
        at=NOW,
    )
    landing: Landing = Landing(
        phase="open",
        proposed=Proposed(tip=tip, base=base, at=NOW, green=True, who_acts="owner"),
        reads=(review,),
        pull=Pull(number=3, title="Repair", url="https://forge.test.invalid/pull/3"),
    )
    record = records.record(SLUG, status="open")
    found = source.RowFacts(
        row=Row(kind="merge", key=f"merge:{SLUG}", task=SLUG, since=NOW),
        look=TaskLook(
            record=msgspec.structs.replace(record, landing=landing),
            session=Session(live=True, since=NOW),
            basis=NO_PAGE,
        ),
        claude="first",
        now=LATER,
    )
    wait = source.wait_of(found)
    assert wait is not None
    assert wait.asks
    drafted = prepare.prepare(here, "https://board.test.invalid", (found,), wait)
    assert drafted.payload is not None
    words = drafted.payload.body
    assert words.startswith(
        "Attached: the merge agent's review, `merge-review-1.md`.\n\n:::question\n"
    )
    assert head not in words
    assert drafted.payload.attachments == (str(folder.resolve() / "merge-review-1.md"),)
    assert "https://forge.test.invalid/pull/3" in words
    assert "The merge agent calls the owner. This is your merge" in words
    assert "- [ ] Merge" in words and "- [ ] Not now" in words
    (folder / "merge-review-1.md").unlink()
    fallback = prepare.prepare(here, "https://board.test.invalid", (found,), wait)
    assert fallback.payload is not None
    assert (
        "The merge agent calls the owner. This is your merge" in fallback.payload.body
    )


def test_a_merge_question_of_a_task_that_took_an_option_by_time_attaches_the_event_it_names(
    tmp_path: Path,
) -> None:
    from lem.records.decisions import Taken
    from lem.records.landing.propose import MergeRead, Proposed
    from lem.records.landing.record import Landing, Pull

    here = here_of(tmp_path)
    folder = here.folder(SLUG)
    tip, base = "b" * 40, "a" * 40
    document = "# Lem took “A dash”\n\n## What was asked\n\n1. A step.\n2. Another."
    (folder / "event-1.md").write_text(document, encoding="utf-8")
    review = "Verdict: call. The merge is the owner's: Lem took an option by time."
    (folder / "merge-review-1.md").write_text(review, encoding="utf-8")
    pick = Taken(
        id=1,
        at=NOW,
        what="What should an empty cell show?",
        chose="A dash",
        why="the mean stays true",
        by="lem",
        waited=31,
    )
    read = MergeRead(
        tip=tip,
        base=base,
        base_tree=base,
        verdict="call",
        why="the request is not green",
        review="merge-review-1.md",
        at=NOW,
    )
    landing: Landing = Landing(
        phase="open",
        proposed=Proposed(tip=tip, base=base, at=NOW, green=False, who_acts="owner"),
        reads=(read,),
        pull=Pull(number=3, title="Repair", url="https://forge.test.invalid/pull/3"),
    )
    record = records.record(SLUG, status="open", decisions=(pick,))
    found = source.RowFacts(
        row=Row(kind="merge", key=f"merge:{SLUG}", task=SLUG, since=NOW),
        look=TaskLook(
            record=msgspec.structs.replace(record, landing=landing),
            session=Session(live=True, since=NOW),
            basis=NO_PAGE,
        ),
        claude="first",
        now=LATER,
    )
    wait = source.wait_of(found)
    assert wait is not None
    drafted = prepare.prepare(here, "https://board.test.invalid", (found,), wait)
    assert drafted.payload is not None
    body = drafted.payload.body
    # The pick is one of the reasons the request is not green, in the words of the pull
    # request's text, which tell the owner to read the event's document: the message attaches
    # it with its line, and its text does not stand in the question.
    assert body.startswith(
        "Attached: the merge agent's review, `merge-review-1.md`.\n\n"
        "Attached: the event of decision 1, `event-1.md`.\n\n:::question\n"
    )
    assert "\n- decision 1 was taken without the owner" in body
    assert "the owner reads event-1.md and rules" in body
    assert "What was asked" not in body and "Lem took" not in body
    root = folder.resolve()
    assert drafted.payload.attachments == (
        str(root / "merge-review-1.md"),
        str(root / "event-1.md"),
    )


def test_a_reply_that_wakes_the_next_session_writes_nothing_in_lems_home_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stamp of his last message (`heard`) went with the pick by time: the wake for his
    reply wakes the session and leaves Lem's home folder as it was."""
    from lem.addons.inbox import replies
    from lem.app.sessions.waking import Woken

    home = tmp_path / "home"
    home.mkdir()
    here = dataclasses.replace(here_of(tmp_path / "space"), home=home)
    woken = Woken(task=SLUG, session="S2", why="inbox", woke=True, opened=False, say="")
    monkeypatch.setattr(replies, "wake_task", lambda *_words: woken)
    assert replies.wake(here, NOW, SLUG)
    assert list(home.iterdir()) == []
