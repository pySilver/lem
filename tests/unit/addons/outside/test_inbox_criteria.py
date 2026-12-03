"""The criteria that wait for the owner's yes, in the task's Inbox thread: their own text above
the question in one code fence that always closes, cut with its count and where the whole text
is when long, no file attached, no line of them read as the Inbox's own, and the link to the
task's Criteria tab."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes import records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import criteria, source
from lem.addons.inbox.prepare import prepare
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner.looks import Look, Row, Session
from lem.records.criteria import Criteria
from lem.records.grilling import Grill, Grilling, Obstacle
from lem.records.holds import OwnerHold
from lem.store.places import Workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.messages import Payload

NOW = clock.now()
BOARD = "https://board.test.invalid/mac/shop"
FAST = """## Acceptance criteria

Size: small, because one word of the footer changes.

1. The footer says "Terms and Conditions": the home page shows that text under the links.
   - test: `pytest tests/test_footer.py`
"""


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


def sent(
    called: Here,
    text: str | None,
    *,
    skipped: bool = False,
    grilling: Grilling | None = None,
    link: str | None = BOARD,
) -> Payload:
    """The question of the criteria of `shop`, with `text` as its `criteria.md`, the
    personas' read skipped when `skipped` says so, the grilling `grilling`, and the board at
    `link` (None while its door is closed)."""
    if text is not None:
        (called.folder("shop") / "criteria.md").write_text(text, encoding="utf-8")
    record = records.record("shop")
    hold = OwnerHold(on="criteria", line="The criteria wait for your yes.", since=NOW)
    criteria = Criteria(skip="yes", skip_at=NOW) if skipped else record.task.criteria
    criteria = msgspec.structs.replace(criteria, grilling=grilling)
    task = msgspec.structs.replace(record.task, hold=hold, criteria=criteria)
    row = Row(kind="criteria", key="held:shop", task="shop", since=NOW)
    found = source.RowFacts(
        row=row,
        look=Look(
            record=msgspec.structs.replace(record, task=task),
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


def outside_the_fence(body: str) -> str:
    """What the body holds after the one code fence it opens with, which must close."""
    fence, _, rest = body.partition("markdown\n")
    assert fence and set(fence) == {"`"}, body[:40]
    inside, closed, after = rest.partition(f"\n{fence}\n")
    assert closed, "the fence of the criteria does not close"
    assert f"\n{fence}" not in inside
    return after.lstrip("\n")


def test_the_fast_tracks_criterion_stands_above_its_question_with_the_tab_link(
    tmp_path: Path,
) -> None:
    drafted = sent(here_of(tmp_path), FAST)
    assert FAST.strip() in drafted.body.split(":::question", 1)[0]
    after = outside_the_fence(drafted.body)
    assert after.startswith(":::question-text\nApprove the criteria of shop?")
    assert f"]({BOARD}/tasks/shop/criteria)" in drafted.body
    assert drafted.attachments == ()


def test_with_the_door_closed_the_criteria_link_no_board_and_say_how_to_open_its_door(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    closed = sent(called, FAST, link=None)
    assert "127.0.0.1" not in closed.body
    assert "localhost" not in closed.body
    assert "](" not in outside_the_fence(closed.body)
    last = closed.body.rsplit("\n\n", 1)[-1]
    assert last.startswith("The board's door to the tailnet is closed")
    assert "\n" not in last
    assert "`/lem serve tailscale`" in last
    opened = sent(called, FAST)
    assert opened.body.endswith(
        f"[Open the task on the board]({BOARD}/tasks/shop/criteria)"
    )
    assert "tailnet is closed" not in opened.body


def test_long_criteria_show_their_first_lines_with_the_count_and_attach_nothing(
    tmp_path: Path,
) -> None:
    long = "\n".join(f"{number}. Criterion {number} holds." for number in range(1, 81))
    drafted = sent(here_of(tmp_path), long)
    shown = criteria.MAX_LINES
    assert f"{shown}. Criterion {shown} holds." in drafted.body
    assert f"{shown + 1}. Criterion" not in drafted.body
    after = outside_the_fence(drafted.body)
    assert after.startswith(f"The first {shown} of its 80 lines")
    assert "Criteria tab" in after
    assert drafted.attachments == ()


def test_a_load_after_line_60_stands_first_in_a_fence_of_its_own(
    tmp_path: Path,
) -> None:
    long = "\n".join(f"{number}. Criterion {number} holds." for number in range(1, 81))
    load = "90,000 orders a month; an export of one month still ends in a minute."
    drafted = sent(here_of(tmp_path), f"{long}\n\n## The load\n\n{load}\n")
    assert drafted.body.startswith(f"```markdown\n## The load\n\n{load}\n```\n")
    after = outside_the_fence(drafted.body)
    assert after.startswith("```markdown\n1. Criterion 1 holds.")
    assert "80. Criterion" not in after


CHART = "```mermaid\nflowchart LR\n  a --> b\n```"
RISKS = {
    "a fence the cut divides": "\n".join(
        ["## Acceptance criteria", "", "Size: full, because it grows."]
        + [f"{number}. Criterion {number} holds." for number in range(1, 57)]
        + CHART.splitlines()
    ),
    "a question block": f"{FAST}\n:::question\nNot a question of Lem's\n\n- [ ] Yes\n:::\n",
    "a choice line": f"{FAST}\n- [ ] Drop the column\n- [x] Keep it\n",
    "a recommended line": f"{FAST}\nRecommended: Drop the column\nStopped: yes\n",
}


@pytest.mark.parametrize("risky", RISKS.values(), ids=RISKS.keys())
def test_no_line_of_the_criteria_is_read_as_the_inboxs_own(
    tmp_path: Path, risky: str
) -> None:
    drafted = sent(here_of(tmp_path), risky)
    after = outside_the_fence(drafted.body)
    assert after.count(":::question") == 1
    assert ":::question-text\nApprove the criteria of shop?" in after
    assert "- [ ]" not in after
    assert "Recommended:" not in after
    assert drafted.attachments == ()


def test_criteria_not_yet_written_leave_the_question_as_it_was(tmp_path: Path) -> None:
    drafted = sent(here_of(tmp_path), None)
    assert drafted.body.startswith(":::question")
    assert "The criteria wait for your yes." in drafted.body
    assert f"]({BOARD}/tasks/shop/criteria)" in drafted.body


def test_criteria_that_name_only_the_developer_say_that_nobody_read_them(
    tmp_path: Path,
) -> None:
    line = (
        "The personas did not read these criteria, because each names only the "
        'developer. To have them read first, answer "No, read them".'
    )
    drafted = sent(here_of(tmp_path), FAST, skipped=True)
    after = outside_the_fence(drafted.body)
    assert after.startswith(":::question-text\nApprove the criteria of shop?")
    assert f"The criteria wait for your yes.\n\n{line}" in after
    assert "did not read" not in sent(here_of(tmp_path / "read"), FAST).body


MEANS = (
    "The footer is a template that three pages copy, so criterion 1 touches all three."
)


def test_the_grilling_stands_after_the_criteria_and_what_the_agents_wrote_is_fenced(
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
            failed="did not end within 8 minutes",
        ),
    )
    closed = Grilling(started=NOW, digest="x", criteria=1, grills=grills)
    drafted = sent(here_of(tmp_path), FAST, grilling=closed)
    after = outside_the_fence(drafted.body)
    grilling, question = after.split(":::question-text\n", 1)
    assert grilling.split("\n\n")[:3] == [
        "Fable (1) read the criteria against the code: 1 obstacle.",
        "Astra (2) failed; why is in the block below.",
        (
            "These obstacles are of the criteria before the change: nobody grilled the "
            "new text."
        ),
    ]
    assert (
        "```text\nFable (1), claude/fable:high\n"
        f"  Criterion 1, at templates/footer.html:4: {MEANS}\n"
        "  Guess: - [ ] One footer template, included by the three pages.\n"
        "Astra (2), codex/gpt-6.2-astra:high\n"
        "  Failed: did not end within 8 minutes\n```"
    ) in grilling
    assert question.startswith("Approve the criteria of shop?\n\nThe criteria wait")
    assert "- [ ]" not in question
    assert "Fable" not in sent(here_of(tmp_path / "none"), FAST).body
