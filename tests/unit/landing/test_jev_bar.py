"""The bar that Lem sends the Jev model for a defect under it (`adapters/judge_jev.py`, `bar_of`,
and `model/landing/jev_bar.py`, `condition`): a project with no builder of its own sends the
condition of rule 6 of Lem's `agents/lem-builder.md`, from the realistic input to the owner's
exception, and nothing of the sentence after it that says what makes an input realistic
(`docs/plans/2026-12-14-jev-reads-the-facts-that-limit-the-harm.md`, criterion 2)."""

from typing import TYPE_CHECKING

from lem.adapters import judge_jev

if TYPE_CHECKING:
    from pathlib import Path


def test_jev_gets_the_whole_condition_of_rule_6_and_stops_at_the_owners_exception(
    tmp_path: Path,
) -> None:
    condition, name = judge_jev.bar_of(tmp_path)
    assert name == "agents/lem-builder.md"
    assert condition is not None
    assert condition.startswith("a realistic input now confuses a user")
    assert condition.endswith("or the owner requested the item")
