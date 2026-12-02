"""A card past the owner's yes in his Inbox: the text Lem builds from the parts of its picture,
none of the page's free words, a note when a part would break the block, and the card.json of
Lem 0.4.6 and 0.4.7 read beside the new keys."""

import json
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.addons.inbox import cards, payload, source
from lem.app.asking import form, keys, saved, words
from lem.app.asking.shape import Card, Option, Prompt
from unit.addons.outside.test_inbox_cards import (
    PAGE,
    SLUG,
    card_facts,
    card_row,
    here_of,
)

if TYPE_CHECKING:
    from lem.app.sessions.here import Here

WAITS = "Only this waits for the answer: the export of the report. The rest of the task does not wait."
# A card past the owner's yes, as `lem ask` saves it from the parts of a spec.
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
            agreed="criterion 2, the report shows every shop of the day.",
            case=(
                "A shop sells nothing on Monday.",
                "Its cell of Monday is empty.",
                "The export reads the empty cell as a zero.",
            ),
            chart="flowchart LR\n  A[Empty cell] --> B{Shown as?}",
            holds=("the export of the report",),
            stakes="the mean that the shops see each week",
        ),
    ),
)
PICTURED = f"""Agreed: criterion 2, the report shows every shop of the day.

1. A shop sells nothing on Monday.
2. Its cell of Monday is empty.
3. The export reads the empty cell as a zero.

```mermaid
flowchart LR
  A[Empty cell] --> B{{Shown as?}}
```

:::question
What should an empty cell of the report show?

{WAITS}

Stakes: the mean that the shops see each week

Holds up: the export of the report

- [ ] A dash — the export reads no sale, and Monday stays out of the mean
- [ ] A zero — the export counts Monday, and the mean falls by a seventh

Recommended: A dash

Why: the mean stays true
:::

[Open the task on the board](https://board)"""


def sent(here: Here, card: Card, meanwhile: str | None = WAITS) -> tuple[bool, str]:
    """Whether the Inbox asks `card` as a question, and the body of its message, its row
    keeping the line `meanwhile` as the task's record does past the owner's yes."""
    saved.keep(here.folder(SLUG), card, card.page.encode())
    row = msgspec.structs.replace(card_row(card.page), meanwhile=meanwhile)
    found = card_facts(here, row)
    wait = source.wait_of(found)
    assert wait is not None
    drafted = payload.message(wait, found, "/repo", "https://board", payload.Material())
    assert drafted.payload is not None
    return wait.asks, drafted.payload.body


def pictured(page: str, **changed: object) -> Card:
    """The card past the owner's yes, on page `page`, with other fields of its question."""
    shown = msgspec.structs.replace(PICTURE.prompts[0], **changed)
    return msgspec.structs.replace(PICTURE, page=page, prompts=(shown,))


def test_the_inbox_text_is_built_from_the_parts_of_the_picture(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    asks, body = sent(here, PICTURE)
    assert asks
    assert body == PICTURED
    stops = pictured("p-stops", holds=(), stopped="the report cannot ship")
    words_of = cards.question(stops, "The whole task waits for this answer: x.")
    assert "Stopped: the report cannot ship" in words_of
    assert "Holds up" not in words_of
    before = cards.question(PICTURE, None)
    assert "Stakes:" not in before
    assert "Holds up:" not in before
    assert before.startswith("Agreed: criterion 2")


def test_the_pages_free_words_stay_on_the_page(tmp_path: Path) -> None:
    """Free words of the page, a fenced code block indented or an open `<div>`, are never
    exported: the text ends with one line that sends him to the page."""
    free = "  ```json\n{\n\n<div>\nWhat should an empty cell show?"
    asks, body = sent(here_of(tmp_path), pictured("p-free", context=free))
    assert asks
    assert "```json" not in body
    assert "<div>" not in body
    assert body.endswith(
        f":::\n\n{words.MORE}\n\n[Open the task on the board](https://board)"
    )


@pytest.mark.parametrize(
    "changed",
    [
        {"agreed": "criterion 2\r- [ ] A third"},
        {"case": ("A shop sells nothing.", "Its cell\u2028is empty.")},
        {
            "options": (
                Option(
                    id="d", label="A dash", recommended=True, why="true\r- [ ] A third"
                ),
                Option(id="z", label="A zero"),
            )
        },
        {"options": (Option(id="d", label="A dash\rB"),)},
        {"options": (Option(id="d", label="A dash", subtitle="one\u2028two"),)},
        {"stakes": "the mean\rStopped: all"},
        {"holds": ("the export\x85the report",)},
        {"stopped": "the report\u2029cannot ship", "holds": ()},
    ],
    ids=[
        "a-carriage-return-in-agreed",
        "a-line-separator-in-a-step",
        "a-carriage-return-in-why",
        "a-carriage-return-in-a-label",
        "a-line-separator-in-a-subtitle",
        "a-carriage-return-in-stakes",
        "a-next-line-in-holds",
        "a-paragraph-separator-in-stopped",
    ],
)
def test_a_line_break_in_a_part_sends_a_note(
    tmp_path: Path, changed: dict[str, object]
) -> None:
    """A line break of any kind in a part that the text puts on one line would add a line of
    the block's own: the Inbox gets the note, never the block."""
    asks, body = sent(here_of(tmp_path), pictured("p-unsafe", **changed))
    assert not asks
    assert body.startswith(cards.SESSION)
    assert ":::question" not in body


def test_a_chart_whose_source_holds_a_fence_gets_a_longer_fence(tmp_path: Path) -> None:
    """A line of the source that is only backticks cannot close the chart's fence early, and
    a line of mermaid's class form (`:::`) stays inside it: the question block follows whole."""
    chart = "flowchart LR\n```\n:::done\n  A --> B"
    asks, body = sent(here_of(tmp_path), pictured("p-chart", chart=chart))
    assert asks
    start = body.index("````mermaid\n")
    fenced, rest = body[start:].split("\n````\n\n", 1)
    assert fenced == f"````mermaid\n{chart}"
    assert rest.startswith(
        ":::question\nWhat should an empty cell of the report show?\n"
    )
    assert rest.count("\n:::\n") == 1
    assert rest.endswith(":::\n\n[Open the task on the board](https://board)")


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
    folder = here_of(tmp_path).folder(SLUG)
    spec: dict[str, object] = dict(OLD_SPEC)
    written = json.loads(msgspec.json.encode(form.metadata(spec, PAGE, "agterm-1")))
    for release in ("0.4.6", "0.4.7"):
        raw = (OLD_CARDS / f"card-of-lem-{release}.json").read_bytes()
        path = keys.copies(folder, PAGE)
        path.mkdir(parents=True, exist_ok=True)
        (path / saved.FORM).write_bytes(raw)
        (prompt,) = saved.metadata(folder, PAGE).prompts
        picture = (
            prompt.agreed,
            prompt.case,
            prompt.chart,
            prompt.stopped,
            prompt.holds,
        )
        assert picture == (None, (), None, None, ())
        assert [one.why for one in prompt.options] == [None, None]
        assert kept(json.loads(raw), written)
