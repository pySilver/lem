"""A home folder that holds files of the owner and no marker of this Lem is not claimed: a
command's claim before its first write leaves it with his one file, byte for byte."""

from typing import TYPE_CHECKING

import pytest

from lem.kernel import folders
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

HIS = b"# the owner's own file\n"


def his_folder(tmp_path: Path) -> Path:
    """A folder with one file of the owner's in it and no marker."""
    folder = tmp_path / "lem"
    folder.mkdir()
    (folder / "notes.txt").write_bytes(HIS)
    return folder


def only_his(folder: Path) -> bool:
    """Whether `folder` still holds his one file, with its bytes, and nothing else."""
    return [entry.name for entry in folder.iterdir()] == ["notes.txt"] and (
        folder / "notes.txt"
    ).read_bytes() == HIS


@pytest.mark.parametrize("claim", [folders.home_marked], ids=("home",))
def test_a_command_refuses_a_folder_of_his_with_no_marker_and_writes_nothing(
    tmp_path: Path, claim: Callable[[Path], object]
) -> None:
    folder = his_folder(tmp_path)
    with pytest.raises(Refusal) as caught:
        claim(folder)
    assert caught.value.code == "old-state"
    assert only_his(folder)
