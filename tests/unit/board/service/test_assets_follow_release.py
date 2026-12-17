"""A page of the board that a server of one release drew learns of a server of another release
(the task board-update-button-does-nothing).

The page loads its script and its styles once. A refresh of the stream after an update morphs
the new release's markup into the page that runs the old release's script, unless Turbo reloads
the whole page, which it does only when the elements of the head marked
`data-turbo-track="reload"` differ. On 2026-12-17 the board, on 0.4.34 since 21:39Z, showed the
notice's Update button to a page whose script was 0.4.33's, which has no update controller: a
click did nothing, and nothing said why.

Each board here is the board's own app over one workspace, through Starlette's test client: no
server listens."""

import re
from typing import TYPE_CHECKING

from lem.board import install
from lem.kernel import release
from unit.board.service.given import made

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

PAGE = "/studio/shop/"
TRACKED = re.compile(r"<(?:script|link)\b[^>]*\bdata-turbo-track=\"reload\"[^>]*>")
OLD = ("0.4.33", "39f3f1fb0e2f1ab5d9a0e7c4b1f2a3d4e5f60718")
NEW = ("0.4.34", "ad3117617eafec54b81d2cffdd0300039705e5c5")


def tracked_of(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, served: tuple[str, str]
) -> list[str]:
    """The tracked elements of the head of the board's page, drawn by a server of the release
    and the commit of `served`."""
    number, commit = served
    monkeypatch.setattr(release, "running", lambda: number)
    monkeypatch.setattr(install, "commit_of", lambda _package: commit)
    board = made(tmp_path / number, None)
    answer = board.main().get(PAGE)
    assert answer.status_code == 200, answer.text
    return TRACKED.findall(answer.text)


def test_a_page_of_another_release_tracks_other_assets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The head of a page of 0.4.33 and of 0.4.34 differ in what Turbo tracks, so that a
    refresh after an update reloads the page with the new release's script. Both pages carry
    the board's script."""
    old = tracked_of(tmp_path, monkeypatch, OLD)
    new = tracked_of(tmp_path, monkeypatch, NEW)
    assert any("board-app.js" in element for element in old), old
    assert old != new, old
