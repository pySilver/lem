"""The board's ledger points to a check of the act each row names, and a row of an act that went
is dropped with the test that shows it went."""

import csv
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
FATES = ROOT / "tests/ledger/fates/board-acts.tsv"
SURFACES = ROOT / "docs/plans/2026-11-25-lem-built-again/surfaces.md"
CONFIRM = (
    "check:tests/lem-board-act.sh:"
    "a-merge-runs-only-from-its-confirm-step-whic-19fa3f5502064637"
)
WHILE_GITHUB_HOLDS = (
    "check:tests/lem-board-act.sh:"
    "while-github-holds-a-merge-from-the-board-th-60bb6d1ab4b705da"
)
ROUTES = (
    "unit.board.pages.test_a_view."
    "test_the_app_takes_a_write_only_at_the_addresses_of_its_one_act_and_the_servers_work"
)


def fate_of(key: str) -> dict[str, str]:
    with FATES.open() as stream:
        return next(
            row for row in csv.DictReader(stream, delimiter="\t") if row["id"] == key
        )


@pytest.mark.parametrize("key", [CONFIRM, WHILE_GITHUB_HOLDS])
def test_a_row_of_a_merge_from_the_board_is_dropped_with_the_route_table_as_its_proof(
    key: str,
) -> None:
    """The board is a view (the owner's ruling of 2026-12-01): a merge from its confirm step
    is gone, and the table of the app's writes shows it."""
    fate = fate_of(key)
    assert fate["fate"] == "dropped"
    assert fate["proof"] == ROUTES
    assert fate["note"].startswith("2026-12-01: the board is a view")


def test_the_board_surface_has_no_old_release_approval() -> None:
    act = next(
        line for line in SURFACES.read_text().splitlines() if "Plan Build/Drop" in line
    )
    assert "prior-release Approve" not in act
