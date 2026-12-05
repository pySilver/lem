"""No text the owner reads tells him to type a row that left his table of `/lem`: no page of docs/
(but the plans and the rulings, which keep what was), no file of landing/ and no line of README.md
names `/lem plan`, `/lem build`, `/lem read`, `/lem set`, `/lem serve peers` or `/lem serve stop`
(`docs/plans/2026-12-05-fewer-lem-commands.md`, criterion 7). His plain words reach each of them;
`/lem serve tailscale`, `/lem serve join` and `/lem serve leave` stay rows."""

import re

from lem.kernel import paths

ROOT = paths.root()
# The folders of docs/ that may quote a command that left: a plan and a ruling keep its history.
KEPT = frozenset(("plans", "rulings"))
# A removed row as a whole word: `/lem settings` and `/lem serve stopped` are no row of these.
REMOVED = re.compile(r"/lem (?:plan|build|read|set|serve peers|serve stop)\b")


def owner_texts() -> list[str]:
    """Each file the owner reads, by its path from the root: the pages of docs/ outside the kept
    folders, each file of landing/, and README.md."""
    docs = ROOT / "docs"
    pages = [
        page
        for page in docs.rglob("*.md")
        if page.relative_to(docs).parts[0] not in KEPT
    ]
    landing = [one for one in (ROOT / "landing").rglob("*") if one.is_file()]
    return [
        str(one.relative_to(ROOT))
        for one in sorted([*pages, *landing, ROOT / "README.md"])
    ]


def named_rows(relative: str) -> list[str]:
    """Each line of the file that names a removed row, with its file and its number."""
    try:
        text = (ROOT / relative).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return []
    return [
        f"{relative}:{number}: {line.strip()}"
        for number, line in enumerate(text.splitlines(), start=1)
        if REMOVED.search(line)
    ]


def test_no_page_of_the_docs_the_landing_page_or_the_readme_names_a_removed_row() -> (
    None
):
    texts = owner_texts()
    assert "docs/index.md" in texts
    assert "docs/tickets.md" in texts
    assert "landing/index.html" in texts
    assert "README.md" in texts
    found = [line for relative in texts for line in named_rows(relative)]
    assert found == []


def test_the_pattern_finds_each_removed_row_and_none_that_stays() -> None:
    for gone in (
        "/lem plan the export",
        "/lem build",
        "/lem read ABC-12",
        "/lem set local reviewer x",
        "/lem serve peers",
        "/lem serve stop",
    ):
        assert REMOVED.search(gone), gone
    for kept in (
        "/lem serve tailscale",
        "/lem serve join HOST",
        "/lem serve leave HOST",
        "/lem serve restart",
        "/lem settings",
        "/lem <request>, plan only",
        "/lem new ABC-12",
    ):
        assert not REMOVED.search(kept), kept
