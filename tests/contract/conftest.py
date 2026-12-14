"""The previous release is read-only input for the contract cases."""

from typing import TYPE_CHECKING

import pytest

from unit.store.before_tree import tree

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(scope="session")
def release_src(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Extract the tag once per worker. Each child runs with -B and its own task data.

    The open-line case reads the plugin files beside the source.
    """
    folder = tmp_path_factory.mktemp("release")
    return tree(folder, ("src", "skills", "agents")) / "src"
