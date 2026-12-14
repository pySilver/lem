"""The word counts of the texts for agents and of the guides, and what the table of their limits
makes of them.

The texts for agents are every `.md` file under `skills/lem/` and `agents/`, found by a glob of
the checkout, so a scratch file left there counts too. The guides are the pages of the site's nav
in `zensical.toml`, which `sentences.pages` reads for the 25-word note too. A word is what a
whitespace split gives, the count of `wc -w`. `tests/unit/texts/word_limits.toml` holds each
text's soft limit by its path, and `total`, the sum of the limits when the table was written; its
table `[guides]` holds each guide page's soft line by its path, 800 or the page's count on the
base when that is higher, and its own `total`, the sum of the guides' counts when the table was
written. The ceiling of a limit, and of a total, is two times it: the owner's word of 2026-12-07
(`docs/rulings/rulings.md`, "The plan, the build and the tests") for the texts for agents, and of
2026-12-14 for the guides ("The README, the guides and the logo").

`findings` gives what fails the word-count test of `tests/unit/texts/test_word_counts.py` for the
texts for agents: a text past its ceiling, a text with no limit, a limit with no text and a sum
past the ceiling of the total. `guide_findings` gives the same for the guides: a page past its
ceiling, a page of the nav with no line, a line with no page and a sum past the ceiling of the
guides' total. `soft` gives what passes but is over its limit, the soft band, of either, which the
landing level names on its last line. It reads only the root it is given, so the test entry and a
test case both import it (each puts `tests/` first on `sys.path`).
"""

import tomllib
from dataclasses import dataclass
from typing import TYPE_CHECKING

from sentences import pages

if TYPE_CHECKING:
    from pathlib import Path

# The table, by its path from the root of a checkout.
TABLE = "tests/unit/texts/word_limits.toml"
FOLDERS = ("skills/lem", "agents")
TOTAL = "total"
# The table of the guides' lines inside TABLE, after the lines of the texts for agents.
GUIDES = "guides"
# The ceiling of a limit or of the total, in times the limit: the owner's word of 2026-12-07.
TIMES = 2
# The line of a guide page whose count is under it: the owner's aim of under 800 words a page
# (docs/rulings/rulings.md, "The README, the guides and the logo", 2026-11-22).
AIM = 800
NAMED = f"`{TABLE}`"
NAMED_GUIDES = f"`[{GUIDES}]` of {NAMED}"
# What a landing's last line calls the sum of each kind of text.
ALL_AGENT_TEXTS = "all texts for agents"
ALL_GUIDES = "all guides"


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
    order of the counts, and the sum of all texts when it is over the total and at or under two
    times it (None otherwise); `name` is what a landing's last line calls that sum."""

    texts: dict[str, Over]
    total: Over | None
    name: str = ALL_AGENT_TEXTS


def counts(root: Path) -> dict[str, int]:
    """Each text for agents under ROOT, by its path from ROOT, with its count of words."""
    texts = sorted(path for folder in FOLDERS for path in (root / folder).rglob("*.md"))
    return {
        str(path.relative_to(root)): len(path.read_text(encoding="utf-8").split())
        for path in texts
    }


def guide_counts(root: Path) -> dict[str, int]:
    """Each guide page of ROOT, a page of the site's nav, by its path from ROOT, with its count
    of words, in the nav's order."""
    return {
        path: len((root / path).read_text(encoding="utf-8").split())
        for path in pages(root)
    }


def table(root: Path) -> dict[str, int]:
    """The table of ROOT for the texts for agents: each text's limit by its path, and `total`."""
    return {name: limit for name, limit in read(root).items() if name != GUIDES}


def guide_table(root: Path) -> dict[str, int]:
    """The table `[guides]` of ROOT: each guide page's line by its path, and `total`."""
    return read(root)[GUIDES]


def read(root: Path) -> dict:
    """The whole table of ROOT, the guides' table in it."""
    return tomllib.loads((root / TABLE).read_text(encoding="utf-8"))


def findings(found: dict[str, int], limits: dict[str, int]) -> list[str]:
    """What fails the test for the texts for agents: a text past its ceiling, a text with no
    limit, a limit with no text, and a sum of the counts past the ceiling of the total, one
    message each."""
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


def guide_findings(found: dict[str, int], limits: dict[str, int]) -> list[str]:
    """What fails the test for the guides: a page past its ceiling, a page of the nav with no
    line, a line with no page of the nav, and a sum of the counts past the ceiling of the
    guides' total, one message each. A new page takes its line at `AIM` or at its count when
    that is higher, and no other line changes: the guides' total holds the words that moved."""
    lines = {name: limit for name, limit in limits.items() if name != TOTAL}
    messages = [
        f"{name} has {count:,} words, over its ceiling of {TIMES * lines[name]:,}, two times "
        f"its soft line of {lines[name]:,}: remove words from the page: only the owner raises "
        f"a line in {NAMED_GUIDES}"
        for name, count in found.items()
        if name in lines and count > TIMES * lines[name]
    ]
    messages.extend(
        f"{name} is a page of the site's nav with no line, at {count:,} words: add its line "
        f'"{name}" = {max(AIM, count)} to {NAMED_GUIDES}'
        for name, count in found.items()
        if name not in lines
    )
    messages.extend(
        f"{name} has a line of {limit:,} and is no page of the site's nav: remove its line "
        f"from {NAMED_GUIDES}"
        for name, limit in lines.items()
        if name not in found
    )
    words = sum(found.values())
    if words > TIMES * limits[TOTAL]:
        messages.append(
            f"the guides have {words:,} words, over the ceiling of {TIMES * limits[TOTAL]:,}, "
            f"two times their total of {limits[TOTAL]:,}: remove words from the guides: only "
            f"the owner raises the total in {NAMED_GUIDES}"
        )
    return messages


def soft(
    found: dict[str, int], limits: dict[str, int], name: str = ALL_AGENT_TEXTS
) -> Band:
    """The soft band of the counts FOUND against the table LIMITS, the texts for agents' or the
    guides', whose sum a landing's last line calls NAME. A text with no limit, and a text or a
    sum past its ceiling, is in `findings` or `guide_findings` and not here."""
    texts = {
        path: Over(count, limits[path])
        for path, count in found.items()
        if path in limits and limits[path] < count <= TIMES * limits[path]
    }
    words = sum(found.values())
    total = Over(words, limits[TOTAL])
    return Band(texts, total if total.limit < words <= total.ceiling else None, name)
