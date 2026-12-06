"""The status bar of every view holds one live sign and no other status text (criteria 4 and 6 of
the board's status said once): the afternoon's pages as the board draws them, read back from their
markup. The sign's words are the stream's, in the browser (`tests/browser/test_live_sign.py`);
the page gives it its facts as data on a hidden part of the footer, beside the sign and outside
it, since the footer itself is no part (`test_permanent_outside_parts.py`)."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from fixtures.board import columns, frame
from fixtures.board.moments import NOW, ago
from lem.board.inputs.page import Page
from lem.board.pages import render
from lem.board.pages.printing import milliseconds
from lem.kernel import release
from unit.board.pages.markup import Parsed
from unit.board.pages.test_header_and_lines import drawn

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.text import View
    from unit.board.pages.markup import Node

VIEWS = ("tasks", "waits", "backlog", "activity")
# What the status bar said before (the owner's picture of 2026-11-30): none of it shows.
GONE = ("read ", "entries", "the board looked at GitHub", "last change")


def facts_of(status: msgspec.Struct) -> Node:
    """The facts of the status bar of the afternoon's page Tasks, with the status bar
    `status`."""
    shown = msgspec.structs.replace(frame.FRAME, statusbar=status)
    page = Page(frame=shown, tasks=columns.TASKS)
    return Parsed(render.section("page.html", page)).root.one(id_="status-facts")


@pytest.mark.parametrize("view", VIEWS)
def test_the_status_bar_of_every_view_holds_one_live_sign(
    tmp_path: Path, view: View
) -> None:
    """Criteria 4 and 6: Tasks, Waits for you, Backlog and Activity draw the same sign, the
    stream's element, with its hidden line of details, and no other text but the release of
    Lem at the footer's right end (task board-quirks-copy-mark-and-spacing, criterion 7). The
    footer is no push part, and the server's facts are a hidden part of their own beside the
    sign."""
    footer = drawn(tmp_path, view).one(id_="status")
    facts, sign, version, details = [
        kid for kid in footer.children if not isinstance(kid, str)
    ]
    assert footer.attrs == {"class": "status", "id": "status"}
    assert facts.attrs["id"] == "status-facts"
    assert "data-part" in facts.attrs
    assert "hidden" in facts.attrs
    assert not facts.children
    assert sign.has("st-live")
    assert sign.attrs["id"] == "live-studio-shop"
    assert sign.attrs["data-controller"] == "stream"
    assert "data-turbo-permanent" in sign.attrs
    assert sign.attrs["role"] == "button"
    assert (
        sign.attrs["aria-controls"] == details.attrs["id"] == "live-studio-shop-details"
    )
    assert "hidden" in details.attrs
    assert "data-turbo-permanent" in details.attrs
    assert version.has("st-version")
    assert footer.words() == f"connecting… Lem {release.running()}"
    assert not [gone for gone in GONE if gone in footer.raw()]
    assert facts.attrs["data-read"] == str(milliseconds(NOW))
    assert facts.attrs["data-look"] == "example tasks: no forge is asked"
    assert "data-missed" not in facts.attrs
    assert "data-warning" not in facts.attrs
    assert "data-looked" not in facts.attrs
    assert "data-bad" not in facts.attrs
    assert not facts.has("bad")


def test_the_status_bar_gives_the_moment_of_the_look_at_github() -> None:
    """Criterion 5, case 1: the page gives the look's moment, from which the stream counts
    its age, and the longest wait of a missed look with its hover, from which the stream
    counts the wait it shows."""
    status = msgspec.structs.replace(frame.FRAME.statusbar, looked=ago(12), look=None)
    facts = facts_of(status)
    assert facts.attrs["data-looked"] == str(milliseconds(ago(12)))
    assert "data-look" not in facts.attrs
    assert "data-missed" not in facts.attrs
    warning = "Pull request 44: no look came for two intervals"
    missed = msgspec.structs.replace(status, missed=720, warning=warning)
    facts = facts_of(missed)
    assert facts.attrs["data-missed"] == "720000"
    assert facts.attrs["data-warning"] == warning


def test_what_is_wrong_is_the_signs_words_with_every_line_on_hover() -> None:
    """Criterion 5, cases 2 and 3: the sign's words, and each line of what is wrong, one to a
    line, for its hover."""
    lines = ("Lem omitted a/task.json: no.", "Lem omitted b/task.json: no.")
    status = msgspec.structs.replace(
        frame.FRAME.statusbar, problems=lines, bad="2 files do not read"
    )
    facts = facts_of(status)
    assert facts.has("bad")
    assert facts.attrs["data-bad"] == "2 files do not read"
    assert facts.attrs["data-bad-lines"] == "\n".join(lines)
