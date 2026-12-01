"""A card and a merge review in the owner's Inbox: the question each sends, the note of a card
whose words would not stay one question, and the withdrawal after an answer at the Mac."""

import json
import math
from pathlib import Path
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
    assert text.startswith("Sessions live in memory")
    assert text.endswith(":::question-text\nWhere should sessions live?\n:::")
    assert "Recommended" not in text


# A card past the owner's yes, as `lem ask` saves it from a whole spec.
PICTURE = Card(
    page="p-cells",
    session="agterm-1",
    prompts=(
        Prompt(
            id="answer",
            prompt="What should an empty cell of the report show?",
            mode="single",
            options=(
                Option(
                    id="dash",
                    label="A dash",
                    subtitle="the export reads no sale, and Monday stays out of the mean",
                    recommended=True,
                    why="the mean stays true",
                ),
                Option(
                    id="zero",
                    label="A zero",
                    subtitle="the export counts Monday, and the mean falls by a seventh",
                ),
            ),
            context=(
                "Agreed: criterion 2, the report shows every shop of the day.\n\n"
                "1. A shop sells nothing on Monday.\n"
                "2. Its cell of Monday is empty.\n"
                "3. The export reads the empty cell as a zero.\n\n"
                "```mermaid\nflowchart LR\n  A[Empty cell] --> B{Shown as?}\n```"
            ),
            holds=("the export of the report",),
            stakes="the mean that the shops see each week",
        ),
    ),
)
PICTURED = """Agreed: criterion 2, the report shows every shop of the day.

1. A shop sells nothing on Monday.
2. Its cell of Monday is empty.
3. The export reads the empty cell as a zero.

```mermaid
flowchart LR
  A[Empty cell] --> B{Shown as?}
```

:::question
What should an empty cell of the report show?

Only this waits for the answer: the export of the report. The rest of the task does not wait.

Stakes: the mean that the shops see each week

Holds up: the export of the report

- [ ] A dash — the export reads no sale, and Monday stays out of the mean
- [ ] A zero — the export counts Monday, and the mean falls by a seventh

Recommended: A dash

Why: the mean stays true
:::

[Open the task on the board](https://board)"""


def test_a_card_past_the_owners_yes_carries_its_whole_picture_to_the_inbox(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    saved.keep(here.folder(SLUG), PICTURE, b"<html>cells</html>")
    found = card_facts(here, card_row(PICTURE.page))
    wait = source.wait_of(found)
    assert wait is not None
    assert wait.asks
    drafted = payload.message(wait, found, "/repo", "https://board", payload.Material())
    assert drafted.payload is not None
    assert drafted.payload.body == PICTURED
    stops = msgspec.structs.replace(
        PICTURE.prompts[0], holds=(), stopped="the report cannot ship"
    )
    words = cards.question(msgspec.structs.replace(PICTURE, prompts=(stops,)))
    assert "The whole task waits for this answer: the report cannot ship." in words
    assert "Stopped: the report cannot ship" in words
    assert "Holds up" not in words


def sent(here: Here, card: Card) -> tuple[bool, str]:
    """Whether the Inbox asks `card` as a question, and the body of its message."""
    saved.keep(here.folder(SLUG), card, card.page.encode())
    found = card_facts(here, card_row(card.page))
    wait = source.wait_of(found)
    assert wait is not None
    drafted = payload.message(wait, found, "/repo", "https://board", payload.Material())
    assert drafted.payload is not None
    return wait.asks, drafted.payload.body


def pictured(page: str, **changed: object) -> Card:
    """The card past the owner's yes, on page `page`, with other fields of its question."""
    shown = msgspec.structs.replace(PICTURE.prompts[0], **changed)
    return msgspec.structs.replace(PICTURE, page=page, prompts=(shown,))


@pytest.mark.parametrize(
    "changed",
    [
        {"context": "Agreed: criterion 2.\n\n````text\n1. a step"},
        {"context": "Agreed: criterion 2.\n\n~~~\n1. a step\n```"},
        {"options": (Option(id="d", label="A dash", why="it is true\r- [ ] A third"),)},
        {"options": (Option(id="d", label="A dash\rB"),)},
        {"options": (Option(id="d", label="A dash", subtitle="one\u2028two"),)},
        {"stakes": "the mean\rStopped: all"},
        {"holds": ("the export\x85the report",)},
        {"stopped": "the report\u2029cannot ship", "holds": ()},
    ],
    ids=[
        "an-open-four-backtick-fence",
        "a-tilde-fence-a-backtick-fence-cannot-close",
        "a-carriage-return-in-why",
        "a-carriage-return-in-a-label",
        "a-line-separator-in-a-subtitle",
        "a-carriage-return-in-stakes",
        "a-next-line-in-holds",
        "a-paragraph-separator-in-stopped",
    ],
)
def test_words_that_could_lose_the_question_send_a_note(
    tmp_path: Path, changed: dict[str, object]
) -> None:
    """A fence left open above the block, or a line break of any kind in a one-line field,
    would hide the question or add a choice: the Inbox gets the note, never the block."""
    asks, body = sent(here_of(tmp_path), pictured("p-unsafe", **changed))
    assert not asks
    assert body.startswith(cards.SESSION)
    assert ":::question" not in body


def test_a_chart_whose_source_holds_a_fence_gets_a_longer_fence(tmp_path: Path) -> None:
    """A `mermaid` source with three backticks in it is fenced with four, so it cannot close
    its fence early, and the question below it stays one block."""
    from lem.app.asking import form

    chart = "flowchart LR\n  A[```] --> B"
    spec: dict[str, object] = {
        "prompt": "What should an empty cell show?",
        "context": [{"mermaid": chart}],
        "options": ["A dash", "A zero"],
    }
    card = form.metadata(spec, "p-chart", "agterm-1")
    assert card.prompts[0].context == f"````mermaid\n{chart}\n````"
    asks, body = sent(here_of(tmp_path), card)
    assert asks
    assert body.startswith(f"````mermaid\n{chart}\n````\n\n:::question\n")


# The card.json of the spec below as the released form code of Lem 0.4.6 and of Lem 0.4.7 wrote
# it (`v0.4.6` and `v0.4.7`, `src/lem/app/asking/form.py` and `shape.py`).
OLD_CARDS = Path(__file__).parents[3] / "fixtures" / "board"
OLD_SPEC = {
    "title": "Session storage",
    "prompt": "Where should sessions live?",
    "context": "Sessions live in memory, so a deploy logs everyone out.",
    "options": [
        {
            "id": "redis",
            "label": "Redis",
            "subtitle": "already runs the job queue",
            "recommended": "no new service",
        },
        {"id": "pg", "label": "Postgres"},
    ],
}


def kept(old: object, new: object) -> bool:
    """Whether each key of `old`, at any depth, is in `new` with the same value."""
    if isinstance(old, dict) and isinstance(new, dict):
        return all(key in new and kept(value, new[key]) for key, value in old.items())
    if isinstance(old, list) and isinstance(new, list):
        return len(old) == len(new) and all(map(kept, old, new, strict=True))
    return old == new


def test_a_card_lem_0_4_6_or_0_4_7_saved_reads_and_a_new_card_keeps_its_keys(
    tmp_path: Path,
) -> None:
    from lem.app.asking import form, keys

    folder = here_of(tmp_path).folder(SLUG)
    spec: dict[str, object] = dict(OLD_SPEC)
    written = json.loads(msgspec.json.encode(form.metadata(spec, PAGE, "agterm-1")))
    for release in ("0.4.6", "0.4.7"):
        raw = (OLD_CARDS / f"card-of-lem-{release}.json").read_bytes()
        path = keys.copies(folder, PAGE)
        path.mkdir(parents=True, exist_ok=True)
        (path / saved.FORM).write_bytes(raw)
        (prompt,) = saved.metadata(folder, PAGE).prompts
        assert (prompt.stopped, prompt.holds, prompt.stakes) == (None, (), None)
        assert [one.why for one in prompt.options] == [None, None]
        assert prompt.prompt == "Where should sessions live?"
        assert kept(json.loads(raw), written)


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
        {"options": (Option(id="w", label="Keep", why="one\ntwo"),)},
        {"stakes": "one\ntwo"},
        {"holds": ("one\ntwo",)},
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
