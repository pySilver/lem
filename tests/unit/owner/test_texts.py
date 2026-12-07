"""The rulings the owner's texts hold in one place (`docs/rulings/history.md`, "Kept in one place"):
each is still in the text and the place the ruling names."""

import re
from pathlib import Path

import msgspec
import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import MOMENT, record
from lem.kernel import paths
from lem.records.journal.task import StateNoted, Summary
from lem.records.tickets import Ticket
from lem.records.work import Investigation
from lem.store import tasks
from unit.task.spaces import made, result, workspace
from unit.task.spaces import rows as task_rows

SKILL = paths.root() / "skills" / "lem"


def text(name: str) -> str:
    return " ".join((SKILL / name).read_text(encoding="utf-8").split())


def rows(name: str) -> list[str]:
    return [
        line
        for line in (SKILL / name).read_text(encoding="utf-8").splitlines()
        if line.startswith(("| `", "| a helper", "| bare"))
    ]


def row(name: str, head: str) -> str:
    found = [line for line in rows(name) if line.startswith(f"| {head}")]
    assert len(found) == 1, (head, found)
    return found[0]


# The commands and fields that moved a task away from him or back, gone with the one contract
# (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 6).
REMOVED = re.compile(
    r"/lem im-away|/lem im-back|\blem owner\b|lem task alone|lem task with-me|/lem go-alone"
    r"|/lem with-me|/lem busy\b|/lem back\b|guesses_due|criteria_his|alone_by|goes-alone-guess"
)
WORDS = re.compile(r'"(?:go alone|go alone, plan only|with me|busy|back)"')
# The texts that may name one of his old words, each to say that it moves no task.
NAMES_A_WORD = {
    "stages/correct.md",
    "stages/new.md",
    "harness/claude-code/ask-owner.md",
}


def agents_texts() -> list[Path]:
    """Every text for agents: the skills and the builder's standing rules."""
    return [*SKILL.parent.rglob("*.md"), *(SKILL.parents[1] / "agents").rglob("*.md")]


def test_no_text_for_agents_moves_a_task_by_a_word_and_go_alone_gets_one_answer() -> (
    None
):
    """Criterion 5 of the one contract: no text for agents names a removed command or field,
    or one of his old words but to say that it moves no task; `stages/correct.md` gives the
    one answer to his "go alone", and his words on a task are subcommands."""
    named = [
        path.relative_to(SKILL.parents[1])
        for path in agents_texts()
        if REMOVED.search(path.read_text(encoding="utf-8"))
    ]
    assert named == []
    worded = {
        path.relative_to(SKILL).as_posix()
        for path in SKILL.rglob("*.md")
        if WORDS.search(path.read_text(encoding="utf-8"))
    }
    assert worded <= NAMES_A_WORD
    assert not (SKILL / "stages" / "away.md").exists()
    corrections = row("SKILL.md", "`be-careful`, `standard-track`, `drop`")
    assert "`stages/correct.md`" in corrections
    assert not [line for line in rows("SKILL.md") if "`go-alone`" in line]
    assert not [line for line in rows("SKILL.md") if line.startswith("| `busy`")]
    correct = text("stages/correct.md")
    word = correct[
        correct.index("## A word to go alone") : correct.index("## standard-track")
    ]
    assert (
        "a task is autonomous only from its open, with /lem new WORDS --auto." in word
    )
    assert "the task and its question stay as they are" in word
    assert "a reply like any other" in word


def bullet(rulings: str, head: str) -> str:
    """The bullet of the rulings whose bold sentence starts with `head`, its lines joined."""
    found = [one for one in rulings.split("\n- ") if one.startswith(f"**{head}")]
    assert len(found) == 1, (head, found)
    return " ".join(found[0].split())


def test_the_rulings_state_the_one_contract_and_drop_the_five_words() -> None:
    """Criterion 8 of `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`: the
    rulings state that a task runs with him or autonomously from its open, the bullets that named
    "go alone", "with me", "busy", "back" and the pick by time lose them, the autonomous line
    comes before green or not green, each with his day; and `SKILL.md` says it once."""
    rulings = (SKILL.parents[1] / "docs" / "rulings" / "rulings.md").read_text(
        encoding="utf-8"
    )
    flat_rulings = " ".join(rulings.split())
    for gone in (
        "go alone",
        "with me",
        '"busy"',
        '"back"',
        "sent alone",
        "pick by time",
    ):
        assert gone not in flat_rulings, gone
    one = bullet(rulings, "A task runs with him, or autonomously from its open")
    assert "`--auto`" in one
    assert "a night's task is one" in one
    assert "not at any point" in one
    green = bullet(rulings, "Most requests have an interview")
    assert green.index("a task ran without him from its start") > green.index(
        "green or not green first"
    )
    changed = (
        "A task runs with him, or autonomously from its open",
        "Most requests have an interview",
        "One Lem for one repository",
        "Lem knows no machines",
        "In an interview, when each acceptance criterion names only the developer",
        "After he changes the criteria, he approves the changed criteria again",
        "An autonomous task is never merged by an agent",
        "A step that destroys something while the build runs",
        "A question of a task has one place",
    )
    for head in changed:
        assert bullet(rulings, head).endswith("2026-12-07)"), head
    skill = text("SKILL.md")
    assert skill.count("only its open decides it") == 1
    assert "A task that ran without him is merged as any other" not in skill


def test_his_words_to_see_a_ticket_open_no_task_and_write_nothing_to_it() -> None:
    """His words that ask to see one ticket take the tracker's "read" in place of a row of
    their own (`docs/plans/2026-12-05-fewer-lem-commands.md`, criterion 4)."""
    skill = text("SKILL.md")
    seen = skill[skill.index("**A ticket to see.**") : skill.index("**A seat.**")]
    assert '"show me MBZ-12"' in seen
    assert "open no task" in seen
    assert "nothing is written to the ticket" in seen
    assert 'its "read"' in seen


def test_a_correction_that_names_no_task_outside_its_session_asks_first() -> None:
    """Outside a task's session, `/lem drop` after a talk about one task gets the one question
    with that task as the guess, and nothing runs before his answer
    (`docs/plans/2026-12-05-fewer-lem-commands.md`, criterion 5)."""
    correct = text("stages/correct.md")
    which = correct[
        correct.index("**Which task.**") : correct.index("**Where it runs.**")
    ]
    assert "say which task you took in your answer" not in which
    assert "the one question" in which
    assert '"Drop gift-note-in-export? (y/n)"' in which
    assert "Nothing runs before his answer" in which


def test_this_machine_alone_gets_the_seats_question_and_writes_no_home_file() -> None:
    """His "this machine" fits both places of a seat, so it gets the one question with this
    repository as the guess; only words of every repository write the home file
    (`docs/plans/2026-12-05-fewer-lem-commands.md`, criteria 4 and 5)."""
    skill = text("SKILL.md")
    seat = skill[skill.index("**A seat.**") : skill.index("**The joined computers.**")]
    home_words = seat.index("VALUE --local`")
    home = seat[home_words : seat.index("seats.NAME VALUE --home")]
    assert '"every repository"' in home
    assert '"this machine"' not in home
    assert '"this machine" alone' in seat


def test_a_helper_starts_from_plain_words() -> None:
    helper = row("SKILL.md", "a helper")
    assert "Plain words start one too, with or without `/lem`" in helper
    assert "Never a page for this." in text("SKILL.md")


def test_what_waits_is_one_list_and_the_status_only_reads() -> None:
    status = row("SKILL.md", "bare `/lem`, `status`")
    assert status.startswith(
        "| bare `/lem`, `status` | the one list of what waits for the owner"
    )
    assert "and the status only reads" in text("stages/status.md")
    assert "lem waiting" in text("stages/status.md")


def test_status_names_the_field_and_step_for_an_unpaid_ticket(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    ticket = Ticket(tracker="github", id="#42", repo="o/r")
    made(where, "gift-note", status="dropped", ticket=ticket)
    shown = result(lem("task", "show", "gift-note", cwd=tmp_path))
    ticket = shown["ticket"]
    assert ticket["owed"] == ["dropped"]
    field = "ticket.owed"
    status = text("stages/status.md")
    assert f"`{field}`" in status
    assert "`lem issue STEP SLUG`" in status
    assert "`drop` for `dropped`" in status


def test_status_reads_an_ended_tasks_answer_from_its_investigation(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    slug = "colored-label"
    answer = "The label gets its color from the theme."
    investigation = Investigation(kind="question", call="answer", line=answer)
    made(where, slug, status="shaping", investigation=investigation)
    folder = Path(result(lem("task", "dir", slug, cwd=tmp_path))["folder"])
    report = folder / "investigation.md"
    report.write_text(f"# Investigation\n\n## Cause\n{answer}\n", encoding="utf-8")
    moved = result(
        lem("task", "move", slug, "answered", "--line", answer, cwd=tmp_path)
    )
    assert moved["status"] == "answered"
    (ended,) = task_rows(lem("task", "list", "--ended", cwd=tmp_path))
    assert (ended["slug"], ended["status"]) == (slug, "answered")
    assert answer not in str(ended)
    assert answer in report.read_text(encoding="utf-8")
    status = text("stages/status.md")
    assert "`lem task list --ended`" in status
    assert "read `investigation.md`" in status
    assert "`lem task dir SLUG`" in status


@pytest.mark.parametrize("kept", [True, False], ids=["investigation", "state-line"])
def test_status_names_the_answer_kept_after_the_report_is_gone(
    tmp_path: Path, *, kept: bool
) -> None:
    where = workspace(tmp_path)
    slug = "colored-label"
    answer = "The label gets its color from the theme."
    investigation = Investigation(kind="question", call="answer", line=answer)
    last = StateNoted(at=MOMENT, status="answered", line=answer)
    summary = Summary(
        at=MOMENT,
        statuses=("answered",),
        last_state=last,
        first=MOMENT,
        last=MOMENT,
        entries=1,
    )
    made = record(
        slug, status="answered", investigation=investigation if kept else None
    )
    tasks.create(where.state, replace(made, journal=(summary,)))
    folder = Path(result(lem("task", "dir", slug, cwd=tmp_path))["folder"])
    assert not (folder / "investigation.md").exists()
    stored = msgspec.json.decode((folder / "task.json").read_bytes())
    if kept:
        assert stored["task"]["investigation"]["line"] == answer
    else:
        assert stored["journal"][0]["last_state"]["line"] == answer
    status = text("stages/status.md")
    assert "`task.json`" in status
    assert "`task.investigation.line`" in status
    assert "`last_state.line`" in status


def test_the_holds_keep_what_has_no_options_and_a_block_leaves_no_document() -> None:
    owner = row("SKILL.md", "`owner`")
    assert "no choice of a build waits for him" in owner
    blocked = row("SKILL.md", "`blocked`")
    assert (
        "its one line names what to do and it leaves no breaker's document" in blocked
    )


def test_the_size_of_a_change_decides_its_path() -> None:
    said = text("SKILL.md")
    assert "The fast track is for one plain change" in said
    assert "Every other request takes the standard track" in said
