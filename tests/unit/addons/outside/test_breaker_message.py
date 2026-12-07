"""The breaker's and the plan's messages in the task's Inbox thread as the board's server prepares
them from the task's folder, the decision first
(`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criteria 7 and 8).

A breaker's message opens with "Help, Park or Drop?" and its three choices, each with what happens
next; then the parts "The options" and "The recommendation" of `breaker-N.md`; then each other
part, a heading the template does not name too, in a closed fold titled with its heading, so no
line of the document is lost and no line of it opens a block of the Inbox. A plan's message takes
the lead's summary from `plan-summary.md` under its question, or the line in its place when the
plan waited with none.
"""

from typing import TYPE_CHECKING

import pytest

from fakes import records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import body, source, summary
from lem.addons.inbox.prepare import prepare as draft
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner.looks import Look, Row, Session
from lem.records.decisions import Breaker
from lem.records.holds import BreakerHold, OwnerHold
from lem.store.places import Workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.owner.looks import Kind

SLUG = "board-row-shows-owner"
NOW = clock.now()
LINK = "https://board.test.invalid"
QUESTION = (
    ":::question\n"
    "Help, Park or Drop?\n\n"
    "- [ ] Help — you talk it through with the task's session, and the task goes on from what "
    "you decide\n"
    "- [ ] Park — the task stops and keeps its branch, and nothing is merged\n"
    "- [ ] Drop — the task ends, and nothing is merged\n"
    ":::\n\n"
)
TITLE = "The row cannot show the owner without a new field"
LEAD = f"""# {TITLE}

> [!IMPORTANT]
> **The build of {SLUG} stopped here, and only this task.** No option keeps criterion 3.

**The owner asked for his name on the row. The row has no field for it.**"""
TODAY = """## Today and after

**Today**, as the build left it:

1. The owner opens the board.
2. The row shows the session's name.

**After**, with the recommendation:

1. The owner opens the board.
2. The row shows his name."""
CASE = """## The case that broke

1. board/rows.py builds the row.
2. The row has no owner field.
:::question
A block of the builder's text

```mermaid
flowchart TD
  A["The row"] --> B{"An owner field?"}
```"""
CAUSE = """## The root cause

The plan took the field as there."""
OPTIONS = """## The options

| | A: add the field | B: show the session |
| --- | --- | --- |
| Cost | one more file | none |

- **A: add the field** leads to a new column."""
RECOMMENDATION = """## The recommendation

> [!TIP]
> **A: add the field.** It keeps criterion 3."""
ASSUMPTIONS = """## The assumptions

- Nobody else reads the row."""
EXTRA = """## A note on the data

The rows of last week stay as they are."""
PARTS = (LEAD, TODAY, CASE, CAUSE, OPTIONS, RECOMMENDATION, ASSUMPTIONS, EXTRA)
DOCUMENT = "\n\n".join(PARTS)


def here_of(tmp_path: Path) -> Here:
    """The places of a workspace in `tmp_path`, with the task's folder made."""
    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    called = Here(
        where=Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    called.folder(SLUG).mkdir(parents=True)
    return called


def facts_of(kind: Kind, **task: object) -> source.RowFacts:
    """The row of `kind` of the task, whose session lives."""
    record = records.record(SLUG, **task)
    row = Row(kind=kind, key=f"{kind}:{SLUG}", task=SLUG, since=NOW)
    look = Look(record=record, session=Session(live=True, since=NOW))
    return source.RowFacts(row=row, look=look, claude="first", now=NOW)


def drafted(called: Here, found: source.RowFacts) -> str:
    """The body of the message the server prepares for the row of `found`."""
    wait = source.wait_of(found)
    assert wait is not None
    assert wait.session
    entry = draft(called, LINK, (found,), wait)
    assert entry.payload is not None
    return entry.payload.body


def breaker_facts(called: Here) -> source.RowFacts:
    """Breaker 1 of the task, which holds it, with its document in the task's folder."""
    tripped = Breaker(
        id=1,
        at=NOW,
        cause="criteria",
        what=TITLE,
        document="breaker-1.md",
        handoff="handoff.md",
    )
    (called.folder(SLUG) / tripped.document).write_text(DOCUMENT, encoding="utf-8")
    hold = BreakerHold(number=1, since=NOW)
    return facts_of("breaker", status="building", decisions=(tripped,), hold=hold)


def fold(title: str, part: str) -> str:
    """A part of the document in a closed fold titled `title`, its heading left out."""
    inner = part.split("\n", 1)[1].strip("\n") if part.startswith("## ") else part
    return f"<details>\n<summary>{title}</summary>\n\n{inner}\n\n</details>"


def test_criterion_7_breaker_1_shows_its_choices_before_any_other_text(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    said = drafted(called, breaker_facts(called))
    lead = LEAD.removeprefix(f"# {TITLE}\n\n")
    case = CASE.replace(":::question", "\\:::question")
    assert said == "\n\n".join(
        (
            QUESTION.rstrip("\n"),
            OPTIONS,
            RECOMMENDATION,
            fold(TITLE, lead),
            fold("Today and after", TODAY),
            fold("The case that broke", case),
            fold("The root cause", CAUSE),
            fold("The assumptions", ASSUMPTIONS),
            fold("A note on the data", EXTRA),
            f"[Open the task on the board]({LINK}/tasks/{SLUG})",
        )
    )


def test_criterion_7_no_line_of_the_document_is_lost_and_the_message_holds_one_question(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    said = drafted(called, breaker_facts(called))
    lines = said.splitlines()
    assert lines.count(":::question") == 1
    assert said.startswith(QUESTION)
    for line in DOCUMENT.splitlines():
        if line.startswith("## "):
            assert line in lines or line.removeprefix("## ") in said, line
        elif line.startswith("# "):
            assert f"<summary>{TITLE}</summary>" in lines
        else:
            assert line.replace(":::", "\\:::") in lines, line


def test_a_breaker_whose_document_does_not_read_says_what_stopped_under_its_choices(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    found = breaker_facts(called)
    (called.folder(SLUG) / "breaker-1.md").write_bytes(b"\xff")
    said = drafted(called, found)
    assert said.startswith(f"{QUESTION}{TITLE} Give the next step with Help.\n\n")


def test_criterion_10_the_choices_keep_their_bare_labels_for_his_reply() -> None:
    for kind, labels in (
        ("breaker", ("Help", "Park", "Drop")),
        ("plan", ("Build", "Drop")),
    ):
        asked = body.question(facts_of(kind))
        picked = [line[len("- [ ] ") :].split(" — ")[0] for line in asked.splitlines()]
        assert tuple(one for one in picked if one in labels) == labels


@pytest.mark.parametrize(
    "text",
    ("The plan in 2 tasks.\n:::question\nA block\n", None),
    ids=("summary", "none"),
)
def test_criterion_8_the_server_shows_the_leads_summary_from_the_tasks_folder(
    tmp_path: Path, text: str | None
) -> None:
    called = here_of(tmp_path)
    if text is not None:
        (called.folder(SLUG) / "plan-summary.md").write_text(text, encoding="utf-8")
    hold = OwnerHold(on="plan", line="the owner reads the plan", since=NOW)
    found = facts_of("plan", status="planned", hold=hold)
    said = drafted(called, found)
    shown = (
        "The plan in 2 tasks.\n\\:::question\nA block" if text else summary.NO_SUMMARY
    )
    question = body.question(found)
    assert said.startswith(f"{question}\n\n{shown}\n\n")
    assert said.splitlines().count(":::question") == 1
