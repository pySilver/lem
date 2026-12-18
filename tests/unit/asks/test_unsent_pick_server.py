"""The board server's withdrawal of a question that holds the owner's unsent pick (criteria 1
and 3, and the question of criterion 6 that his pick keeps).

Plannotator 0.29.42 refuses a plain `supersedes` of a question the owner picked and did not send,
and names the id that replaces it on purpose, `MESSAGE/KEY@N`. When the question's wait has
ended (the task merged, or its merge waits at a new commit), the server replaces it on purpose,
and a new question for the same wait goes out. When its wait still stands (only its session
changed, or its pull request now conflicts at the same commit), the question stays with his pick,
the server tries it no more, and a conflict's note goes once under it.

Each case is a look of the server's delivery (`addons/inbox/delivery.py`) at the fake Plannotator
(`fakes/plannotator.py`), which the server's client reaches through `fakes/inbox.served`; the
question went to the task's thread before the first look, and the owner picked on it there.
"""

import math
from datetime import timedelta
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest
from msgspec.structs import replace

from fakes import inbox as inbox_wire
from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT
from lem.addons.inbox import client, store
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door, Payload, Sent
from lem.addons.inbox.records import Entry, Record, Wait
from lem.addons.inbox.records import Look as InboxLook
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import guard

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Sent as InboxSent

OPEN = Door(running=True, url="http://127.0.0.1:19080")
LATER = MOMENT + timedelta(minutes=5)
# The Claude Code ids of the session that asked the merge question, and of a newer one.
ASKED = "c-asked"
NEWER = "c-newer"
MERGE = ThreadAnswer(selected=("Merge",))
# The tasks of criteria 1, 3 and 6.
MERGED = "keep-reasons-through-compaction"
TASK_A = "export-notes-in-order"
TASK_C = "gift-note"
# The words of the note a conflict makes, which the server's `prepare` gives.
CONFLICT = "The pull request now conflicts with its base."


def merge_wait(slug: str, tip: str) -> Wait:
    """The merge question of `slug` at the commit `tip`, asked by the session `ASKED`."""
    return Wait(
        key=f"merge:{slug}",
        task=slug,
        kind="merge",
        since=MOMENT,
        asks=True,
        session=ASKED,
        tip=tip,
        review_digest=f"review-{tip}",
    )


def key_of(wait: Wait) -> str:
    """The idempotency key of the message of `wait`."""
    made = "question" if wait.asks else "note"
    return f"lem-{wait.task}-{wait.kind}-{wait.tip}-{made}"


def prepared(wait: Wait) -> Entry:
    """The server's message of `wait`: a merge question in the task's thread, or, for a wait
    that asks nothing, the note of a conflict."""
    body = (
        f":::question\nMerge {wait.task} at {wait.tip}?\n\n- Merge\n- Hold\n:::"
        if wait.asks
        else CONFLICT
    )
    key = key_of(wait)
    payload = Payload(body=body, idempotency_key=key, thread=wait.task)
    return Entry(wait=wait, key=key, payload=payload)


def asked_and_picked(fake: FakePlannotator, wait: Wait) -> tuple[Entry, str]:
    """The merge question of `wait` in the task's thread, and the owner's pick "Merge" on it,
    not sent: the server's entry of it, and the question's `MESSAGE/KEY`."""
    entry = prepared(wait)
    assert entry.payload is not None
    sent: InboxSent = fake.send(
        Message(
            thread=wait.task,
            body=entry.payload.body,
            idempotency_key=entry.key,
        )
    )
    question = f"{sent.message_id}/{sent.questions[0].key}"
    fake.owner_picks(question, MERGE)
    receipt = Sent(message_id=sent.message_id, thread_id=sent.thread_id, url=sent.url)
    return replace(entry, payload=None, sent=receipt), question


def state_of(tmp_path: Path, entries: tuple[Entry, ...]) -> Path:
    """The workspace's state folder with the server's Inbox record of `entries`."""
    state = tmp_path / "state"
    guard.writable(state)
    store.write(state, Record(), Record(door=OPEN, entries=entries), MOMENT)
    return state


def looked(
    tmp_path: Path, state: Path, fake: FakePlannotator, look: InboxLook
) -> Record:
    """One look of the server's delivery at the record of `state`, its Inbox the fake."""
    transport = httpx.MockTransport(inbox_wire.served(fake))
    with httpx.Client(transport=transport) as http:
        service = client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf)
        delivery = Delivery(
            state=state,
            now=look.now,
            service=service,
            wake=lambda task: pytest.fail(f"the look woke {task}"),
            prepare=prepared,
            saved=store.read(state),
        )
        return delivery.run(look, {})


def messages_in(fake: FakePlannotator, thread_id: str) -> list[Message]:
    """The messages the Inbox took in the thread `thread_id`, in their order."""
    return [one for sent, one in fake.messages if sent.thread_id == thread_id]


def test_criterion_1_a_merged_tasks_question_with_his_unsent_merge_is_replaced_on_purpose(
    tmp_path: Path,
) -> None:
    fake = FakePlannotator()
    entry, question = asked_and_picked(fake, merge_wait(MERGED, "c7c24ca"))
    state = state_of(tmp_path, (entry,))
    merged = InboxLook(now=LATER, door=OPEN, waits=())

    looked(tmp_path, state, fake, merged)
    sends = len(fake.sends)
    for _ in range(2):
        looked(tmp_path, state, fake, merged)

    assert fake.states[question] == "superseded"
    last = fake.messages[-1][1]
    assert last.supersedes == (f"{question}@1",)
    assert len(fake.sends) == sends
    assert store.read(state).entries == ()


def test_criterion_3_the_merge_question_at_the_new_commit_goes_once_the_old_one_is_replaced(
    tmp_path: Path,
) -> None:
    fake = FakePlannotator()
    old = merge_wait(TASK_A, "c7c24ca")
    entry, question = asked_and_picked(fake, old)
    state = state_of(tmp_path, (entry,))
    new = merge_wait(TASK_A, "b5226e9")

    looked(tmp_path, state, fake, InboxLook(now=LATER, door=OPEN, waits=(new,)))

    assert fake.states[question] == "superseded"
    went = [sent for sent, one in fake.messages if one.idempotency_key == key_of(new)]
    assert len(went) == 1
    assert fake.states[f"{went[0].message_id}/q-1"] == "open"
    (kept,) = store.read(state).entries
    assert kept.wait == new
    assert kept.sent is not None
    assert kept.sent.message_id == went[0].message_id


@pytest.mark.parametrize(
    ("moved", "notes"),
    [
        ({"asks": False, "session": None, "review_digest": None}, (CONFLICT,)),
        ({"session": NEWER}, ()),
    ],
    ids=["a conflict at the same commit", "a newer session"],
)
def test_a_question_whose_wait_still_stands_keeps_his_pick_and_is_tried_no_more(
    tmp_path: Path, moved: dict[str, object], notes: tuple[str, ...]
) -> None:
    """Criterion 6 keeps the base's behavior (the base replaces no question), so this case is
    not its test: it holds the keep against a later break of `rules.stands`, and the rule of
    `Entry.held` that the base lacks, a kept question tried no more at the next looks, with a
    conflict's note once under it."""
    fake = FakePlannotator()
    asked = merge_wait(TASK_C, "d41e0a2")
    entry, question = asked_and_picked(fake, asked)
    state = state_of(tmp_path, (entry,))
    look = InboxLook(now=LATER, door=OPEN, waits=(replace(asked, **moved),))

    looked(tmp_path, state, fake, look)
    sends = len(fake.sends)
    for _ in range(2):
        looked(tmp_path, state, fake, look)

    assert fake.states[question] == "picked"
    assert fake.answers[question] == (MERGE, None)
    assert len(fake.sends) == sends
    assert entry.sent is not None
    thread = messages_in(fake, entry.sent.thread_id or "")
    under = thread[1:]
    assert [one.supersedes for one in under] == [() for _ in notes]
    assert all(note in one.body for one, note in zip(under, notes, strict=True))


def test_a_kept_question_writes_held_beside_each_key_of_the_release_before(
    tmp_path: Path,
) -> None:
    """The two-release rule of AGENTS.md for `Entry.held`: an entry as the release before wrote
    it reads, and the entry this release writes back for a question his pick keeps holds each
    key of it with its value, and `held` beside them."""
    fake = FakePlannotator()
    asked = merge_wait(TASK_C, "d41e0a2")
    entry, _ = asked_and_picked(fake, asked)
    assert entry.sent is not None
    old_entry: dict[str, object] = {
        "wait": {
            "key": asked.key,
            "task": asked.task,
            "kind": asked.kind,
            "since": "2026-11-25T10:00:00Z",
            "asks": True,
            "session": ASKED,
            "tip": asked.tip,
            "review_digest": asked.review_digest,
        },
        "key": entry.key,
        "sent": {
            "message_id": entry.sent.message_id,
            "thread_id": entry.sent.thread_id,
            "url": entry.sent.url,
        },
    }
    state = tmp_path / "state"
    guard.writable(state)
    before = {"door": {"running": True, "url": OPEN.url}, "entries": [old_entry]}
    (state / store.RECORD).write_bytes(msgspec.json.encode(before))
    # a conflict at the same commit: a new session alone keeps a merge question with no `held`
    conflict = replace(asked, asks=False, session=None, review_digest=None)

    looked(tmp_path, state, fake, InboxLook(now=LATER, door=OPEN, waits=(conflict,)))

    written = msgspec.json.decode((state / store.RECORD).read_bytes())
    (after,) = written["entries"]
    assert {name: after.get(name) for name in old_entry} == old_entry
    assert after.get("held") == msgspec.to_builtins(conflict)
