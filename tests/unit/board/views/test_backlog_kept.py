"""The backlog that the board server keeps between its pages: read again only when an item of
either folder, or a file an item's `where` names, moved; each page gets its own minute."""

import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from lem.board.views.backlog import kept
from lem.board.views.backlog import read as backlog
from lem.board.views.world import Place

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

PLACE = Place(repo="shop", base="main", path="/work/shop")
NOW = datetime(2026, 12, 1, 18, 0, tzinfo=UTC)
TIDY = "---\nworth: later\nwhere: code.py:tidy\n---\n# Tidy the code\n"


def shop(folder: Path) -> Path:
    """A checkout with one backlog item that names a function of `code.py`."""
    (folder / "docs" / "backlog").mkdir(parents=True)
    (folder / "docs" / "backlog" / "tidy.md").write_text(TIDY, encoding="utf-8")
    (folder / "code.py").write_text("def tidy():\n    pass\n", encoding="utf-8")
    return folder


def reads(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The items read from their files, in order."""
    read: list[str] = []
    entry = backlog.entry
    monkeypatch.setattr(
        backlog,
        "entry",
        lambda *each, **named: read.append(each[1]) or entry(*each, **named),
    )
    return read


def settled(shelf: kept.Shelf, checkout: Path) -> None:
    """Two pages: the first reads the items, the second the file their `where` names."""
    shelf.read(checkout, PLACE, NOW)
    shelf.read(checkout, PLACE, NOW)


def test_a_page_with_nothing_moved_reads_no_item_and_says_its_own_minute(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = shop(tmp_path)
    read = reads(monkeypatch)
    shelf = kept.Shelf()
    first = shelf.read(checkout, PLACE, NOW)
    assert read == ["docs/backlog/tidy.md"]
    shelf.read(checkout, PLACE, NOW)
    assert read == ["docs/backlog/tidy.md"] * 2
    later = shelf.read(checkout, PLACE, NOW + timedelta(minutes=3))
    assert read == ["docs/backlog/tidy.md"] * 2
    assert later.entries == first.entries
    assert later.read == NOW + timedelta(minutes=3)
    assert later == backlog.read(checkout, PLACE, NOW + timedelta(minutes=3))


def test_an_item_written_again_is_read_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = shop(tmp_path)
    shelf = kept.Shelf()
    settled(shelf, checkout)
    read = reads(monkeypatch)
    (checkout / "docs" / "backlog" / "tidy.md").write_text(
        TIDY.replace("Tidy the code", "Tidy the code at last"), encoding="utf-8"
    )
    shown = shelf.read(checkout, PLACE, NOW)
    assert read == ["docs/backlog/tidy.md"]
    assert [entry.title for entry in shown.entries] == ["Tidy the code at last"]


def test_a_new_item_of_the_reviewer_is_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = shop(tmp_path)
    shelf = kept.Shelf()
    settled(shelf, checkout)
    read = reads(monkeypatch)
    reviewer = checkout / ".lem" / "state" / "backlog"
    reviewer.mkdir(parents=True)
    (reviewer / "seen.md").write_text("# Seen in a review\n", encoding="utf-8")
    shown = shelf.read(checkout, PLACE, NOW)
    assert read == ["docs/backlog/tidy.md", ".lem/state/backlog/seen.md"]
    assert [entry.key for entry in shown.entries] == ["tidy", "-seen"]


def test_the_code_an_item_names_changed_is_read_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = shop(tmp_path)
    shelf = kept.Shelf()
    settled(shelf, checkout)
    assert shelf.read(checkout, PLACE, NOW).entries[0].where_problem is None
    read = reads(monkeypatch)
    (checkout / "code.py").write_text("def neat_code():\n    pass\n", encoding="utf-8")
    shown = shelf.read(checkout, PLACE, NOW)
    assert read == ["docs/backlog/tidy.md"]
    assert shown.entries[0].where_problem == "not in the file: tidy"
    (checkout / "code.py").unlink()
    assert shelf.read(checkout, PLACE, NOW).entries[0].where_problem == backlog.GONE


def test_an_item_rewritten_in_place_with_its_size_and_time_kept_is_read_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = shop(tmp_path)
    item = checkout / "docs" / "backlog" / "tidy.md"
    shelf = kept.Shelf()
    settled(shelf, checkout)
    before = item.stat()
    read = reads(monkeypatch)
    item.write_text(TIDY.replace("Tidy the code", "Tidy the text"), encoding="utf-8")
    os.utime(item, ns=(before.st_atime_ns, before.st_mtime_ns))
    assert (item.stat().st_size, item.stat().st_mtime_ns) == (
        before.st_size,
        before.st_mtime_ns,
    )
    shown = shelf.read(checkout, PLACE, NOW)
    assert read == ["docs/backlog/tidy.md"]
    assert [entry.title for entry in shown.entries] == ["Tidy the text"]
