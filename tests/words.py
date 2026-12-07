"""The word counts of the texts for agents, and what the table of their limits makes of them.

The texts are every `.md` file under `skills/lem/` and `agents/`, found by a glob of the
checkout, so a scratch file left there counts too. A word is what a whitespace split gives, the
count of `wc -w`. `tests/unit/texts/word_limits.toml` holds each text's soft limit by its path,
and `total`, the sum of the limits when the table was written. The ceiling of a limit, and of the
total, is two times it: the owner's word of 2026-12-07 (`docs/rulings/rulings.md`, "The plan, the
build and the tests").

`findings` gives what fails the word-count test of `tests/unit/texts/test_word_counts.py`: a
text past its ceiling, a text with no limit, a limit with no text and a sum past the ceiling of
the total. `soft` gives what passes it but is over its limit, the soft band, which the landing
level names on its last line. It reads only the root it is given, so the test entry and a test
case both import it (each puts `tests/` first on `sys.path`).
"""

import tomllib
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

# The table, by its path from the root of a checkout.
TABLE = "tests/unit/texts/word_limits.toml"
FOLDERS = ("skills/lem", "agents")
TOTAL = "total"
# The ceiling of a limit or of the total, in times the limit: the owner's word of 2026-12-07.
TIMES = 2
NAMED = f"`{TABLE}`"


@dataclass(frozen=True)
class Over:
    """A count over its soft limit and at or under its ceiling, two times that limit."""

    words: int
    limit: int

    @property
    def ceiling(self) -> int:
        return TIMES * self.limit


@dataclass(frozen=True)
class Band:
    """The soft band: each text over its limit and at or under its ceiling, by its path, in the
    order of `counts`, and the sum of all texts when it is over the total and at or under two
    times it (None otherwise)."""

    texts: dict[str, Over]
    total: Over | None


def counts(root: Path) -> dict[str, int]:
    """Each text for agents under ROOT, by its path from ROOT, with its count of words."""
    texts = sorted(path for folder in FOLDERS for path in (root / folder).rglob("*.md"))
    return {
        str(path.relative_to(root)): len(path.read_text(encoding="utf-8").split())
        for path in texts
    }


def table(root: Path) -> dict[str, int]:
    """The table of ROOT: each text's limit by its path, and `total`."""
    return tomllib.loads((root / TABLE).read_text(encoding="utf-8"))


def findings(found: dict[str, int], limits: dict[str, int]) -> list[str]:
    """What fails the test: a text past its ceiling, a text with no limit, a limit with no text,
    and a sum of the counts past the ceiling of the total, one message each."""
    lines = {name: limit for name, limit in limits.items() if name != TOTAL}
    messages = [
        f"{name} has {count:,} words, over its ceiling of {TIMES * lines[name]:,}, two times "
        f"its soft limit of {lines[name]:,}: remove words from the file: only the owner raises "
        f"a limit in {NAMED}"
        for name, count in found.items()
        if name in lines and count > TIMES * lines[name]
    ]
    messages.extend(
        f"{name} is a text with no limit, at {count:,} words: add its line to {NAMED} at its "
        "count, and lower the line of each text its words came from to that text's count where "
        "the count is under the line; where the count is over the line, keep the line, since "
        "only the owner raises a limit; the test's `total` holds the sum"
        for name, count in found.items()
        if name not in lines
    )
    messages.extend(
        f"{name} has a limit of {limit:,} and no file: remove its line from {NAMED}"
        for name, limit in lines.items()
        if name not in found
    )
    words = sum(found.values())
    if words > TIMES * limits[TOTAL]:
        messages.append(
            f"the texts have {words:,} words, over the ceiling of {TIMES * limits[TOTAL]:,}, "
            f"two times the total of {limits[TOTAL]:,}: remove words from the texts: only the "
            f"owner raises the total in {NAMED}"
        )
    return messages


def soft(found: dict[str, int], limits: dict[str, int]) -> Band:
    """The soft band of the counts FOUND against the table LIMITS. A text with no limit, and a
    text or a sum past its ceiling, is in `findings` and not here."""
    texts = {
        name: Over(count, limits[name])
        for name, count in found.items()
        if name != TOTAL
        and name in limits
        and limits[name] < count <= TIMES * limits[name]
    }
    words = sum(found.values())
    total = Over(words, limits[TOTAL])
    return Band(texts, total if total.limit < words <= total.ceiling else None)
