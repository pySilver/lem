"""The days `lem prune` keeps (`app/retention_days.py:kept`): `state.keep_days` of the machine's
own `.lem/settings.local.toml` over the team's `.lem/settings.toml`, larger or smaller, with the
file named as the source; and `--days N` goes with a dry run only (X062, which holds the ruling of
2026-12-05 that one machine sets its own number in its local file)."""

from typing import TYPE_CHECKING

import pytest

from lem.app import retention_days
from lem.kernel.errors import Refusal
from unit.settings.given import given

if TYPE_CHECKING:
    from pathlib import Path

TEAM = ".lem/settings.toml"
LOCAL = ".lem/settings.local.toml"


def days(number: int) -> str:
    """A settings file that says `state.keep_days = NUMBER`."""
    return f"[state]\nkeep_days = {number}\n"


@pytest.mark.parametrize(
    ("team", "local", "kept"),
    [
        (10, 3, (3, LOCAL)),
        (3, 10, (10, LOCAL)),
        (10, None, (10, TEAM)),
    ],
)
def test_keep_days_come_from_the_local_file_before_the_teams(
    tmp_path: Path, team: int, local: int | None, kept: tuple[int, str]
) -> None:
    files = {"team": days(team)} | ({} if local is None else {"local": days(local)})
    checkout = given(tmp_path, **files).checkout

    assert retention_days.kept(checkout, None, dry=False) == kept
    assert retention_days.kept(checkout, 2, dry=True) == (2, "--days 2")


def test_days_with_no_dry_run_are_refused(tmp_path: Path) -> None:
    checkout = given(tmp_path, team=days(10)).checkout

    with pytest.raises(Refusal) as refused:
        retention_days.kept(checkout, 5, dry=False)

    assert refused.value.code == "days"
