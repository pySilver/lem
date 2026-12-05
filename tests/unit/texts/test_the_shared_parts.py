"""`skills/lem/SKILL.md` keeps only what every stage needs
(`docs/plans/2026-12-05-instruction-files-get-smaller.md`, criteria 1 to 3).

Of "Where a task keeps its state" it keeps the status table, the hold table and the paragraph a
session reads after a compaction, and it has no part "The board". Each other fact of the two parts
is in the one file that writes or reads it: the task's files in the stage, prompt or skill that
writes them, the board in `stages/status.md`. Every pointer to a moved part names the file where
the part is now, so no agent and no test looks for it in `SKILL.md`.

A real task is what tests that a session finds each fact where it stands; these cases hold where
each one is written.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILL = ROOT / "skills/lem"
HISTORY = ROOT / "docs/rulings/history.md"
# The task's files the part "Where a task keeps its state" once listed, one line each.
MOVED = (
    "task.json",
    "sessions.jsonl",
    "task.md",
    "session.md",
    "handoff.md",
    "talk.md",
    "interview-notes.md",
    "ask/",
    "criteria-read.md",
    "scout.md",
    "grilling/",
    "investigation.md",
    "directions.md",
    "outside.md",
    "criteria.md",
    "criteria-change.md",
    "brief.md",
    "report.md",
    "breaker-N.md",
    "reports/",
)
# The board's four views and their keys, as the board names them.
VIEWS = ('"Tasks"', '"Waits for you"', '"Backlog"', '"Activity"')
ENTRY = "- **A decision of the plan does not hold the task"


def lines(name: str) -> list[str]:
    return (SKILL / name).read_text(encoding="utf-8").splitlines()


def said(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def entry(start: str) -> str:
    """The bullet of `docs/rulings/history.md` that starts with START, its lines joined."""
    found: list[str] = []
    for line in HISTORY.read_text(encoding="utf-8").splitlines():
        if found and not line.startswith("  "):
            break
        if found or line.startswith(start):
            found.append(line.strip())
    assert found, start
    return " ".join(found)


def test_the_skill_has_no_part_the_board() -> None:
    assert not [line for line in lines("SKILL.md") if line.startswith("## The board")]


def test_the_skill_keeps_the_two_tables_and_the_compaction() -> None:
    skill = lines("SKILL.md")
    assert "## Where a task keeps its state" in skill
    assert [line for line in skill if line.startswith("| `owner` |")]
    assert [line for line in skill if line.startswith("| `blocked` |")]
    assert "Nothing else keeps a task's place." in said(SKILL / "SKILL.md")


def test_the_skill_lists_none_of_the_tasks_files() -> None:
    listed = [
        line
        for line in lines("SKILL.md")
        for name in MOVED
        if line.startswith(f"- `{name}`")
    ]
    assert not listed
    skill = said(SKILL / "SKILL.md")
    assert "lem task span SLUG scout" not in skill
    assert "`ticket.owed`" not in skill


def test_the_interview_writes_the_scouts_report() -> None:
    assert "write it word for word into `scout.md`" in said(
        SKILL / "stages/interview.md"
    )


def test_the_status_opens_the_board_it_holds() -> None:
    status = said(SKILL / "stages/status.md")
    assert 'Open the board first (this file, "The board").' in status
    assert "## The board" in lines("stages/status.md")
    assert "lem board # the board of all tasks" in status
    assert "lem board --task SLUG # the board of one task" in status
    assert "four views (keys T, W, B and A)" in status
    assert all(view in status for view in VIEWS)


def test_each_trackers_skill_names_an_unknown_holder() -> None:
    for tracker in ("lem-linear", "lem-github"):
        assert "`ticket.holder_unknown`" in said(ROOT / "skills" / tracker / "SKILL.md")


def test_the_sessions_brief_names_the_task_directory() -> None:
    assert "`lem task dir SLUG`" in said(SKILL / "prompts/session.md")


def test_the_history_names_the_hold_owner_and_where_the_board_is() -> None:
    hold = entry(ENTRY)
    assert "`owner` keeps what has no options" in hold
    assert '("Where a task keeps its state", the row `owner`)' in hold
    assert not re.search(r"\bheld\b", hold)
    board = entry("- **The board is served, and the server draws it.**")
    assert '`skills/lem/stages/status.md` ("The board")' in board
