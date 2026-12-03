"""The criteria that wait for the owner's yes, in the task's Inbox thread: their own Markdown
above the question, whole, with no fence around it and no cut, each line that would open a block
of the Inbox changed and every other line as it is; the copy of the same lines attached at
`inbox/QID/criteria.md`, QID the question's, which `lem task show` prints; the grilling as
Markdown under Lem's lines; and the link to the task's Criteria tab."""

import re
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes import records
from fakes.command import lem
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import source
from lem.addons.inbox.prepare import prepare
from lem.app.criteria import approve, typed
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.criteria import change, waits, yes
from lem.model.owner.looks import Look, Row, Session
from lem.model.task import holds
from lem.records.criteria import Criteria
from lem.records.grilling import Grill, Grilling, Obstacle
from lem.store.places import Workspace
from unit.criteria import world
from unit.task.spaces import result

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.messages import Payload
    from lem.records.task import Task

NOW = clock.now()
BOARD = "https://board.test.invalid/mac/shop"
FAST = """## Acceptance criteria

Size: small, because one word of the footer changes.

1. The footer says "Terms and Conditions": the home page shows that text under the links.
   - test: `pytest tests/test_footer.py`
"""
QUESTION = ":::question-text\nApprove the criteria of shop?"
# A line that opens a block of the Inbox: `:::` and a name, at any indent (Plannotator 0.29.17,
# `DIRECTIVE_OPEN_RE`).
OPENS = re.compile(r":::\s*\S+\s*")
CHART = [
    "```mermaid",
    "flowchart TD",
    '  A["An export of one month"] --> B{"Has the order a note?"}',
    '  B -->|"yes"| C["The note in its cell"]',
    '  B -->|"no"| D["An empty cell"]',
    "```",
]
LOAD = "40,000 orders a month; an export of one month still ends in a minute."


def lines_of_65() -> list[str]:
    """Criteria of 65 lines: a chart under `## How it works`, the load at the end."""
    head = ["## Acceptance criteria", "", "Size: full, because the export grows.", ""]
    criteria = [f"{number}. Criterion {number} holds." for number in range(1, 49)]
    works = ["", "## How it works", "", *CHART, ""]
    lines = [*head, *criteria, *works, "## The load", "", LOAD]
    assert len(lines) == 65
    return lines


def here_of(tmp_path: Path) -> Here:
    """The workspace of the task `shop`, with its folder made."""
    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    called = Here(
        where=Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    called.folder("shop").mkdir(parents=True)
    return called


def waiting(*, skipped: bool = False, grilling: Grilling | None = None) -> Task:
    """The task `shop`, whose criteria wait for his yes under their question, the personas'
    read skipped when `skipped` says so, with the grilling `grilling`."""
    task = records.record("shop").task
    criteria = Criteria(skip="yes", skip_at=NOW) if skipped else task.criteria
    task = msgspec.structs.replace(
        task, criteria=msgspec.structs.replace(criteria, grilling=grilling)
    )
    return waits.asked(task, NOW, "The criteria wait for your yes.", None)


def sent(
    called: Here,
    text: str | None,
    *,
    task: Task | None = None,
    link: str | None = BOARD,
) -> Payload:
    """The question of the criteria of `shop`, with `text` as its `criteria.md` (None: the
    file as it is), the task `task` (one that waits under its question when None), and the
    board at `link` (None while its door is closed)."""
    if text is not None:
        (called.folder("shop") / "criteria.md").write_text(text, encoding="utf-8")
    record = records.record("shop")
    found = source.RowFacts(
        row=Row(kind="criteria", key="held:shop", task="shop", since=NOW),
        look=Look(
            record=msgspec.structs.replace(record, task=task or waiting()),
            session=Session(live=True, since=NOW),
        ),
        claude="first",
        now=NOW,
    )
    wait = source.wait_of(found)
    assert wait is not None and wait.session == "first"
    drafted = prepare(called, link, (found,), wait).payload
    assert drafted is not None
    return drafted


def above(body: str) -> str:
    """What stands above Lem's question in `body`."""
    before, asks, _ = body.partition(QUESTION)
    assert asks, body
    return before


def openers(body: str) -> list[str]:
    """The lines of `body` that open a block of the Inbox."""
    trimmed = (line.strip().strip("\ufeff") for line in body.split("\n"))
    return [line for line in trimmed if OPENS.fullmatch(line)]


def qid_of(task: Task) -> str:
    """The last part, after its last colon, of the id of the newest question of `task`."""
    return task.questions[-1].id.rpartition(":")[2]


def copy_of(called: Here, qid: str) -> Path:
    """Where the copy of the criteria of the question `qid` of `shop` stands."""
    return called.folder("shop") / "inbox" / qid / "criteria.md"


def test_the_fast_tracks_criterion_stands_above_its_question_with_the_tab_link(
    tmp_path: Path,
) -> None:
    drafted = sent(here_of(tmp_path), FAST)
    assert drafted.body.startswith(FAST)
    assert f"{FAST}\n\n{QUESTION}" in drafted.body
    assert f"]({BOARD}/tasks/shop/criteria)" in drafted.body


def test_with_the_door_closed_the_criteria_link_no_board_and_say_how_to_open_its_door(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    closed = sent(called, FAST, link=None)
    assert "127.0.0.1" not in closed.body
    assert "localhost" not in closed.body
    assert "](" not in closed.body
    last = closed.body.rsplit("\n\n", 1)[-1]
    assert last.startswith("The board's door to the tailnet is closed")
    assert "\n" not in last
    assert "`/lem serve tailscale`" in last
    opened = sent(called, FAST)
    assert opened.body.endswith(
        f"[Open the task on the board]({BOARD}/tasks/shop/criteria)"
    )
    assert "tailnet is closed" not in opened.body


def test_criterion_1_criteria_of_65_lines_stand_whole_as_markdown_with_their_chart(
    tmp_path: Path,
) -> None:
    lines = lines_of_65()
    text = "\n".join(lines) + "\n"
    drafted = sent(here_of(tmp_path), text)
    shown = above(drafted.body)
    assert shown.startswith("## Acceptance criteria\n")
    assert shown.split("\n")[:65] == lines
    assert "\n".join(CHART) in shown
    assert shown.count("## The load") == 1
    assert drafted.body.count(LOAD) == 1
    assert "```markdown" not in drafted.body
    assert "Criteria tab" not in drafted.body
    assert " lines:" not in drafted.body


def test_criterion_2_a_line_that_opens_a_block_changes_and_no_other_line_does(
    tmp_path: Path,
) -> None:
    case = [
        "3. An answer of the page reaches the session: the owner sees",
        "",
        "   :::question",
        "   Drop the column?",
        "",
        "   - [ ] Drop the column",
        "   Recommended: yes",
        "   :::",
        ":::note",
        "\t:::question-multi",
        "\ufeff:::question",
        "Stopped: yes",
    ]
    text = FAST + "\n" + "\n".join(case) + "\n"
    drafted = sent(here_of(tmp_path), text)
    shown = above(drafted.body).split("\n")
    sheet = text.split("\n")
    changed = [kept for kept, said in zip(sheet, shown, strict=False) if kept != said]
    assert len(changed) == 5
    assert "   \\:::question" in shown
    assert "   \\:::" in shown
    assert "\\:::note" in shown
    assert "\t\\:::question-multi" in shown
    assert "\ufeff\\:::question" in shown
    for kept in ("   - [ ] Drop the column", "   Recommended: yes", "Stopped: yes"):
        assert kept in shown
    assert openers(drafted.body) == [":::question-text"]
    assert drafted.body.count(":::question-text") == 1
    assert "Approve the criteria of shop?" in drafted.body


def test_criterion_5_the_copy_of_the_criteria_is_attached_line_for_line(
    tmp_path: Path,
) -> None:
    lines = ["", *lines_of_65()]
    lines[13] = "  :::question"
    text = "\n".join(lines) + "\n"
    called = here_of(tmp_path)
    task = waiting()
    drafted = sent(called, text, task=task)
    path = copy_of(called, qid_of(task))
    assert drafted.attachments == (str(path),)
    copied = path.read_text(encoding="utf-8").split("\n")
    sheet = text.split("\n")
    assert len(copied) == len(sheet)
    assert copied[13] == "  \\:::question"
    assert copied[:13] == sheet[:13]
    assert copied[14:] == sheet[14:]
    assert copied[0] == ""
    assert openers("\n".join(copied)) == []
    assert drafted.body.startswith("\n## Acceptance criteria\n")


def test_each_new_question_of_the_criteria_gets_a_copy_of_its_own(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    first = waiting()
    sent(called, FAST, task=first)
    later = NOW + timedelta(seconds=1)
    said_no = change.typed(first, later, "why one footer?")
    again = change.unchanged(said_no, later, "mark")
    sent(called, None, task=again)
    load = f"{FAST}\n## The load\n\nOne page a day.\n"
    grown = waits.asked(again, later, waits.CHANGED, "mark")
    sent(called, load, task=grown)
    paths = [copy_of(called, qid_of(task)) for task in (first, again, grown)]
    assert len(set(paths)) == len(paths)
    assert [path.read_text(encoding="utf-8") for path in paths] == [FAST, FAST, load]


def test_the_first_wait_attaches_the_copy_of_the_question_its_answer_records(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    record = records.record("shop")
    first = holds.waiting(record, on="criteria", line="Approve.", now=NOW).task
    assert not first.questions
    drafted = sent(called, FAST, task=first)
    path = copy_of(called, clock.compact(NOW))
    assert drafted.attachments == (str(path),)
    assert path.read_text(encoding="utf-8") == FAST
    said = yes.answered_yes(first, None, NOW + timedelta(seconds=1))
    assert qid_of(said) == clock.compact(NOW)


def test_with_no_criteria_wait_the_text_goes_and_no_copy(tmp_path: Path) -> None:
    called = here_of(tmp_path)
    drafted = sent(called, FAST, task=msgspec.structs.replace(waiting(), hold=None))
    assert drafted.body.startswith(FAST)
    assert drafted.attachments == ()
    assert not (called.folder("shop") / "inbox").exists()


@pytest.mark.parametrize("text", [None, "\n  \n\n"], ids=["no file", "blank lines"])
def test_criteria_not_yet_written_leave_the_question_as_it_was(
    tmp_path: Path, text: str | None
) -> None:
    called = here_of(tmp_path)
    drafted = sent(called, text)
    assert drafted.body.startswith(":::question")
    assert "The criteria wait for your yes." in drafted.body
    assert f"]({BOARD}/tasks/shop/criteria)" in drafted.body
    assert drafted.attachments == ()
    assert not (called.folder("shop") / "inbox").exists()


def test_criteria_that_name_only_the_developer_say_that_nobody_read_them(
    tmp_path: Path,
) -> None:
    line = (
        "The personas did not read these criteria, because each names only the "
        'developer. To have them read first, answer "No, read them".'
    )
    drafted = sent(here_of(tmp_path), FAST, task=waiting(skipped=True))
    after = drafted.body.partition(QUESTION)[2]
    assert f"The criteria wait for your yes.\n\n{line}" in after
    assert "did not read" not in sent(here_of(tmp_path / "read"), FAST).body


MEANS = (
    "The footer is a template that three pages copy, so criterion 1 touches all three."
)


def test_the_grilling_stands_after_the_criteria_as_markdown_under_lems_lines(
    tmp_path: Path,
) -> None:
    obstacle = Obstacle(criteria=(1,), place="templates/footer.html:4", means=MEANS)
    grills = (
        Grill(
            number=1,
            name="fable",
            seat="claude/fable:high",
            agent="claude",
            started=NOW,
            ended=NOW,
            obstacles=(obstacle,),
            view=("- [ ] One footer template, included by the three pages.",),
        ),
        Grill(
            number=2,
            name="astra",
            seat="codex/gpt-6.2-astra:high",
            agent="codex",
            started=NOW,
            ended=NOW,
            failed="did not end within 8 minutes\n:::note",
        ),
    )
    closed = Grilling(started=NOW, digest="x", criteria=1, grills=grills)
    drafted = sent(here_of(tmp_path), FAST, task=waiting(grilling=closed))
    grilling = above(drafted.body).removeprefix(FAST).strip("\n")
    assert grilling.split("\n\n") == [
        "Fable (1) read the criteria against the code: 1 obstacle.",
        "Astra (2) failed; why is in the block below.",
        (
            "These obstacles are of the criteria before the change: nobody grilled the "
            "new text."
        ),
        "Fable (1), claude/fable:high",
        (
            f"- Criterion 1, at `templates/footer.html:4`: {MEANS}\n"
            "- Guess: - [ ] One footer template, included by the three pages."
        ),
        "Astra (2), codex/gpt-6.2-astra:high",
        "- Failed: did not end within 8 minutes\n\\:::note",
    ]
    assert "```" not in drafted.body
    assert openers(drafted.body) == [":::question-text"]
    assert "Fable" not in sent(here_of(tmp_path / "none"), FAST).body


def test_lem_task_show_names_the_criteria_question_while_it_waits(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout, hold=world.WAITS)
    sheet = world.sheet(checkout, world.FULL)
    before = result(lem("task", "show", world.SLUG, cwd=checkout))
    assert before["criteria_question"] == clock.compact(world.EARLY)
    typed.typed(checkout, world.SLUG, "why two columns?")
    asked = result(lem("task", "show", world.SLUG, cwd=checkout))
    assert asked["criteria_question"] == clock.compact(world.EARLY)
    again = typed.unchanged(checkout, world.SLUG)
    renewed = result(lem("task", "show", world.SLUG, cwd=checkout))
    assert renewed["criteria_question"] == qid_of(world.read(checkout).task)
    assert renewed["criteria_question"] != asked["criteria_question"]
    approve.approved(
        checkout, world.SLUG, approve.Asked(by="owner", path=sheet, shown=again.shown)
    )
    after = result(lem("task", "show", world.SLUG, cwd=checkout))
    assert after["criteria_question"] is None
