"""The proposals of the kind `scan`: a scan's day's record `scans/DAY.json` in the state folder of
the repository that receives them, named `scan of DATE #N`, which the list, the verdict and the
drop take as they take the retro's; the add that refuses them; the verdict that keeps them in an
item of their own; and what Lem 0.4.26 makes of them (the plan of 2026-12-08, task 1; criteria 4
and 6)."""

import datetime as dt
import json
from typing import TYPE_CHECKING

import frontmatter
import msgspec
import pytest

from fakes.command import lem
from lem.addons.proposals import (
    days,
    drop_checks,
    dropping,
    heads,
    item_files,
    listing,
    names,
)
from lem.board.views.backlog import entry
from lem.board.views.backlog.read import read
from lem.board.views.world import Place
from lem.kernel.errors import Refusal
from unit.addons.flow import release_0426
from unit.addons.flow.runs import add, judge, proposal, record
from unit.task.spaces import refusal, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store.places import Workspace

SCANNED = dt.date(2026, 12, 8)
# The scan's run of 2026-12-08 03:00 UTC, and the retro's of that morning before it.
SCAN_AT = dt.datetime(2026, 12, 8, 3, 0, tzinfo=dt.UTC)
RETRO_AT = dt.datetime(2026, 12, 8, 2, 0, tzinfo=dt.UTC)
JUDGED = dt.date(2026, 12, 9)
FIRST = "scan of 2026-12-08 #1"
SECOND = "scan of 2026-12-08 #2"
RETRO = "retro of 2026-12-08 #1"
WHERE = "AGENTS.md"
# The keys of a day's record and of a reviewer's item's head, as Lem 0.4.26 writes them.
RECORD_KEYS = frozenset(
    ("date", "kind", "runs", "proposals", "refuted", "passed", "dropped")
)
HEAD_KEYS = frozenset(("worth", "where", "added", "proposals"))


def scanned(state: Path) -> None:
    """The scan of 2026-12-08 03:00 UTC with two proposals: the checks run from the main
    checkout, and a slow test."""
    add(
        state,
        "scan",
        [
            proposal("checks", "Run the checks in the worktree", WHERE),
            proposal("tests", "Split the slow export test", "tests/test_export.py"),
        ],
        day=SCANNED,
        now=SCAN_AT,
    )


def retro(state: Path) -> None:
    """The retro of 2026-12-08 02:00 UTC with one proposal about the lessons."""
    add(
        state,
        "retro",
        [proposal("lessons", "Name the worktree in the brief")],
        day=SCANNED,
        now=RETRO_AT,
    )


def apart(state: Path) -> tuple[str, str]:
    """The scan's first proposal passed into an item of its own, and the retro's beside it:
    the path of each item, the scan's first."""
    judged = judge(
        state,
        [
            {"proposal": FIRST, "passed": "scan-checks"},
            {"proposal": RETRO, "passed": "lessons"},
        ],
        {"scan-checks": "Checks from the worktree", "lessons": "The brief's worktree"},
        today=JUDGED,
    )
    scan_item, retro_item = judged.items_made
    return scan_item.path, retro_item.path


def test_a_scans_run_is_a_days_record_in_scans_and_the_list_names_it_scan_of_date(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path).state
    scanned(state)
    path = state / "scans" / "2026-12-08.json"
    assert json.loads(path.read_text(encoding="utf-8"))["kind"] == "scan"
    found = listing.listed(state)
    assert [(one.name, one.kind) for one in found.undecided] == [
        (FIRST, "scan"),
        (SECOND, "scan"),
    ]
    assert names.parsed(FIRST) == names.Named(kind="scan", day=SCANNED, number=1)


def test_a_scans_run_does_not_move_where_the_next_retro_reads_from(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path).state
    retro(state)
    scanned(state)
    newest = listing.listed(state).newest
    assert newest["retro"] is not None
    assert newest["retro"].at == RETRO_AT
    assert newest["scan"] is not None
    assert newest["scan"].at == SCAN_AT


def test_a_scans_proposals_take_the_verdict_and_the_drop_as_the_retros(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    scanned(where.state)
    judged = judge(
        where.state,
        [
            {"proposal": FIRST, "passed": "scan-checks"},
            {"proposal": SECOND, "refuted": "one session only"},
        ],
        {"scan-checks": "Checks from the worktree"},
        today=JUDGED,
    )
    (made,) = judged.items_made
    assert made.proposals == (FIRST,)
    text = item_files.file_of(where.state, made.path).read_text(encoding="utf-8")
    assert heads.head_of(text).proposals == (FIRST,)
    assert "From the scan of 2026-12-08, proposal 1." in text
    assert judged.refuted == (SECOND,)

    dropping.dropped(where, made.path, JUDGED)

    found = record(where.state, "scan", SCANNED)
    assert [(one.number, one.item_path) for one in found.dropped] == [(1, made.path)]
    assert [one.name for one in listing.listed(where.state).dropped] == [FIRST]


@pytest.mark.parametrize("other", ["retro", "night"])
def test_a_verdict_that_passes_a_scans_proposal_with_another_kinds_in_one_area_writes_nothing(
    tmp_path: Path, other: str
) -> None:
    state = workspace(tmp_path).state
    scanned(state)
    retro(state)
    add(state, "night", [proposal("checks", "Run the checks there")], day=SCANNED)
    before = {path: path.read_bytes() for _, path, _ in days.every(state)}
    assert len(before) == 3
    mixed = [
        {"proposal": FIRST, "passed": "checks"},
        {"proposal": f"{other} of 2026-12-08 #1", "passed": "checks"},
    ]
    with pytest.raises(Refusal) as caught:
        judge(state, mixed, {"checks": "The checks"}, today=JUDGED)
    assert caught.value.code == "verdict-mixed"
    assert "in the area checks" in caught.value.why
    assert not (state / "backlog").exists()
    for path, body in before.items():
        assert path.read_bytes() == body


def test_lem_proposals_add_refuses_the_kind_scan_and_writes_nothing(
    tmp_path: Path,
) -> None:
    workspace(tmp_path)
    run = {
        "read": "two repositories",
        "proposals": [msgspec.to_builtins(proposal("a", "B"))],
    }
    ran = lem(
        "proposals",
        "add",
        "--kind",
        "scan",
        "--file",
        "-",
        stdin=json.dumps(run),
        cwd=tmp_path,
    )
    refused = refusal(ran)
    assert refused["code"] == "kind-scan"
    assert "lem scan end" in refused["why"]
    assert not (tmp_path / ".lem" / "state" / "scans").exists()


def test_the_boards_item_of_a_scans_proposal_shows_its_name_as_code(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    scanned(where.state)
    retro(where.state)
    scan_path, _ = apart(where.state)
    shelved = read(where.checkout, place_of(where), SCAN_AT)
    (found,) = (one for one in shelved.entries if one.path == scan_path)
    body = entry.body_of(found)
    assert body is not None
    assert f"`{FIRST}`" in body.text


def place_of(where: Workspace) -> Place:
    """The board's place of the workspace."""
    return Place(repo="shop", base="main", path=str(where.checkout))


def test_lem_0_4_26_shows_a_scans_item_refuses_its_drop_and_drops_the_retros_beside_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = workspace(tmp_path)
    scanned(where.state)
    retro(where.state)
    scan_path, retro_path = apart(where.state)
    scan_file = item_files.file_of(where.state, scan_path)
    retro_file = item_files.file_of(where.state, retro_path)
    # The board's read of the backlog is the same code at v0.4.26 (`board/views/backlog/
    # read.py`): it shows the scan's item as an item that reads.
    shelved = read(where.checkout, place_of(where), SCAN_AT)
    (shown,) = (one for one in shelved.entries if one.path == scan_path)
    assert (shown.bad, shown.worth, shown.title) == (
        None,
        "later",
        "Checks from the worktree",
    )
    scan_record = days.path_of(where.state, "scan", SCANNED)
    scan_bytes = scan_record.read_bytes()
    # 0.4.26 reads no `scans/` folder: its records are the night's and the retro's.
    monkeypatch.setattr(days, "FOLDERS", release_0426.FOLDERS)
    old_kinds = tuple(release_0426.FOLDERS)
    assert [kind for kind, _, _ in days.every(where.state, old_kinds)] == ["retro"]
    monkeypatch.setattr(names, "parsed", release_0426.parsed)
    monkeypatch.setattr(drop_checks, "named", release_0426.named)

    with pytest.raises(Refusal) as caught:
        dropping.dropped(where, scan_path, JUDGED)

    assert caught.value.code == "item-unnamed"
    assert scan_file.is_file()
    assert scan_record.read_bytes() == scan_bytes
    assert release_0426.head_of(retro_file.read_text(encoding="utf-8")).proposals == (
        RETRO,
    )
    dropped = dropping.dropped(where, retro_path, JUDGED)
    assert dropped.proposals == (RETRO,)
    assert not retro_file.exists()
    # The owner removes the scan's item by hand; this release reads the records after it.
    scan_file.unlink()
    monkeypatch.undo()
    (passed,) = listing.listed(where.state).passed
    assert (passed.name, msgspec.to_builtins(passed)["there"]) == (FIRST, False)


def test_a_record_of_0_4_26_reads_and_a_scans_record_and_item_keep_each_of_its_keys(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    old = {
        "date": "2026-12-08",
        "kind": "retro",
        "runs": [{"at": "2026-12-08T02:00:00Z", "read": "the tasks", "proposals": [1]}],
        "proposals": [
            {
                "number": 1,
                "area": "lessons",
                "move": "Name the worktree in the brief",
                "body": "Why.",
                "source": "the task gift-note",
                "where": WHERE,
            }
        ],
        "refuted": [],
        "passed": [],
        "dropped": [],
    }
    assert set(old) == RECORD_KEYS
    path = days.path_of(where.state, "retro", SCANNED)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(old), encoding="utf-8")
    scanned(where.state)
    assert [one.name for one in listing.listed(where.state).undecided] == [
        RETRO,
        FIRST,
        SECOND,
    ]
    written = json.loads(
        days.path_of(where.state, "scan", SCANNED).read_text(encoding="utf-8")
    )
    assert set(written) == RECORD_KEYS
    scan_path, _ = apart(where.state)
    text = item_files.file_of(where.state, scan_path).read_text(encoding="utf-8")
    assert set(frontmatter.loads(text).metadata) == HEAD_KEYS
