"""The rulings the owner's texts hold in one place (`docs/rulings/history.md`, "Kept in one place"):
each is still in the text and the place the ruling names."""

import re
from typing import TYPE_CHECKING

from lem.kernel import paths

if TYPE_CHECKING:
    from pathlib import Path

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
    corrections = row("commands.md", "`drop`, `hold-merge`")
    assert "`stages/correct.md`" in corrections
    tables = [*rows("SKILL.md"), *rows("commands.md")]
    assert not [line for line in tables if "`go-alone`" in line]
    assert not [line for line in tables if line.startswith("| `busy`")]
    correct = text("stages/correct.md")
    word = correct[
        correct.index("## A word to go alone") : correct.index(
            "## His word for the standard track"
        )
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


def test_a_helper_starts_from_plain_words() -> None:
    helper = row("commands.md", "a helper")
    assert "Plain words start one too, with or without `/lem`" in helper
    assert "Never a page for this." in text("SKILL.md")
