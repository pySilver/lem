"""A workspace for the cases of a task's asks: a checkout with Lem set up, a task in it, the
session's ask files, and the fake Plannotator as its Inbox, all in the case's own folder."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from fakes.records import record
from lem.app.asks import put, recorded, show
from lem.records.holds import OwnerHold
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.plannotator import FakePlannotator
    from lem.records.record import Record

SLUG = "export-notes-in-order"
# The Claude Code id of the session that runs the command.
SESSION = "11111111-2222-4333-8444-555555555555"
EARLY = datetime(2026, 1, 1, 9, 0, tzinfo=UTC)
INTERVIEW = OwnerHold(
    on="interview", line="the interview waits for the owner", since=EARLY
)
CRITERIA = OwnerHold(on="criteria", line="the criteria wait for the owner", since=EARLY)

# The interview of criterion 1: three ready questions, each with its options and the session's
# guess, one with a chart.
INTERVIEW_ASK = """# The export of notes in order

Three questions before the criteria.

:::question
Which export form?

```mermaid
flowchart LR
  A["The notes"] --> B["One file"]
```

- [ ] A — one file for every note
- [ ] B — one file for each day

Recommended: A
:::

:::question
Keep the empty cell for a missing note?

- [ ] Yes
- [ ] No

Recommended: Yes
:::

:::question-multi
Which columns does the export keep?

- [ ] Date
- [ ] Title
- [ ] Body

Recommended: Date and Title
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


def put_ask(
    checkout: Path,
    inbox: FakePlannotator,
    path: Path,
    replaces: str | None = None,
) -> put.Put:
    """`lem ask put SLUG --file PATH` of the session `SESSION`."""
    asked = recorded.Asked(path=path, replaces=replaces, claude=SESSION)
    return put.put(checkout, SLUG, asked, inbox)


def show_asks(
    checkout: Path, inbox: FakePlannotator, claude: str | None = SESSION
) -> show.Shown:
    """`lem ask show SLUG` of the session `claude`."""
    return show.show(checkout, SLUG, inbox, claude)
