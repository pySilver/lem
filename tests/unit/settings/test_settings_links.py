"""`lem settings set` on a settings file that is a link into the owner's dotfiles: the setting
goes into the file the link points at, every other line of it stays as it was, and the link
stays, also when the last setting goes; a link into a folder that is not there is refused, and
a home that holds only the owner's files is this Lem's home."""

import tomllib
from typing import TYPE_CHECKING

import pytest

from lem.app.init.setup import ignored
from lem.cli.doctor.old_forms import old_forms_row
from lem.kernel import folders
from lem.kernel.errors import Refusal
from lem.settings import places
from lem.settings.places import LOCAL, Scope
from unit.settings.doctor.stage import Stage
from unit.settings.given import given
from unit.settings.test_set import set_in

if TYPE_CHECKING:
    from pathlib import Path

    from unit.settings.given import Given

REVIEWER = "codex/gpt-6.2-sol:high"
OWNERS = "# the owner's own note\n[seats]\nmerger = 'codex'\n"
# The key each place takes, the word, and the line it writes under its table.
CASES = (
    (Scope.home, "seats.reviewer", REVIEWER, f'reviewer = "{REVIEWER}"'),
    (Scope.machine, "load.start", "30", "start = 30"),
    (Scope.local, "seats.reviewer", REVIEWER, f'reviewer = "{REVIEWER}"'),
)
OWN_LINES = {
    Scope.home: OWNERS,
    Scope.machine: "# the owner's own note\n[load]\nslots = 2\n",
    Scope.local: OWNERS,
}


def link_of(setup: Given, scope: Scope) -> Path:
    """The path of the file of `scope`, as Lem names it."""
    if scope == Scope.local:
        return setup.checkout / LOCAL
    name = "machine.toml" if scope == Scope.machine else "settings.toml"
    return setup.home / name


def linked(setup: Given, scope: Scope, text: str | None) -> tuple[Path, Path]:
    """The file of `scope` made a link to the dotfiles' file of the same name, which holds
    `text` (no file with None); the link and its target."""
    link = link_of(setup, scope)
    target = setup.root / "dotfiles" / "lem" / link.name
    target.parent.mkdir(parents=True, exist_ok=True)
    if text is not None:
        target.write_bytes(text.encode("utf-8"))
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(target)
    return link, target


@pytest.mark.parametrize(
    ("scope", "key", "word", "line"), CASES, ids=[case[0].value for case in CASES]
)
def test_a_setting_goes_into_the_file_the_link_points_at_and_the_link_stays(
    tmp_path: Path, scope: Scope, key: str, word: str, line: str
) -> None:
    setup = given(tmp_path)
    folders.home_marked(setup.home)
    link, target = linked(setup, scope, OWN_LINES[scope])
    set_in(setup, key, word, scope)
    assert link.is_symlink()
    assert link.readlink() == target
    text = target.read_text(encoding="utf-8")
    assert text.startswith(OWN_LINES[scope])
    assert text == f"{OWN_LINES[scope]}{line}\n"


def test_a_target_with_crlf_keeps_them_on_every_line_the_edit_does_not_touch(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path)
    folders.home_marked(setup.home)
    own = OWNERS.replace("\n", "\r\n")
    link, target = linked(setup, Scope.home, own)
    set_in(setup, "seats.reviewer", REVIEWER, Scope.home)
    assert link.is_symlink()
    assert target.read_bytes() == f'{own}reviewer = "{REVIEWER}"\n'.encode()


def test_the_last_setting_taken_back_keeps_the_link_and_lems_line_in_the_target(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path)
    folders.home_marked(setup.home)
    link, target = linked(setup, Scope.home, None)
    set_in(setup, "seats.reviewer", REVIEWER, Scope.home)
    assert REVIEWER in target.read_text()
    set_in(setup, "seats.reviewer", "default", Scope.home)
    assert link.is_symlink()
    assert target.is_file()
    assert tomllib.loads(target.read_text()) == {}
    assert target.read_text().startswith("# Your own settings for Lem")


def test_the_last_setting_taken_back_keeps_the_owners_comment_in_the_target(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path)
    folders.home_marked(setup.home)
    own = f"# the owner's own note\n[seats]\nreviewer = '{REVIEWER}'\n"
    link, target = linked(setup, Scope.local, own)
    set_in(setup, "seats.reviewer", "default", Scope.local)
    assert link.is_symlink()
    assert target.read_text() == "# the owner's own note\n"


def test_a_plain_file_left_with_only_lems_line_still_goes(tmp_path: Path) -> None:
    setup = given(tmp_path)
    set_in(setup, "seats.reviewer", REVIEWER, Scope.home)
    set_in(setup, "seats.reviewer", "default", Scope.home)
    assert not (setup.home / "settings.toml").exists()


def test_a_home_that_holds_only_the_link_takes_the_setting_through_it(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path)
    link, target = linked(setup, Scope.home, OWNERS)
    set_in(setup, "seats.reviewer", REVIEWER, Scope.home)
    assert link.is_symlink()
    assert target.read_text() == f'{OWNERS}reviewer = "{REVIEWER}"\n'


def test_a_link_into_a_folder_that_is_not_cloned_is_refused_with_the_folder_to_make(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path)
    link = setup.home / "settings.toml"
    target = tmp_path / "dotfiles" / "lem" / "settings.toml"
    link.parent.mkdir(parents=True)
    link.symlink_to(target)
    with pytest.raises(Refusal) as caught:
        set_in(setup, "seats.reviewer", REVIEWER, Scope.home)
    refusal = caught.value
    assert refusal.code == "link-target"
    assert str(link) in refusal.why
    assert str(target) in refusal.why
    assert f"mkdir -p {target.parent}" in refusal.fix
    assert link.is_symlink()
    assert link.readlink() == target
    assert not (tmp_path / "dotfiles").exists()


def test_the_doctor_calls_a_home_that_holds_only_the_owners_links_no_folder_of_lem_0_3(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    dotfiles = tmp_path / "dotfiles"
    dotfiles.mkdir()
    stage.lem_home.mkdir(parents=True, exist_ok=True)
    for name in ("settings.toml", "machine.toml"):
        (dotfiles / name).write_text("# the owner's own\n")
        (stage.lem_home / name).symlink_to(dotfiles / name)
    row = old_forms_row(stage.look())
    assert row.found is True, row.detail


def test_init_adds_its_lines_to_the_file_the_ignore_link_points_at_once(
    tmp_path: Path,
) -> None:
    checkout = tmp_path / "repo"
    lem = checkout / ".lem"
    lem.mkdir(parents=True)
    shared = checkout / "shared" / "lem-gitignore"
    shared.parent.mkdir()
    shared.write_text("# the team's own\n*.bak\n")
    link = lem / ".gitignore"
    link.symlink_to("../shared/lem-gitignore")
    ignored(lem)
    ignored(lem)
    assert link.is_symlink()
    assert (
        shared.read_text() == "# the team's own\n*.bak\nsettings.local.toml\nstate/\n"
    )


def test_init_refuses_an_ignore_link_out_of_the_checkout_and_writes_nowhere(
    tmp_path: Path,
) -> None:
    checkout = tmp_path / "repo"
    lem = checkout / ".lem"
    lem.mkdir(parents=True)
    outside = tmp_path / "elsewhere" / "gitignore"
    outside.parent.mkdir()
    outside.write_text("*.bak\n")
    link = lem / ".gitignore"
    link.symlink_to(outside)
    with pytest.raises(Refusal) as caught:
        ignored(lem)
    assert caught.value.code == "lem-folder"
    assert str(link) in caught.value.why
    assert link.is_symlink()
    assert outside.read_text() == "*.bak\n"
    assert sorted(one.name for one in lem.iterdir()) == [".gitignore"]


def test_the_kernels_names_of_the_owners_files_are_the_settings_own() -> None:
    assert {places.HOME, places.MACHINE} == folders.OWNERS
