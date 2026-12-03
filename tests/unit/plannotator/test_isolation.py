"""No variable of the owner's Plannotator reaches a test (`tests/conftest.py`, `isolate`):
`PLANNOTATOR_PAIRING` would send a case's `inbox call` and `card` to his paired Inbox before the
data folder is read, and `PLANNOTATOR_SESSION_TAG` names his session."""

import os
from typing import TYPE_CHECKING, cast

from conftest import isolate

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    import pytest


class Config:
    """The one part of pytest's config that `isolate` uses: the cleanups it adds."""

    def __init__(self) -> None:
        self.cleanups: list[Callable[[], object]] = []

    def add_cleanup(self, cleanup: Callable[[], object]) -> None:
        self.cleanups.append(cleanup)


def test_no_variable_of_the_owner_s_plannotator_reaches_a_test(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PLANNOTATOR_PAIRING", "his-paired-inbox")
    monkeypatch.setenv("PLANNOTATOR_SESSION_TAG", "his-session")
    root = tmp_path / "root"
    root.mkdir()
    config = Config()
    isolate(cast("pytest.Config", config), root)
    try:
        left = [name for name in os.environ if name.startswith("PLANNOTATOR_")]
    finally:
        # `isolate` undoes each change it made, the folder it moved to among them.
        for cleanup in reversed(config.cleanups):
            cleanup()
    assert left == []
    assert os.environ["PLANNOTATOR_PAIRING"] == "his-paired-inbox"
