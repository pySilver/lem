"""A workspace for the cases of a task's asks: a checkout with Lem set up, a task in it, the
session's ask files, and the fake Plannotator as its Inbox, all in the case's own folder."""

from datetime import UTC, date, datetime
from functools import partial
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.asks import (
    criteria_ask,
    criteria_draft,
    criteria_put,
    explained,
    put,
    recorded,
    send,
    show,
    stored,
)
from lem.app.criteria import where
from lem.app.decisions.writing import updated
from lem.app.tasks import explainers as task_explainers
from lem.kernel import clock
from lem.model.asks import criteria_text, explaining, kept, kind, made, reading
from lem.model.criteria.read import sheet_of
from lem.model.task import explainers
from lem.records.ask_steps import Page
from lem.records.asks import Sender
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.plannotator import FakePlannotator
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Ask
    from lem.records.record import Record

SLUG = "export-notes-in-order"
# The Claude Code id of the session that runs the command.
SESSION = "11111111-2222-4333-8444-555555555555"
EARLY = datetime(2026, 1, 1, 9, 0, tzinfo=UTC)
INTERVIEW = OwnerHold(
    on="interview", line="the interview waits for the owner", since=EARLY
)
CRITERIA = OwnerHold(on="criteria", line="the criteria wait for the owner", since=EARLY)
# A wait of the owner's that is no talk: its questions go to the task's Inbox thread alone.
FACT = OwnerHold(
    on="fact", line="the investigation waits for one more fact", since=EARLY
)
# A request somebody else wrote.
SOMEONE = Shape(type="feat", why="a ticket", track="full", someone_else=True)
# The record of a night's task before the autonomous key, with the night's original word.
NIGHTS = {"night": date(2026, 12, 5), "mode": "alone", "mode_since": MOMENT}

# The interview of criterion 1: three ready questions, each with its options and the session's
# guess, one with a chart. Each choice that is no bare Yes and No holds its context, a numbered
# story, each option's pro and cost and the `Why:` of its guess (criteria 4 and 7 of
# `docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`).
INTERVIEW_ASK = """# The export of notes in order

Three questions before the criteria.

:::question
Which export form?

The export writes the notes of one day to disk.

```mermaid
flowchart LR
  A["The notes"] --> B["One file"]
```

1. The owner exports the 3 notes of 5 December.
2. He opens the export to read the second note.

- [ ] A — one file for every note; pro: each note opens alone; cost: 3 files to send
- [ ] B — one file for each day; pro: one file to send; cost: he scrolls to the note

Recommended: A
Why: he reads one note at a time.
:::

:::question
Keep the empty cell for a missing note?

- [ ] Yes
- [ ] No

Recommended: Yes
:::

:::question-multi
Which columns does the export keep?

Each column is one field of a note.

1. The owner exports the note "Call the bank" of 5 December.
2. Its row holds the columns he keeps.

- [ ] Date — pro: the notes sort by day; cost: one more column
- [ ] Title — pro: he finds a note by its name; cost: one more column
- [ ] Body — pro: the whole note is in the file; cost: long rows

Recommended: Date and Title
Why: the rows stay short and still sort by day.
:::
"""
# One bare yes or no with the session's guess: a line.
LINE_ASK = """# The empty cell

:::question
Keep the empty cell for a missing note?

- [ ] Yes
- [ ] No

Recommended: Yes
:::
"""


def workspace(folder: Path) -> Path:
    """A main checkout in `folder` with Lem set up."""
    (folder / ".git").mkdir(parents=True, exist_ok=True)
    (folder / ".lem").mkdir(exist_ok=True)
    places.state_of(folder)
    return folder


def task(checkout: Path, slug: str = SLUG, **fields: object) -> Record:
    """A task of the workspace, shaping under the interview unless `fields` say otherwise."""
    made = record(slug, **{"status": "shaping", "hold": INTERVIEW, **fields})
    return tasks.create(checkout / places.STATE, made)


def inbox_task(checkout: Path, slug: str = SLUG, **fields: object) -> Record:
    """A task of the workspace whose questions go to its Inbox thread: its investigation waits
    for one more fact of the owner's, which is no talk."""
    return task(checkout, slug, **{"hold": FACT, **fields})


def read(checkout: Path, slug: str = SLUG) -> Record:
    """The task's record now."""
    return tasks.read(checkout / places.STATE, slug)


def folder_of(checkout: Path, slug: str = SLUG) -> Path:
    """The task's folder."""
    return places.task_folder(checkout / places.STATE, slug)


def ask_file(where: Path, text: str, name: str = "ask.md") -> Path:
    """The session's ask file, outside the task's folder."""
    where.mkdir(parents=True, exist_ok=True)
    path = where / name
    path.write_text(text, encoding="utf-8")
    return path


# The explainer page the session makes for an ask (`lem task explainer`), and its Markdown.
EXPLAINER_PAGE = """<!DOCTYPE html>
<html lang="en">
<head><title>The questions of export-notes-in-order</title></head>
<body><main><h1>The questions</h1></main></body>
</html>
"""
EXPLAINER_MARKDOWN = "# The questions of export-notes-in-order\n"


def explainer(
    checkout: Path, slug: str = SLUG, kind: explainers.Kind = "question"
) -> explained.Named:
    """The explainer page of `kind` the session made for an ask of the task `slug`, kept in the
    task's folder as `lem task explainer` keeps it, and named as `--explainer` names it."""
    drafts = checkout.parent / "explainer-drafts"
    drafts.mkdir(parents=True, exist_ok=True)
    page, markdown = drafts / "page.html", drafts / "page.md"
    page.write_text(EXPLAINER_PAGE, encoding="utf-8")
    markdown.write_text(EXPLAINER_MARKDOWN, encoding="utf-8")
    draft = task_explainers.Draft(kind=kind, page=page, markdown=markdown)
    done = task_explainers.placed(checkout / places.STATE, slug, draft, None)
    return explained.Named(name=done.name)


def with_explainer(checkout: Path, text: str, name: str = "question-1.html") -> str:
    """`text` as Lem stores it with the line of the explainer `name` under its title, at no
    board address."""
    path = folder_of(checkout) / explainers.relative(name)
    return explaining.under_title(text, explaining.line_of(name, str(path), None))


def is_page(path: Path) -> bool:
    """Whether the ask's file `path` is a page, which needs its explainer."""
    parsed = reading.read(path.read_text(encoding="utf-8"), str(path))
    return kind.kind_of(parsed) == "page"


def put_ask(
    checkout: Path,
    inbox: FakePlannotator,
    path: Path,
    replaces: str | None = None,
    named: explained.Named | None = None,
) -> put.Put:
    """`lem ask put SLUG --file PATH` of the session `SESSION`, with the explainer `named` names;
    by default a page names one the session made for it, and a line none."""
    if named is None:
        named = explainer(checkout) if is_page(path) else explained.NONE
    asked = recorded.Asked(
        path=path, replaces=replaces, claude=SESSION, explainer=named
    )
    done = put.put(checkout, SLUG, asked, inbox)
    assert isinstance(done, put.Put)
    return done


def session_page(checkout: Path, path: Path) -> Ask:
    """A talk's page as Lem 0.4.27 put it: the ask of `path` on record in the task's session,
    with the explainer the session made for it and its link at the Mac, sent nowhere. Lem puts
    a talk's page in the task's Inbox thread now (`model/asks/place.py`); a record of 0.4.27
    still holds such asks, and each one still opens its page over the session."""
    named = explainer(checkout)
    text = path.read_text(encoding="utf-8")
    folder = folder_of(checkout)
    ask = recorded.ask_of(read(checkout), recorded.Asked(path=path), text)
    ask = explained.on(ask, named)
    shown = explained.shown_in(text, (SLUG, folder), named, inbox=False)
    digest = stored.stored(shown, path, folder, ask)
    ask = made.bound(ask, digest, replaces=None, criteria=None)
    ask = replace(ask, place="session")
    updated(checkout / places.STATE, SLUG, partial(kept.kept, ask=ask))
    return ask_of(checkout)


def inbox_page(checkout: Path, inbox: FakePlannotator, path: Path) -> Ask:
    """A talk's page as Lem puts it now, written as a record: the ask of `path` in the task's
    Inbox thread, with the explainer the session made for it and the Inbox's link, the key
    `at_mac` in its JSON, and sent as the session `SESSION`. The ask as the record holds it
    after its send; a reader that does not know `at_mac` reads past the key."""
    named = explainer(checkout)
    text = path.read_text(encoding="utf-8")
    folder = folder_of(checkout)
    ask = recorded.ask_of(read(checkout), recorded.Asked(path=path), text)
    ask = explained.on(ask, named)
    shown = explained.shown_in(text, (SLUG, folder), named, inbox=True)
    digest = stored.stored(shown, path, folder, ask)
    ask = made.bound(ask, digest, replaces=None, criteria=None)
    written = msgspec.json.decode(msgspec.json.encode(replace(ask, place="inbox")))
    marked = msgspec.json.encode({**written, "at_mac": True})
    ask = msgspec.json.decode(marked, type=type(ask))
    state = checkout / places.STATE
    updated(state, SLUG, partial(kept.kept, ask=ask))
    sender = Sender(by="session", claude=SESSION)
    return send.sent(inbox, (state, SLUG), ask, sender, clock.now())


def criteria_named(checkout: Path, slug: str = SLUG) -> explained.Named:
    """The explainer the session names for the criteria's ask of the task `slug`: one it made
    for the standard track's page, none for the fast track's line or with no criteria."""
    sheet = folder_of(checkout, slug) / "criteria.md"
    if not sheet.is_file():
        return explained.NONE
    size = sheet_of(sheet.read_text(encoding="utf-8"), sheet.name).size
    if criteria_text.kind_of(size) == "line":
        return explained.NONE
    return explainer(checkout, slug, "criteria")


def put_criteria(
    checkout: Path,
    slug: str,
    claude: str | None,
    inbox: Plannotator,
    cards: Path | None = None,
) -> put.Put:
    """`lem ask put SLUG --criteria [--cards FILE]` of the session `claude`, with the explainer
    of `criteria_named`."""
    given = criteria_ask.Given(cards=cards, explainer=criteria_named(checkout, slug))
    return criteria_put.put(checkout, slug, claude, inbox, given)


def show_asks(
    checkout: Path, inbox: FakePlannotator, claude: str | None = SESSION
) -> show.Shown:
    """`lem ask show SLUG` of the session `claude`."""
    return show.show(checkout, SLUG, inbox, claude)


# Criterion 4: a page of two questions, open at the Mac and in the Inbox. Its choice holds its
# context, a numbered story, each option's pro and cost and the `Why:` of its guess (criteria 4
# and 7 of `docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`).
TWO_ASK = """# The export form

:::question
Which export form, A or B?

The export writes the notes of one day to disk.

1. The owner exports the 3 notes of 5 December.
2. He opens the export to read the second note.

- [ ] A — one file for every note; pro: each note opens alone; cost: 3 files to send
- [ ] B — one file for each day; pro: one file to send; cost: he scrolls to the note

Recommended: A
Why: he reads one note at a time.
:::

:::question
Keep the empty cell? (y/n)

- [ ] Yes
- [ ] No

Recommended: Yes
:::
"""
PAGE_PID = 4242


def answer(number: int, prompt: str, *lines: str) -> str:
    """One answer under its question, as a page's feedback writes it."""
    return "\n".join((f"### Q{number}. {prompt} (line {3 + 9 * number})", *lines, ""))


def feedback(*answers: str, notes: str = "") -> str:
    """A page's feedback as Plannotator exports it: its heading, the part of the answers, the
    owner's notes on the text, and the closing line."""
    count = f"{len(answers)} of 2 questions answered."
    part = "\n".join(("## Answers to your questions", "", count, "", *answers))
    said = f"{notes}\n\n" if notes else ""
    return f"# Annotation Feedback\n\n{part}\n{said}---\n"


def ask_of(checkout: Path, slug: str = SLUG, index: int = -1) -> Ask:
    """The task's ask at `index`, as the record holds it now."""
    return read(checkout, slug).task.asks[index]


def opened(
    checkout: Path, ask: Ask, keys: tuple[str, ...] = (), number: int = 1
) -> Page:
    """A page the ask opened at the Mac, as `lem ask page` records it: its number and the keys
    of the questions it shows, by default all of them in their order."""
    shown = keys or tuple(str(one.number) for one in ask.questions)
    page = Page(
        number=number,
        keys=shown,
        pid=PAGE_PID + number,
        address=f"http://localhost:{61200 + number}",
        path=f"ask/{ask.id}/page-{number}/question.md",
        opened=EARLY,
    )
    current = next(one for one in read(checkout).task.asks if one.id == ask.id)
    done = replace(current, pages=(*current.pages, page))
    updated(checkout / places.STATE, SLUG, partial(kept.kept, ask=done))
    return page


def criteria_task(
    checkout: Path, text: str, hold: OwnerHold = CRITERIA, **fields: object
) -> Path:
    """The task with its criteria waiting for the owner's yes under `hold`, and its
    `criteria.md`: the file's path."""
    task(checkout, SLUG, **{"hold": hold, **fields})
    path = folder_of(checkout) / "criteria.md"
    path.write_text(text, encoding="utf-8")
    return path


def past_criteria_ask(
    checkout: Path,
    inbox: FakePlannotator,
    named: explained.Named,
) -> Ask:
    """Seed an older criteria ask in its stored Inbox form and give the fake Inbox its message."""
    here = where.here_of(checkout, SLUG)
    record = here.read()
    draft = criteria_draft.drafted(here, record, here.sheet.read_bytes())
    ask, digested = criteria_ask.stored_ask(here, record, draft, named)
    wait = criteria_text.wait_of(record.task, draft.shown)
    bound = made.bound(ask, digested, replaces=None, criteria=wait)
    old = replace(
        bound,
        place="inbox",
        attachments=(criteria_ask.copy_of(bound), *explaining.attached(bound)),
    )
    state = here.workspace.state
    updated(state, SLUG, partial(kept.kept, ask=old))
    sender = Sender(by="session", claude=SESSION)
    return send.sent(inbox, (state, SLUG), old, sender, clock.now())


# An ask as Lem 0.4.23 wrote it: a page that ended `stopped`, a first question answered
# from the Inbox, a second that still waits, its receipt, and a withdrawal still due.
OLD_ASK = {
    "id": "q1-20261205T080000Z",
    "kind": "page",
    "path": "ask/q1-20261205T080000Z/question.md",
    "digest": "abc",
    "title": "The export form",
    "thread": SLUG,
    "idempotency_key": f"lem-{SLUG}-q1-20261205T080000Z",
    "asked": "2026-12-05T08:00:00Z",
    "questions": [
        {
            "number": 1,
            "block": "question",
            "prompt": "Which export form, A or B?",
            "options": ["A", "B"],
            "recommended": "A",
            "key": "q-1",
            "state": "answered",
            "answer": {
                "words": "B",
                "picked": ["B"],
                "source": "inbox",
                "at": "2026-12-05T08:10:00Z",
                "reply": "msg_2",
            },
        },
        {
            "number": 2,
            "block": "question",
            "prompt": "Keep the empty cell? (y/n)",
            "options": ["Yes", "No"],
            "recommended": "Yes",
            "key": "q-2",
        },
    ],
    "receipt": {
        "message_id": "msg_1",
        "thread_id": "thr_1",
        "url": "http://localhost:19432/inbox/thr_1",
        "at": "2026-12-05T08:00:01Z",
        "sender": {"by": "session", "claude": SESSION},
    },
    "pages": [
        {
            "number": 1,
            "keys": ["1", "2"],
            "pid": 4243,
            "address": "http://localhost:61201",
            "path": "ask/q1-20261205T080000Z/page-1/question.md",
            "opened": "2026-12-05T08:00:02Z",
            "ended": "stopped",
            "ended_at": "2026-12-05T08:10:00Z",
        }
    ],
    "due": [
        {
            "effect": "withdraw",
            "supersedes": ["msg_1/q-1"],
            "idempotency_key": f"lem-{SLUG}-q1-20261205T080000Z-answered-1",
            "body": "Answered.",
            "since": "2026-12-05T08:10:00Z",
        }
    ],
}


def keys_of(found: object) -> set[str]:
    """Every key of a decoded JSON value, with its path."""
    if isinstance(found, dict):
        return {
            f"{key}.{inner}" if inner else key
            for key, value in found.items()
            for inner in keys_of(value) | {""}
        }
    if isinstance(found, list):
        return set().union(*(keys_of(one) for one in found))
    return set()
