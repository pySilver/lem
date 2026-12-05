"""The owner's table of `/lem` commands is short: his plain words reach what the rows `plan`,
`build`, `read`, `set global`, `set local`, `serve peers` and `serve stop` did
(`docs/plans/2026-12-05-fewer-lem-commands.md`, criterion 1)."""

import re

from lem.kernel import paths

SKILL = paths.root() / "skills" / "lem" / "SKILL.md"
# The words that left the table: none is a row of its own any more.
REMOVED = (
    "plan",
    "build",
    "read",
    "set global",
    "set local",
    "serve peers",
    "serve stop",
)
# A word in backticks, its arguments after its first space or `<` left out.
WORD = re.compile(r"`([^`]+)`")


def subcommands() -> list[str]:
    """The first cell of each row of the table under "## Subcommands"."""
    text = SKILL.read_text(encoding="utf-8")
    part = text.split("\n## Subcommands\n", 1)[1].split("\n## ", 1)[0]
    lines = [line for line in part.splitlines() if line.startswith("| ")]
    return [line.split(" | ", 1)[0].removeprefix("| ") for line in lines[2:]]


def words_of(cell: str) -> set[str]:
    """The commands a cell names: each word in backticks, without its arguments."""
    named = (word.split(" <", 1)[0].split(" [", 1)[0] for word in WORD.findall(cell))
    return {re.sub(r" [A-Z]+( [A-Z]+)*$", "", word) for word in named}


def test_the_table_keeps_new_land_and_status_and_has_no_row_for_the_seven_words() -> (
    None
):
    named = set().union(*(words_of(cell) for cell in subcommands()))
    assert {"new", "land", "status"} <= named
    assert named.isdisjoint(REMOVED), sorted(named & set(REMOVED))


def test_the_frontmatter_lists_no_removed_subcommand() -> None:
    head = SKILL.read_text(encoding="utf-8").split("\n---\n", 1)[0]
    listed = head.split(" or `/lem` followed by", 1)[0]
    for word in ("plan", "build", "set"):
        assert f"`{word}`" not in listed
