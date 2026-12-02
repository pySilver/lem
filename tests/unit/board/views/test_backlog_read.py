"""The read of the backlog from a main checkout: each item with its head, its worth and
whether its place in the code is still there, and an item that cannot be read listed as
such."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from lem.board.views.backlog import head
from lem.board.views.backlog.read import REVIEWER, entry, read, where_problem
from lem.board.views.world import Place

if TYPE_CHECKING:
    from pathlib import Path

NOW = datetime(2026, 11, 25, 16, 0, tzinfo=UTC)
PLACE = Place(repo="shop", base="main", path="/work/shop")
FOLDER = "docs/backlog"


def item(checkout: Path, stem: str, head_lines: tuple[str, ...], text: str) -> str:
    """Write the item `stem` of the backlog folder; give its path."""
    path = f"{FOLDER}/{stem}.md"
    body = "\n".join(("---", *head_lines, "---", text, ""))
    (checkout / path).write_text(body, encoding="utf-8")
    return path


def test_the_board_s_backlog_has_each_item_with_its_worth_and_its_place(
    tmp_path: Path,
) -> None:
    """`main`'s `tests/lem-settings.sh` check "the board's backlog has each item with its
    worth, whether its place in the code is still there and whether git has it, and an item
    that cannot be read is listed as such", but for git, which the board does not ask."""
    checkout = tmp_path
    (checkout / FOLDER).mkdir(parents=True)
    (checkout / "app").mkdir()
    (checkout / "app/export.py").write_text("def export_rows():\n    return []\n")
    export = item(
        checkout,
        "export-drops-columns",
        ("worth: yes", "where: app/export.py:export_rows", "added: 2026-11-02"),
        "# The export drops `custom` columns\n\nA merchant does not find the gift note.",
    )
    item(
        checkout,
        "slow-report",
        ("worth: later", "where: app/report.py:monthly", "added: 2026-10-20"),
        "# The monthly report takes nine seconds",
    )
    item(
        checkout,
        "which-currency",
        ("worth: yes", "where: app/export.py:no_such_name"),
        "# Which currency rounds half up",
    )
    item(checkout, "dark-theme", ("worth: no",), "# A dark theme\n\nDecided against.")
    item(
        checkout,
        "new-from-a-landing",
        ("worth: maybe", "where: app/export.py"),
        "# A new item",
    )
    (checkout / FOLDER / "a b;c.md").write_text("")
    (checkout / FOLDER / "broken-link.md").symlink_to("moved-away.md")
    (checkout / FOLDER / "folder-item.md").mkdir()
    (checkout / FOLDER / ".md").write_text("# no item\n")
    shelved = read(checkout, PLACE, NOW)
    by = {one.key: one for one in shelved.entries}
    assert (shelved.folder, shelved.reviewer, shelved.read) == (
        FOLDER,
        ".lem/state/backlog",
        NOW,
    )
    assert sorted(by) == [
        "a b;c",
        "broken-link",
        "dark-theme",
        "export-drops-columns",
        "folder-item",
        "new-from-a-landing",
        "slow-report",
        "which-currency",
    ]
    columns = by["export-drops-columns"]
    assert (columns.title, columns.worth, columns.where_problem, columns.path) == (
        "The export drops custom columns",
        "yes",
        None,
        export,
    )
    assert (columns.added_on, columns.text) == (
        "2026-11-02",
        "A merchant does not find the gift note.",
    )
    assert by["slow-report"].where_problem == "the file is not there"
    assert by["which-currency"].where_problem == "not in the file: no_such_name"
    assert (by["dark-theme"].worth, by["dark-theme"].where) == ("no", None)
    assert by["new-from-a-landing"].worth == "maybe"
    assert by["a b;c"].title == "a b;c"
    assert by["broken-link"].bad == "No such file or directory"
    assert by["folder-item"].bad == "Is a directory"


def test_the_first_item_of_a_backlog_folder_with_no_front_matter_reads_with_its_title(
    tmp_path: Path,
) -> None:
    (tmp_path / FOLDER).mkdir(parents=True)
    (tmp_path / FOLDER / "first.md").write_text(
        "# The first item\n\nNo frontmatter at all.\n"
    )
    (first,) = read(tmp_path, PLACE, NOW).entries
    assert (first.key, first.title, first.worth) == ("first", "The first item", None)


def test_the_reviewer_s_items_are_keyed_apart_by_where_their_files_lie(
    tmp_path: Path,
) -> None:
    """An item of the state folder is the reviewer's, with the key `-STEM`; one of the
    backlog folder has its stem, even when both have the same name."""
    reviewer = tmp_path / ".lem/state/backlog"
    reviewer.mkdir(parents=True)
    (tmp_path / FOLDER).mkdir(parents=True)
    for folder in (reviewer, tmp_path / FOLDER):
        (folder / "same.md").write_text("---\nworth: later\n---\n# Same\n")
    shelved = read(tmp_path, PLACE, NOW)
    assert [(one.key, one.reviewer, one.path) for one in shelved.entries] == [
        ("same", False, f"{FOLDER}/same.md"),
        ("-same", True, f"{REVIEWER}/same.md"),
    ]
    alone = entry(tmp_path, f"{REVIEWER}/same.md", reviewer=True)
    assert (alone.key, alone.reviewer) == ("-same", True)


def test_a_head_that_is_not_yaml_is_an_item_that_says_why(tmp_path: Path) -> None:
    (tmp_path / FOLDER).mkdir(parents=True)
    (tmp_path / FOLDER / "odd.md").write_text("---\nworth: [later\n---\n# Odd\n")
    (odd,) = read(tmp_path, PLACE, NOW).entries
    assert odd.title == "odd"
    assert odd.bad and odd.bad.startswith("its head is not YAML")


def test_a_head_s_truth_values_and_days_are_the_words_written() -> None:
    parsed = head.parse(
        "---\nworth: no\nadded: 2026-11-25\n---\nText.\n# Title\nMore.\n"
    )
    assert isinstance(parsed, head.Head)
    assert (parsed.worth, parsed.added, parsed.title) == ("no", "2026-11-25", "Title")
    assert parsed.text == "Text.\n\nMore."


def test_an_item_title_comes_from_its_heading_after_front_matter() -> None:
    prefixed = "---\nworth: later\n---\n"
    titled = head.parse(f"{prefixed}# Keep `total` in the export\n\nDetails.")
    assert isinstance(titled, head.Head)
    assert titled.title == "Keep total in the export"
    assert titled.text == "Details."
    untitled = head.parse(f"{prefixed}## Details\n\nKeep the total.")
    assert isinstance(untitled, head.Head)
    assert untitled.title == ""


def test_a_place_outside_the_checkout_or_a_heading_missing_does_not_resolve(
    tmp_path: Path,
) -> None:
    (tmp_path / "AGENTS.md").write_text("# The shop\n\n## Checks\n")
    assert (
        where_problem(tmp_path, "../elsewhere.py") == "the path leaves the repository"
    )
    assert where_problem(tmp_path, "AGENTS.md:## Checks") is None
    assert (
        where_problem(tmp_path, "AGENTS.md:## Release")
        == "the heading is not in the file"
    )
    assert where_problem(tmp_path, "AGENTS.md") is None
