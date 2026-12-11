"""Each text for agents stays at or under its ceiling, two times its soft limit
(`docs/plans/2026-12-07-word-limits-are-soft.md`, criteria 1 and 2).

`tests/words.py` counts the texts, reads `word_limits.toml` beside this file and gives the
findings. Each line of the table is a soft limit, and so is its `total`: a text over its limit and
at or under two times it passes, and so does a sum over the total and at or under two times it;
the landing level's last line names such a text when the task changed it. A line or the total goes
up only on the owner's word (`docs/rulings/rulings.md`, "The plan, the build and the tests"); a
new text's line at its count, and the removal of a removed text's line, need no word of his.

The check fails for a text past its ceiling, a text with no limit, a limit with no text and a sum
past the ceiling of the total, with one message for each kind. The cases on a tree in a temporary
folder hold each message and the soft band; the case on the real tree holds the table against the
checkout.
"""

from pathlib import Path

from words import counts, findings, table

ROOT = Path(__file__).resolve().parents[3]


def test_each_text_for_agents_is_within_its_ceiling_and_the_total() -> None:
    assert findings(counts(ROOT), table(ROOT)) == []
