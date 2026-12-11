"""A file written whole through a link: the file at the end of the link takes the new text and
the link stays; a link whose target's folder is not there, or that loops, is refused before
anything is written at the link or its target."""

from typing import TYPE_CHECKING

import pytest

from lem.kernel import files
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

BODY = b"[seats]\nreviewer = 'codex/gpt-6.2-sol:high'\n"


def test_a_write_through_a_link_replaces_its_target_and_the_link_stays(
    tmp_path: Path,
) -> None:
    target = tmp_path / "dotfiles" / "lem" / "settings.toml"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"# the owner's own\n")
    link = tmp_path / "config" / "settings.toml"
    link.parent.mkdir()
    link.symlink_to(target)
    files.write_whole(link, BODY)
    assert link.is_symlink()
    assert link.readlink() == target
    assert target.read_bytes() == BODY
    assert sorted(one.name for one in link.parent.iterdir()) == ["settings.toml"]


def test_a_chain_of_links_is_written_at_its_last_file_and_each_link_stays(
    tmp_path: Path,
) -> None:
    target = tmp_path / "dotfiles" / "settings.toml"
    target.parent.mkdir()
    middle = tmp_path / "shared.toml"
    middle.symlink_to(target)
    link = tmp_path / "settings.toml"
    link.symlink_to("shared.toml")
    files.write_whole(link, BODY)
    assert link.is_symlink()
    assert middle.is_symlink()
    assert target.read_bytes() == BODY


def test_a_link_whose_file_is_not_there_makes_the_file_at_its_target(
    tmp_path: Path,
) -> None:
    target = tmp_path / "dotfiles" / "settings.toml"
    target.parent.mkdir()
    link = tmp_path / "settings.toml"
    link.symlink_to(target)
    files.write_whole(link, BODY)
    assert link.is_symlink()
    assert target.read_bytes() == BODY


def test_a_link_into_a_folder_that_is_not_there_is_refused_and_nothing_is_made(
    tmp_path: Path,
) -> None:
    target = tmp_path / "dotfiles" / "lem" / "settings.toml"
    link = tmp_path / "settings.toml"
    link.symlink_to(target)
    with pytest.raises(Refusal) as caught:
        files.write_whole(link, BODY)
    refusal = caught.value
    assert refusal.code == "link-target"
    assert str(link) in refusal.why
    assert str(target) in refusal.why
    assert f"mkdir -p {target.parent}" in refusal.fix
    assert f"rm {link}" in refusal.fix
    assert link.is_symlink()
    assert not (tmp_path / "dotfiles").exists()
    assert sorted(one.name for one in tmp_path.iterdir()) == ["settings.toml"]


def test_a_link_that_loops_is_refused_and_stays_a_link(tmp_path: Path) -> None:
    link = tmp_path / "settings.toml"
    link.symlink_to("settings.toml")
    with pytest.raises(Refusal) as caught:
        files.write_whole(link, BODY)
    refusal = caught.value
    assert refusal.code == "link-target"
    assert str(link) in refusal.why
    assert f"rm {link}" in refusal.fix
    assert link.is_symlink()
    assert link.readlink().name == "settings.toml"
    assert sorted(one.name for one in tmp_path.iterdir()) == ["settings.toml"]
