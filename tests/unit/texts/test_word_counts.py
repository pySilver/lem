"""Each text for agents stays at or under its word limit
(`docs/plans/2026-12-06-agent-texts-hold-their-word-count.md`, criteria 1 to 4).

The texts are every `.md` file under `skills/lem/` and `agents/`, found by a glob of the
checkout, so a scratch file left there counts too. A word is what a whitespace split gives, the
count of `wc -w`. `word_limits.toml` beside this file holds each text's limit by its path, and
`total`, the sum of the limits when the table was written. A limit is a ceiling: a text under it
passes, and only the owner raises a limit or the total (`docs/rulings/rulings.md`, "The plan, the
build and the tests").

The check fails for a text over its limit, a text with no limit, a limit with no text and a sum
over the total, with one message for each kind. The cases on a tree in a temporary folder hold
each message; the case on the real tree holds the table against the checkout.
"""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TABLE = Path(__file__).with_name("word_limits.toml")
FOLDERS = ("skills/lem", "agents")
TOTAL = "total"
NAMED = "`tests/unit/texts/word_limits.toml`"


def counts(root: Path) -> dict[str, int]:
    """Each text for agents under ROOT, by its path from ROOT, with its count of words."""
    texts = sorted(path for folder in FOLDERS for path in (root / folder).rglob("*.md"))
    return {
        str(path.relative_to(root)): len(path.read_text(encoding="utf-8").split())
        for path in texts
    }


def findings(found: dict[str, int], table: dict[str, int]) -> list[str]:
    """What breaks the table: a text over its limit, a text with no limit, a limit with no text,
    and a sum of the counts over the total, one message each."""
    limits = {name: limit for name, limit in table.items() if name != TOTAL}
    messages = [
        f"{name} has {count:,} words, over its limit of {limits[name]:,}: remove words "
        f"from the file: only the owner raises a limit in {NAMED}"
        for name, count in found.items()
        if name in limits and count > limits[name]
    ]
    messages.extend(
        f"{name} is a text with no limit, at {count:,} words: add its line to {NAMED} at "
        "its count, and lower the line of each text its words came from to that text's "
        "count; the test's `total` holds the sum"
        for name, count in found.items()
        if name not in limits
    )
    messages.extend(
        f"{name} has a limit of {limit:,} and no file: remove its line from {NAMED}"
        for name, limit in limits.items()
        if name not in found
    )
    words = sum(found.values())
    if words > table[TOTAL]:
        messages.append(
            f"the texts have {words:,} words, over the total of {table[TOTAL]:,}: remove "
            f"words from the texts: only the owner raises the total in {NAMED}"
        )
    return messages


def write(root: Path, name: str, words: int) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(" ".join(["word"] * words) + "\n", encoding="utf-8")


def test_each_text_for_agents_is_within_its_limit_and_the_total() -> None:
    table = tomllib.loads(TABLE.read_text(encoding="utf-8"))
    assert findings(counts(ROOT), table) == []


def test_a_text_past_its_limit_names_the_file_its_count_and_its_limit(
    tmp_path: Path,
) -> None:
    land = "skills/lem/stages/land.md"
    write(tmp_path, land, 12_954)
    with (tmp_path / land).open("a", encoding="utf-8") as text:
        text.write("Run it twice.\n")
    assert findings(counts(tmp_path), {land: 12_954, TOTAL: 112_118}) == [
        (
            "skills/lem/stages/land.md has 12,957 words, over its limit of 12,954: remove "
            "words from the file: only the owner raises a limit in "
            "`tests/unit/texts/word_limits.toml`"
        )
    ]


def test_a_text_with_no_limit_is_named(tmp_path: Path) -> None:
    write(tmp_path, "skills/lem/stages/nap.md", 416)
    write(tmp_path, "skills/lem/stages/nap-notes.md", 40)
    table = {"skills/lem/stages/nap.md": 416, TOTAL: 112_118}
    assert findings(counts(tmp_path), table) == [
        (
            "skills/lem/stages/nap-notes.md is a text with no limit, at 40 words: add its line "
            "to `tests/unit/texts/word_limits.toml` at its count, and lower the line of each "
            "text its words came from to that text's count; the test's `total` holds the sum"
        )
    ]


def test_a_limit_whose_file_is_gone_is_named(tmp_path: Path) -> None:
    write(tmp_path, "agents/lem-builder.md", 2_434)
    table = {
        "agents/lem-builder.md": 2_434,
        "skills/lem/stages/nap.md": 416,
        TOTAL: 112_118,
    }
    assert findings(counts(tmp_path), table) == [
        (
            "skills/lem/stages/nap.md has a limit of 416 and no file: remove its line from "
            "`tests/unit/texts/word_limits.toml`"
        )
    ]


def test_texts_each_within_its_limit_fail_over_the_total(tmp_path: Path) -> None:
    write(tmp_path, "skills/lem/stages/nap.md", 400)
    write(tmp_path, "skills/lem/stages/nap-notes.md", 40)
    table = {
        "skills/lem/stages/nap.md": 416,
        "skills/lem/stages/nap-notes.md": 40,
        TOTAL: 416,
    }
    assert findings(counts(tmp_path), table) == [
        (
            "the texts have 440 words, over the total of 416: remove words from the texts: "
            "only the owner raises the total in `tests/unit/texts/word_limits.toml`"
        )
    ]
