"""The tables `[ask]` and `[auto_pick]` of the home file do nothing
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, criterion 7 and task 3): a
home file that holds them loads with no error and Lem does not change it, and `lem doctor` names
each such table and its file as a note, an optional row and never a failure, that has no effect
now, that the owner can remove, and that no other setting replaces. The code of the pick by time
and of the stamp, which the owner parked on 2026-12-03, stays gone.

`[handoff]` of the machine's file does nothing too
(`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, criterion 9 and task 2): a
`machine.toml` that holds it loads with any number of 0 or more, a set of its key from habit still
writes it, and `lem doctor` names it in that file the same way, with no row of its number."""

import importlib.util
import tomllib
from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor import old_settings
from lem.cli.doctor.row import failing
from lem.cli.doctor.rows import gathered
from lem.kernel.errors import Refusal
from lem.settings.load import settings_of
from lem.settings.places import Scope
from lem.settings.write import Asked, set_setting
from unit.settings.doctor.stage import Stage, named
from unit.settings.given import given

if TYPE_CHECKING:
    from pathlib import Path

# The home file a Lem of the release before could leave: the pick by time on, with no minutes,
# and the question page's defaults.
OLD_HOME = """\
[auto_pick]
on = true

[ask]
style = "minimal"
size = 60
review = "never"
browser = true
status = { asking = ["blocked"], answered = ["active"] }
"""
# The table of the pick by time with each of its keys set.
FULL_AUTO_PICK = "[auto_pick]\non = true\nminutes = 30\nwhile_active = true\n"
ONLY_ASK = '[ask]\nstyle = "bold"\n'
ONLY_AUTO_PICK = "[auto_pick]\non = false\nminutes = 5\n"
# The modules of the pick by time and the stamp, which nothing imports now.
GONE = (
    "lem.app.asking",
    "lem.app.owner.auto_pick",
    "lem.model.owner.pick",
    "lem.model.owner.after_yes",
    "lem.model.owner.answer_wait",
    "lem.addons.inbox.taken",
    "lem.hooks.heard",
)


def test_a_home_file_with_the_old_tables_loads_and_lem_does_not_change_it(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path, home=OLD_HOME)
    path = setup.home / "settings.toml"
    found = settings_of(setup.checkout, setup.environ, home=setup.home).settings
    assert (found.auto_pick.on, found.auto_pick.minutes) == (True, None)
    assert (found.ask.style, found.ask.size, found.ask.review) == (
        "minimal",
        60,
        "never",
    )
    assert found.ask.browser is True
    assert path.read_text(encoding="utf-8") == OLD_HOME
    full = given(tmp_path / "full", home=FULL_AUTO_PICK)
    kept = settings_of(full.checkout, full.environ, home=full.home).settings
    assert (kept.auto_pick.minutes, kept.auto_pick.while_active) == (30, True)
    assert (full.home / "settings.toml").read_text(encoding="utf-8") == FULL_AUTO_PICK
    asked = Asked(
        key="seats.reviewer",
        word="codex/gpt-6.2-sol:high",
        scope=Scope.home,
        folder=setup.checkout,
        environ=setup.environ,
    )
    set_setting(asked)
    written = path.read_text(encoding="utf-8")
    assert written.startswith(OLD_HOME)
    assert 'reviewer = "codex/gpt-6.2-sol:high"' in written


def test_the_table_is_the_home_files_alone_and_set_writes_it(tmp_path: Path) -> None:
    setup = given(tmp_path, local="[auto_pick]\non = false\n")
    with pytest.raises(Refusal) as refused:
        settings_of(setup.checkout, setup.environ, home=setup.home)
    assert "settings.toml" in refused.value.why + refused.value.fix
    clean = given(tmp_path / "set")
    asked = Asked(
        key="auto_pick.on",
        word="true",
        scope=Scope.home,
        folder=clean.checkout,
        environ=clean.environ,
    )
    set_setting(asked)
    loaded = settings_of(clean.checkout, clean.environ, home=clean.home)
    assert loaded.settings.auto_pick.on is True


@pytest.mark.parametrize(
    ("home", "tables"),
    [
        pytest.param(OLD_HOME, ("ask", "auto_pick"), id="both"),
        pytest.param(ONLY_ASK, ("ask",), id="ask"),
        pytest.param(ONLY_AUTO_PICK, ("auto_pick",), id="auto_pick-off"),
    ],
)
def test_doctor_names_each_old_table_and_its_file_as_a_note(
    tmp_path: Path, home: str, tables: tuple[str, ...]
) -> None:
    stage = Stage(tmp_path)
    path = stage.write("config/lem/settings.toml", home)
    rows = gathered(stage.look())
    for table in tables:
        row = named(rows, f"settings table [{table}]")
        assert (row.need, row.found, row.line) == ("optional", False, None)
        assert row.detail == (
            f"[{table}] in {path} has no effect now. The owner can remove it, and no other "
            "setting takes its place."
        )
        assert row not in failing(rows)
    assert len(old_settings.parked_rows(stage.look())) == len(tables)
    assert path.read_text(encoding="utf-8") == home


def test_doctor_names_no_old_table_of_a_home_file_that_holds_none(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    assert old_settings.parked_rows(stage.look()) == ()
    stage.write("config/lem/settings.toml", '[seats]\nreviewer = "claude/opus:high"\n')
    assert old_settings.parked_rows(stage.look()) == ()
    assert not [
        row for row in gathered(stage.look()) if row.name == old_settings.PARKED
    ]


def test_a_machine_file_with_handoff_under_the_old_floor_loads_and_doctor_names_it(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    body = "# mine\n[handoff]\ntokens = 5\n"
    path = stage.write("config/lem/machine.toml", body)
    found = given(tmp_path / "load", machine=body).loaded()
    assert found.settings.load.start == 40
    rows = gathered(stage.look())
    row = named(rows, "settings table [handoff]")
    assert (row.need, row.found, row.line) == ("optional", False, None)
    assert row.detail == (
        f"[handoff] in {path} has no effect now. The owner can remove it, and no other "
        "setting takes its place."
    )
    assert row not in failing(rows)
    assert not [row for row in rows if "handoff tokens" in row.name]
    assert old_settings.parked_rows(stage.look()) == (row,)
    assert path.read_text(encoding="utf-8") == body


def test_a_set_of_handoff_from_habit_writes_and_doctor_names_the_table(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path)
    asked = Asked(
        key="handoff.tokens",
        word="50000",
        scope=Scope.machine,
        folder=setup.checkout,
        environ=setup.environ,
    )
    set_setting(asked)
    written = (setup.home / "machine.toml").read_text(encoding="utf-8")
    assert tomllib.loads(written) == {"handoff": {"tokens": 50000}}
    stage = Stage(tmp_path / "doctor")
    stage.write("config/lem/machine.toml", "[handoff]\ntokens = 50000\n")
    names = [row.name for row in old_settings.parked_rows(stage.look())]
    assert names == ["settings table [handoff]"]


@pytest.mark.parametrize("module", GONE)
def test_the_code_of_the_pick_by_time_and_the_stamp_is_gone(module: str) -> None:
    """No file holds the module. A folder that only a cache of Python left in a checkout is a
    namespace with no file of its own (`origin` None), and no code."""
    found = importlib.util.find_spec(module)
    assert found is None or found.origin is None
