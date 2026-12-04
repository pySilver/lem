"""The pick by time is parked (the owner's ruling of 2026-12-03): its code and the stamp of his
last message (`heard`) are gone, and a home file that holds `[auto_pick]` or `[ask]` still loads
for one release and does nothing (the two-release rule). `lem doctor` says that the pick by time
is parked when the file sets `auto_pick.on = true`."""

import importlib.util
from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor.old_settings import PARKED, parked_rows
from lem.cli.doctor.rows import gathered
from lem.kernel.errors import Refusal
from lem.settings.load import settings_of
from lem.settings.places import Scope
from lem.settings.write import Asked, set_setting
from unit.settings.doctor.stage import Stage, named
from unit.settings.given import given

if TYPE_CHECKING:
    from pathlib import Path

# The home file a Lem of the release before could leave: the pick by time on, with no minutes
# (which that release refused), and the question page's defaults.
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


def test_a_home_file_with_the_old_tables_loads_and_keeps_their_values(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path, home=OLD_HOME)
    found = settings_of(setup.checkout, setup.environ, home=setup.home).settings
    assert (found.auto_pick.on, found.auto_pick.minutes) == (True, None)
    assert (found.ask.style, found.ask.size, found.ask.review) == (
        "minimal",
        60,
        "never",
    )
    assert found.ask.browser is True
    full = "[auto_pick]\non = true\nminutes = 30\nwhile_active = true\n"
    again = given(tmp_path / "full", home=full)
    kept = settings_of(again.checkout, again.environ, home=again.home).settings
    assert (kept.auto_pick.minutes, kept.auto_pick.while_active) == (30, True)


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


def test_doctor_says_the_pick_by_time_is_parked_only_while_the_table_turns_it_on(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    assert parked_rows(stage.look()) == ()
    stage.write("config/lem/settings.toml", "[auto_pick]\non = false\nminutes = 5\n")
    assert parked_rows(stage.look()) == ()
    stage.write("config/lem/settings.toml", OLD_HOME)
    row = named(gathered(stage.look()), PARKED)
    assert (row.need, row.found) == ("optional", False)
    assert "the pick by time is parked" in (row.detail or "")
    assert "auto_pick.on = true in" in (row.detail or "")
    assert row.line == "lem settings set auto_pick.on false --home"


@pytest.mark.parametrize("module", GONE)
def test_the_code_of_the_pick_by_time_and_the_stamp_is_gone(module: str) -> None:
    """No file holds the module. A folder that only a cache of Python left in a checkout is a
    namespace with no file of its own (`origin` None), and no code."""
    found = importlib.util.find_spec(module)
    assert found is None or found.origin is None
