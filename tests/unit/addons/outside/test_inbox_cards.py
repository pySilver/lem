"""A card and a merge review in the owner's Inbox: the question each sends, the note of a card
whose words would not stay one question, and the withdrawal after an answer at the Mac."""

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
from lem.addons.inbox import cards, client, note, payload, prepare, rules, source
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door, Sent
from lem.addons.inbox.records import Entry, Look, Record, Wait
from lem.app.asking import saved
from lem.app.asking.shape import Card, Option, Prompt
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import Row, Session
from lem.store import guard, places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.landing.record import Landing

OPEN = Door(
    running=True, url="http://127.0.0.1:19080", tailnet_url="https://phone.test.invalid"
)
NOW = clock.now()
LATER = NOW + rules.HOLD
# The task's live session is the one that asked.
LIVE = {"shop": "first"}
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


def test_a_merge_question_of_a_task_that_took_an_option_by_time_attaches_its_document(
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
        ),
        claude="first",
        now=LATER,
    )
    wait = source.wait_of(found)
    assert wait is not None
    drafted = prepare.prepare(here, "https://board.test.invalid", (found,), wait)
    assert drafted.payload is not None
    body = drafted.payload.body
    assert body.startswith(
        "Attached: the merge agent's review, `merge-review-1.md`.\n\n"
        "Attached: the event of decision 1, `event-1.md`.\n\n:::question\n"
    )
    assert document not in body and review not in body
    assert "Lem took the recommended option “A dash”" in body
    root = folder.resolve()
    assert drafted.payload.attachments == (
        str(root / "merge-review-1.md"),
        str(root / "event-1.md"),
    )
    # a document that is not there is named as missing, and the question still goes out
    (folder / "event-1.md").unlink()
    without = prepare.prepare(here, "https://board.test.invalid", (found,), wait)
    assert without.payload is not None
    assert (
        "Missing: the event of decision 1, `event-1.md`, is not in the task's folder"
        in (without.payload.body)
    )
    assert without.payload.attachments == (str(root / "merge-review-1.md"),)


def test_a_reply_that_wakes_the_next_session_counts_as_his_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from lem.addons.inbox import replies
    from lem.app.sessions.waking import Woken
    from lem.hooks import heard

    home = tmp_path / "home"
    home.mkdir()
    here = dataclasses.replace(here_of(tmp_path / "space"), home=home)
    woken = Woken(task=SLUG, session="S2", why="inbox", woke=True, opened=False, say="")
    monkeypatch.setattr(replies, "wake_task", lambda *_words: woken)
    assert replies.wake(here, NOW, SLUG)
    assert (home / heard.NAME).is_file()


def test_a_cards_page_keeps_its_words_for_the_inbox() -> None:
    from lem.app.asking import form, words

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
        words.MORE,
    )
    assert (prompt.context or "").split("\n\n") == list(said)
    assert prompt.options == (
        Option(id="redis", label="Redis", subtitle="runs", recommended=True, why="why"),
        Option(id="Postgres", label="Postgres"),
    )
    tabs = form.metadata(
        {"context": "Shared.", "questions": [{"prompt": "One?", "body": "Its own."}]},
        "p",
        "s",
    )
    assert tabs.prompts[0].context == "Shared.\n\nIts own."


def with_prompt(**changed: object) -> Card:
    """The store card with other fields of its question."""
    shown = msgspec.structs.replace(STORE.prompts[0], **changed)
    return msgspec.structs.replace(STORE, prompts=(shown,))


def test_a_card_whose_words_would_not_stay_one_question_goes_as_a_note() -> None:
    keep = Option(id="keep", label="Keep", subtitle="as it is")
    assert cards.askable(with_prompt(options=(keep, Option(id="k2", label="Keep"))))
    for changed in (
        {"context": "Before\n:::\nAfter"},
        {"context": "Steps:\n- [ ] one\n- [x] two"},
        {"context": "Recommended: Postgres"},
        {"context": "stopped: the export"},
        {"context": "Before: the old words"},
        {"context": "  Why: it is shorter"},
        {"context": "Reversible: no"},
        {"prompt": "Where?\nNow"},
        {"options": (keep, Option(id="e", label="  "))},
        {"options": (Option(id="n", label="Two\nlines"),)},
        {"options": (Option(id="s", label="Keep", subtitle="one\ntwo"),)},
    ):
        assert not cards.askable(with_prompt(**changed))
    both = with_prompt(
        mode="multi",
        options=(
            Option(id="a", label="A", recommended=True),
            Option(id="b", label="B", recommended=True),
        ),
    )
    assert "Recommended" not in cards.question(both)


def test_a_card_whose_rule_of_a_pick_by_time_changed_is_sent_again_with_its_line() -> (
    None
):
    """His settings turned on after the question went: the question is replaced by one that
    says the rule, so the Inbox never keeps a line that is no longer true."""
    old = Wait(
        key=f"card:{SLUG}:card:{PAGE}",
        task=SLUG,
        kind="card",
        since=NOW,
        asks=True,
        session="first",
    )
    line = (
        "With no answer, Lem takes the recommended option after 30 minutes with no "
        "message from the owner."
    )
    now = msgspec.structs.replace(old, takes=line)
    sent = Entry(wait=old, key="k", sent=Sent(message_id="msg_card"))
    steps = rules.decide(Look(now=LATER, door=OPEN, waits=(now,)), (sent,))
    assert steps.withdraw == (sent,)
    assert steps.send == (now,)
    kept = Entry(wait=now, key="k", sent=Sent(message_id="msg_card"))
    assert rules.decide(Look(now=LATER, door=OPEN, waits=(now,)), (kept,)).send == ()
