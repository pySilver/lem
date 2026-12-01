"""A card and a merge review in the owner's Inbox: the question each sends, his pick on a card
that ends the card, and the withdrawal after an answer at the Mac."""

import json
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from fakes import records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import (
    card_answers,
    cards,
    client,
    note,
    payload,
    prepare,
    rules,
    source,
)
from lem.addons.inbox.asked import Asked, Picked
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Author, Door, Message, Read, Sent, Thread
from lem.addons.inbox.records import Entry, Look, Record, Wait
from lem.app.asking import ends, keys, receipts, saved
from lem.app.asking.shape import Card, Option, Prompt
from lem.app.sessions.here import Here
from lem.cli.ask import answer as printed
from lem.kernel import clock
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import Row, Session
from lem.records.questions import Answer
from lem.store import guard, places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.landing.record import Landing

OPEN = Door(
    running=True, url="http://127.0.0.1:19080", tailnet_url="https://phone.test.invalid"
)
NOW = clock.now()
LATER = NOW + rules.HOLD
PAGE = "p-store"
SLUG = "shop"
STORE = Card(
    page=PAGE,
    session="agterm-1",
    prompts=(
        Prompt(
            id="answer",
            prompt="Where should sessions live?",
            mode="single",
            options=(
                Option(
                    id="redis",
                    label="Redis",
                    subtitle="already runs the job queue",
                    recommended=True,
                ),
                Option(id="pg", label="Postgres"),
            ),
            context="Sessions live in memory, so a deploy logs everyone out.",
        ),
    ),
)


def here_of(tmp_path: Path) -> Here:
    """A workspace whose task `shop` builds, with no card yet."""
    state = tmp_path / ".lem" / "state"
    guard.writable(state)
    git = ModelGit(checkout=tmp_path)
    tasks.create(state, records.record(SLUG, status="building"))
    return Here(
        where=places.Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )


def card_row(page: str = PAGE) -> Row:
    """The row of Waits for you of the card `page`."""
    return Row(
        kind="card",
        key=f"card:{SLUG}:card:{page}",
        task=SLUG,
        since=NOW,
        card=f"card:{page}",
        prompt="Where should sessions live?",
    )


def card_facts(here: Here, row: Row) -> source.RowFacts:
    """The card's row beside its task, as the Inbox's look reads it."""
    found = source.RowFacts(
        row=row,
        look=TaskLook(
            record=tasks.read(here.where.state, SLUG),
            session=Session(live=True, since=NOW),
        ),
        claude="first",
        now=LATER,
    )
    return cards.attached(here, (found,))[0]


def reply(*answers: Asked, message: str = "msg_card") -> Read:
    """The thread of the card's question, with his reply."""
    agent = Message(id=message, author=Author(kind="agent"), questions=answers)
    person = Message(id="reply_1", author=Author(kind="person"))
    return Read(thread=Thread(messages=(agent, person)))


def sent_answer(picked: Picked) -> Asked:
    """His answer to the card's question, sent in his reply."""
    return Asked(key="q-1", answer=picked, sent_reply_id="reply_1")


def test_a_card_of_one_question_goes_as_one_question_in_the_pages_words(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    folder = here.folder(SLUG)
    saved.keep(folder, STORE, b"<html></html>")
    found = card_facts(here, card_row())
    assert found.card == STORE
    wait = source.wait_of(found)
    assert wait is not None
    assert (wait.asks, wait.session) == (True, "first")
    drafted = payload.message(wait, found, "/repo", "https://board", payload.Material())
    assert drafted.payload is not None
    words = drafted.payload.body
    for line in (
        ":::question\nWhere should sessions live?",
        "Sessions live in memory, so a deploy logs everyone out.",
        "- [ ] Redis — already runs the job queue",
        "- [ ] Postgres",
        "Recommended: Redis",
    ):
        assert line in words
    many = msgspec.structs.replace(STORE, page="p-two", prompts=STORE.prompts * 2)
    saved.keep(folder, many, b"<html>two</html>")
    two = card_facts(here, card_row("p-two"))
    asked = source.wait_of(two)
    assert asked is not None
    assert (asked.asks, asked.session) == (False, None)
    assert note.note(two) == cards.SESSION
    tune = msgspec.structs.replace(
        STORE.prompts[0], mode="tune", options=(), context=None
    )
    assert not cards.askable(msgspec.structs.replace(STORE, prompts=(tune,)))
    words_only = msgspec.structs.replace(STORE.prompts[0], mode="text", options=())
    text = cards.question(msgspec.structs.replace(STORE, prompts=(words_only,)))
    assert text.startswith(":::question-text\nWhere should sessions live?")
    assert "Recommended" not in text


def test_his_pick_in_the_inbox_ends_the_card_with_its_note_and_says_so(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    folder = here.folder(SLUG)
    saved.keep(folder, STORE, b"<html></html>")
    wait = Wait(
        key=card_row().key,
        task=SLUG,
        kind="card",
        since=NOW,
        asks=True,
        session="first",
    )
    entry = Entry(wait=wait, key="k", sent=Sent(message_id="msg_card"))
    for words in (Picked(other="Why not both?"), Picked(skipped=True)):
        card_answers.take(here, entry, reply(sent_answer(words)))
        held = saved.question(folder, PAGE)
        assert held is not None
        assert held.answer is None
    card_answers.take(
        here, entry, reply(Asked(key="q-1", answer=Picked(selected=("Redis",))))
    )
    held = saved.question(folder, PAGE)
    assert held is not None
    assert held.answer is None
    picked = Picked(selected=("Postgres",), note="one less service")
    card_answers.take(here, entry, reply(sent_answer(picked)))
    asked = saved.question(folder, PAGE)
    assert asked is not None
    given = asked.answer
    assert given is not None
    assert (given.option, given.label, given.note) == (
        "answered",
        "Postgres",
        "one less service",
    )
    assert (given.source, given.inbox) == ("board", True)
    wire = receipts.read(keys.copies(folder, PAGE), given.at)
    assert wire["answers"] == {
        "answer": {
            "selected": ["pg"],
            "labels": ["Postgres"],
            "text": "one less service",
        }
    }
    shown = printed.on_record(folder, PAGE, given)
    assert shown["from"] == "inbox"
    assert str(shown["said"]).startswith("Postgres was recorded in the Inbox at ")
    record = tasks.read(here.where.state, SLUG)
    last = record.journal[-1]
    assert (getattr(last, "act", None), getattr(last, "via", "?")) == (
        "card.answered",
        None,
    )
    card_answers.take(here, entry, reply(sent_answer(Picked(selected=("Redis",)))))
    kept = saved.question(folder, PAGE)
    assert kept is not None
    assert kept.answer == given


def test_a_card_answered_at_the_mac_first_keeps_that_answer(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    folder = here.folder(SLUG)
    saved.keep(folder, STORE, b"<html></html>")
    asked = saved.question(folder, PAGE)
    assert asked is not None
    at_mac = Answer(
        option="answered", label="Redis", source="session", at=ends.time_of_answer()
    )
    ends.finish(folder, asked, at_mac, {"status": "answered", "answers": {}})
    wait = Wait(
        key=card_row().key,
        task=SLUG,
        kind="card",
        since=NOW,
        asks=True,
        session="first",
    )
    entry = Entry(wait=wait, key="k", sent=Sent(message_id="msg_card"))
    card_answers.take(here, entry, reply(sent_answer(Picked(selected=("Postgres",)))))
    kept = saved.question(folder, PAGE)
    assert kept is not None
    assert kept.answer is not None
    assert (kept.answer.label, kept.answer.inbox) == ("Redis", False)


def test_the_look_reads_the_cards_thread_and_takes_his_pick(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    saved.keep(here.folder(SLUG), STORE, b"<html></html>")
    wait = Wait(
        key=card_row().key,
        task=SLUG,
        kind="card",
        since=NOW,
        asks=True,
        session="first",
    )
    entry = Entry(wait=wait, key="k", sent=Sent(message_id="msg_card"))
    thread = msgspec.to_builtins(
        reply(sent_answer(Picked(selected=("Redis",), note="keep it simple")))
    )
    reads: list[dict[str, object]] = []

    def request(sent: httpx.Request) -> httpx.Response:
        call = json.loads(sent.content)["params"]
        assert call["name"] == "read_thread"
        reads.append(call["arguments"])
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": thread}},
        )

    with httpx.Client(transport=httpx.MockTransport(request)) as http:
        delivery = Delivery(
            state=here.where.state,
            now=LATER,
            service=client.Inbox(opened=OPEN, cwd=tmp_path, http=http),
            wake=lambda task: pytest.fail("His pick on a card wakes no session"),
            prepare=lambda wait: pytest.fail("Nothing new is sent"),
            take=lambda one, found: card_answers.take(here, one, found),
            saved=Record(entries=(entry,)),
        )
        done = delivery.run(Look(now=LATER, door=OPEN, waits=(wait,)), {})
    assert done.problem is None
    assert reads == [
        {"message_id": "msg_card", "format": "full", "project_path": str(tmp_path)}
    ]
    asked = saved.question(here.folder(SLUG), PAGE)
    assert asked is not None
    assert asked.answer is not None
    assert (asked.answer.label, asked.answer.note) == ("Redis", "keep it simple")


def test_an_answer_at_the_mac_withdraws_the_cards_and_the_merges_question(
    tmp_path: Path,
) -> None:
    card = Wait(
        key=card_row().key,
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
        if call["name"] == "read_thread":
            return httpx.Response(
                200,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "result": {"structuredContent": msgspec.to_builtins(reply())},
                },
            )
        withdrawn.append(call["arguments"])
        receipt = {"message_id": "gone", "url": "/thread/1"}
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": receipt}},
        )

    guard.writable(tmp_path)
    with httpx.Client(transport=httpx.MockTransport(request)) as http:
        delivery = Delivery(
            state=tmp_path,
            now=LATER,
            service=client.Inbox(opened=OPEN, cwd=tmp_path, http=http),
            wake=lambda task: True,
            prepare=lambda wait: pytest.fail("Nothing new is sent"),
            take=lambda one, found: None,
            saved=Record(entries=entries),
        )
        done = delivery.run(Look(now=LATER, door=OPEN, waits=()), {})
    assert not done.entries
    assert [one["supersedes"] for one in withdrawn] == [["msg_card"], ["msg_merge"]]
    assert all(one["agent_session"] == "first" for one in withdrawn)


def test_a_merge_question_carries_the_head_of_the_merge_agents_review(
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
    assert head in words
    assert "https://forge.test.invalid/pull/3" in words
    assert "The long part." not in words
    assert "- [ ] Merge" in words and "- [ ] Not now" in words
    (folder / "merge-review-1.md").unlink()
    fallback = prepare.prepare(here, "https://board.test.invalid", (found,), wait)
    assert fallback.payload is not None
    assert (
        "The merge agent calls the owner. This is your merge" in fallback.payload.body
    )


def test_a_cards_page_keeps_its_words_for_the_inbox() -> None:
    from lem.app.asking import form

    spec: dict[str, object] = {
        "title": "Session storage",
        "prompt": "Where should sessions live?",
        "hint": "Pick the one you would run.",
        "context": [
            "Sessions live in memory.",
            {"md": "A deploy logs everyone out."},
            {"chart": {"type": "bar", "values": [1, 2]}},
        ],
        "options": [
            {"id": "redis", "label": "Redis", "subtitle": "runs", "recommended": "why"},
            "Postgres",
        ],
    }
    card = form.metadata(spec, "p", "s")
    (prompt,) = card.prompts
    said = (
        "Pick the one you would run.",
        "Sessions live in memory.",
        "A deploy logs everyone out.",
        form.MORE,
    )
    assert (prompt.context or "").split("\n\n") == list(said)
    assert prompt.options == (
        Option(id="redis", label="Redis", subtitle="runs", recommended=True),
        Option(id="Postgres", label="Postgres"),
    )
    tabs = form.metadata(
        {"context": "Shared.", "questions": [{"prompt": "One?", "body": "Its own."}]},
        "p",
        "s",
    )
    assert tabs.prompts[0].context == "Shared.\n\nIts own."
