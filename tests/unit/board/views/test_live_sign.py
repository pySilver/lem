"""The facts the status bar's one live sign reads (criteria 4 and 5 of the board's status said
once): what is wrong and the sign's words for it, when the board read the state and looked at
GitHub, and the open pull requests a missed look starves, by the rule of
`app/owner/forge_open.py`. The browser draws the sign from them (`tests/browser/test_live_sign.py`)."""

from dataclasses import replace
from typing import TYPE_CHECKING

import msgspec

from fixtures.board import beside
from fixtures.board.moments import NOW, ago
from fixtures.board.shown import VIEWER
from lem.board.views.frame import starved, status
from lem.board.views.world import Forge
from lem.store import places
from unit.board.views import afternoon
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    import pytest

    from lem.board.views.world import World

# The afternoon's one open task with a pull request, number 44, moved to `open` at 08:32.
OPEN = "refund-line-on-receipt"
GITHUB = (
    "the board cannot ask GitHub about the open pull requests: `gh` is not signed in to "
    "github.com (`gh auth login` signs it in)"
)


def real(
    tmp_path: Path, looked: datetime | None = None, problem: str | None = None
) -> World:
    """The afternoon as a board of real tasks, with the board's last look at the forge, which
    saw the open pull request, and why it did not read."""
    seen = world(tmp_path, VIEWER)
    looks = {OPEN: looked} if looked else {}
    return replace(
        seen, demo=False, forge=Forge(looked=looked, problem=problem, looks=looks)
    )


def test_the_status_bar_holds_one_sign_and_no_count_of_entries(tmp_path: Path) -> None:
    """Criterion 4: the facts of the sign, and no count of the journals' entries."""
    made = status.statusbar(world(tmp_path, VIEWER))
    assert made.problems == ()
    assert made.bad is None
    assert made.read == NOW
    assert made.looked is None
    assert made.look == "example tasks: no forge is asked"
    assert (made.missed, made.warning) == (None, None)
    assert made.live == "live-studio-shop"
    fields = msgspec.structs.asdict(made)
    assert (
        not {"events", "forge", "forge_title", "forge_bad", "forge_when"}
        & fields.keys()
    )
    assert not [value for value in fields.values() if "entries" in str(value)]


def test_a_missed_look_at_github_gives_its_wait_and_names_the_pull_request(
    tmp_path: Path,
) -> None:
    """Criterion 5, case 1: a pull request is open and the board looked at it 12 minutes ago,
    past two look intervals: the page gets the wait of 12 minutes, from which the browser says
    amber "GitHub not checked for 12m", and a hover that names pull request 44. A look a
    minute ago misses nothing."""
    made = status.statusbar(real(tmp_path, looked=ago(12)))
    assert (made.looked, made.look, made.bad) == (ago(12), None, None)
    assert made.missed == 12 * 60
    assert made.warning == f"Pull request 44: {starved.WARNED}"
    fresh = status.statusbar(real(tmp_path / "fresh", looked=ago(1)))
    assert (fresh.looked, fresh.missed, fresh.warning) == (ago(1), None, None)


def test_a_board_that_did_not_ask_github_yet_says_so(tmp_path: Path) -> None:
    made = status.statusbar(real(tmp_path))
    assert (made.looked, made.look) == (None, "GitHub not asked yet")


def test_no_pull_request_open_says_the_board_asks_github_nothing(
    tmp_path: Path,
) -> None:
    seen = real(tmp_path, looked=ago(30))
    made = status.statusbar(replace(seen, tasks=()))
    assert (made.looked, made.look) == (None, status.IDLE)
    assert (made.missed, made.warning) == (None, None)


def test_a_look_at_github_that_failed_is_red_in_its_own_words(tmp_path: Path) -> None:
    """Criterion 5, case 2: the server's line for a look GitHub did not answer, and the board's
    file of its looks that does not read, each in its own words."""
    made = status.statusbar(real(tmp_path, looked=ago(1)), (GITHUB,))
    assert (made.bad, made.problems) == (GITHUB, (GITHUB,))
    damaged = (
        "Lem could not read the forge facts in /work/shop/.lem/state/forge.json: bad"
    )
    made = status.statusbar(real(tmp_path / "damaged", problem=damaged))
    assert (made.bad, made.problems) == (damaged, (damaged,))


def test_a_task_file_that_does_not_read_is_counted_with_the_file_on_hover(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 5, case 3: a task's `task.json` that does not read, as the board reads it."""
    broken = tmp_path / "shop" / places.STATE / "tasks" / "broken-task" / "task.json"

    def laid(folder: Path) -> Path:
        checkout = beside.lay(folder)
        broken.parent.mkdir()
        broken.write_text("{not json", encoding="utf-8")
        return checkout

    monkeypatch.setattr(afternoon, "lay", laid)
    seen = afternoon.world(tmp_path, VIEWER)
    line = f"Lem omitted {broken}: the record does not read."
    assert (seen.unread, seen.problems) == ((line,), (line,))
    made = status.statusbar(seen, seen.problems)
    assert made.bad == "1 file does not read"
    assert made.problems == (line,)


def test_more_than_one_wrong_thing_names_the_first_and_counts_the_rest(
    tmp_path: Path,
) -> None:
    files = ("Lem omitted a/task.json: no.", "Lem omitted b/task.json: no.")
    seen = replace(real(tmp_path), unread=files)
    assert status.statusbar(seen, files).bad == "2 files do not read"
    made = status.statusbar(seen, (*files, GITHUB))
    assert made.bad == f"{GITHUB} · 1 more"
    assert made.problems == (GITHUB, *files)
