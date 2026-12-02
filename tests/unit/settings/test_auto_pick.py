"""`[auto_pick]` of the developer's home file: off at the start, the minutes his own choice
(`on = true` with none is refused with the fix), valid in that file only, written by `lem
settings set --home`, and read as the rule of a pick by time (`app/owner/auto_pick.py`)."""

from typing import TYPE_CHECKING

import pytest

from lem.app.owner import auto_pick
from lem.kernel.errors import Refusal
from lem.model.owner.pick import Rule
from lem.settings.load import settings_of
from lem.settings.places import Scope
from lem.settings.write import Asked, set_setting
from unit.settings.given import given

if TYPE_CHECKING:
    from pathlib import Path


def test_off_at_the_start_and_the_rule_takes_nothing(tmp_path: Path) -> None:
    setup = given(tmp_path)
    found = settings_of(setup.checkout, setup.environ, home=setup.home).settings
    assert (found.auto_pick.on, found.auto_pick.minutes) == (False, None)
    assert auto_pick.rule(setup.home, setup.environ) == Rule()
    assert auto_pick.last_heard(setup.home) is None


def test_on_with_no_minutes_is_refused_with_the_fix(tmp_path: Path) -> None:
    setup = given(tmp_path, home="[auto_pick]\non = true\n")
    with pytest.raises(Refusal) as refused:
        auto_pick.rule(setup.home, setup.environ)
    assert refused.value.code == "settings"
    assert "names no auto_pick.minutes" in refused.value.why
    assert "lem settings set auto_pick.minutes N --home" in refused.value.fix


def test_the_three_keys_make_the_rule(tmp_path: Path) -> None:
    text = "[auto_pick]\non = true\nminutes = 30\nwhile_active = true\n"
    setup = given(tmp_path, home=text)
    assert auto_pick.rule(setup.home, setup.environ) == Rule(
        minutes=30, while_active=True
    )
    quiet = given(tmp_path / "off", home="[auto_pick]\nminutes = 30\n")
    assert auto_pick.rule(quiet.home, quiet.environ) == Rule()


def test_the_table_is_the_home_files_alone_and_set_writes_it(tmp_path: Path) -> None:
    setup = given(tmp_path, local="[auto_pick]\non = false\n")
    with pytest.raises(Refusal) as refused:
        settings_of(setup.checkout, setup.environ, home=setup.home)
    assert "settings.toml" in refused.value.why + refused.value.fix
    clean = given(tmp_path / "set")
    for key, word in (("auto_pick.minutes", "45"), ("auto_pick.on", "true")):
        asked = Asked(
            key=key,
            word=word,
            scope=Scope.home,
            folder=clean.checkout,
            environ=clean.environ,
        )
        set_setting(asked)
    assert auto_pick.rule(clean.home, clean.environ) == Rule(minutes=45)
