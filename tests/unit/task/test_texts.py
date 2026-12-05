"""What the stage texts of a task's shape hand to its commands."""

from lem.kernel import paths

NEW = paths.root() / "skills" / "lem" / "stages" / "new.md"


def test_a_plan_asked_for_opens_with_plan_only_and_his_words() -> None:
    """His words that ask for a plan only open the task with `--plan-only` and his words as the
    ask, with no `/lem plan` of their own (`docs/plans/2026-12-05-fewer-lem-commands.md`,
    criterion 2); the lead's brief carries no stop of its own, since the record does."""
    text = NEW.read_text(encoding="utf-8")
    opens = [
        line.strip()
        for line in text.splitlines()
        if line.strip().startswith("lem task open")
    ]
    planned = [line for line in opens if "--plan-only" in line]
    assert planned == ['lem task open SLUG --ask "THE OWNER\'S WORDS" --plan-only']
    assert "/lem plan" not in " ".join(opens)
    assert '"plan only"' in text
    assert "stop after the plan: no" not in text
