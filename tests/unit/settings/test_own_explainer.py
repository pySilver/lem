"""`branch.explainer`: on by default, turned off only in the developer's own two files and only
as `false`; the project's file refuses it, so that no committed line is a key the release before
refuses on another machine (decision 17 of the task `merge-messages-in-inbox-no-web-push`)."""

import tomllib
from typing import TYPE_CHECKING

import pytest

from lem.kernel.errors import Refusal
from lem.settings.personal import OWN_EXPLAINER
from lem.settings.places import LOCAL, Scope
from unit.settings.given import given, slug
from unit.settings.test_set import set_in

if TYPE_CHECKING:
    from pathlib import Path

DEFAULT = "Lem's default"
LOCAL_NAME = ".lem/settings.local.toml"
HOME = "~/config/lem/settings.toml"
OFF = "[branch]\nexplainer = false\n"


def test_the_page_is_on_with_no_line(tmp_path: Path) -> None:
    found = given(tmp_path, team="[branch]\nbase = 'main'\n").loaded()
    assert found.settings.branch.explainer is True
    assert found.sources["branch.explainer"] == DEFAULT


@pytest.mark.parametrize(
    ("place", "named"), [("local", LOCAL_NAME), ("home", HOME)], ids=slug
)
def test_his_own_file_turns_the_page_off(
    tmp_path: Path, place: str, named: str
) -> None:
    found = given(tmp_path, team="[branch]\nbase = 'main'\n", **{place: OFF}).loaded()
    assert found.settings.branch.explainer is False
    assert found.sources["branch.explainer"] == named


def test_off_beside_his_land_keeps_both(tmp_path: Path) -> None:
    both = "[branch]\nland = 'owner'\nexplainer = false\n"
    found = given(tmp_path, team="[branch]\nland = 'agent'\n", local=both).loaded()
    assert (found.settings.branch.land, found.settings.branch.explainer) == (
        "owner",
        False,
    )


def test_the_projects_file_refuses_it(tmp_path: Path) -> None:
    with pytest.raises(Refusal) as caught:
        given(tmp_path, team="[branch]\nexplainer = false\n").loaded()
    assert caught.value.code == "settings-key"
    assert (
        caught.value.why == ".lem/settings.toml: branch.explainer is no key of [branch]"
    )


@pytest.mark.parametrize("place", ["local", "home"], ids=slug)
def test_his_own_file_takes_only_false(tmp_path: Path, place: str) -> None:
    with pytest.raises(Refusal) as caught:
        given(tmp_path, **{place: "[branch]\nexplainer = true\n"}).loaded()
    assert caught.value.code == "settings"
    assert caught.value.fix == OWN_EXPLAINER


@pytest.mark.parametrize(
    ("scope", "named"), [(Scope.home, HOME), (Scope.local, LOCAL_NAME)], ids=slug
)
def test_set_writes_off_and_default_takes_it_out(
    tmp_path: Path, scope: Scope, named: str
) -> None:
    setup = given(tmp_path, team="[branch]\nbase = 'main'\n")
    path = (
        setup.home / "settings.toml" if scope == Scope.home else setup.checkout / LOCAL
    )
    said = set_in(setup, "branch.explainer", "false", scope)
    assert (said.line, said.source) == ("explainer = false", named)
    assert tomllib.loads(path.read_text())["branch"] == {"explainer": False}
    assert setup.loaded().settings.branch.explainer is False
    back = set_in(setup, "branch.explainer", "default", scope)
    assert back.source == DEFAULT
    assert setup.loaded().settings.branch.explainer is True
