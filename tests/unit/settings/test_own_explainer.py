"""`branch.explainer` (criterion 9 of `docs/plans/2026-12-07-explainer-at-each-approval.md`): no
setting turns the explainer pages off. An old `branch.explainer = false` line in the developer's
own two files still loads for one release, nothing reads it (a merge that is his still owes its
page), and `lem doctor` says that it is ignored and names the line that removes it. The project's
file refuses the key, as it did."""

import tomllib
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.landing import explainer_page, explainer_seen
from lem.cli.doctor.old_settings import IGNORED, explainer_rows
from lem.cli.doctor.rows import gathered
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.settings.personal import OWN_EXPLAINER
from lem.settings.places import LOCAL, Scope
from lem.store import places, tasks
from unit.landing.merges import opened
from unit.landing.worlds import READ, TIP
from unit.settings.doctor.stage import Stage, named
from unit.settings.given import committed, given, slug
from unit.settings.test_set import set_in
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

DEFAULT = "Lem's default"
LOCAL_NAME = ".lem/settings.local.toml"
HOME = "~/config/lem/settings.toml"
OFF = "[branch]\nexplainer = false\n"
SKILL = "plannotator-visual-explainer"


def test_no_line_says_nothing_in_the_doctor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(monkeypatch, {})
    found = given(tmp_path, team="[branch]\nbase = 'main'\n").loaded()
    assert found.settings.branch.explainer is True
    assert found.sources["branch.explainer"] == DEFAULT
    assert explainer_rows(Stage(tmp_path / "machine").look()) == ()


@pytest.mark.parametrize(
    ("place", "named_file"), [("local", LOCAL_NAME), ("home", HOME)], ids=slug
)
def test_criterion_9_an_old_line_still_loads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, place: str, named_file: str
) -> None:
    committed(monkeypatch, {})
    found = given(tmp_path, team="[branch]\nbase = 'main'\n", **{place: OFF}).loaded()
    assert found.settings.branch.explainer is False
    assert found.sources["branch.explainer"] == named_file


def test_off_beside_his_land_keeps_both(tmp_path: Path) -> None:
    both = "[branch]\nland = 'owner'\nexplainer = false\n"
    found = given(tmp_path, team="[branch]\nland = 'agent'\n", local=both).loaded()
    assert (found.settings.branch.land, found.settings.branch.explainer) == (
        "owner",
        False,
    )


def test_criterion_9_doctor_says_the_home_line_is_ignored_and_can_be_removed(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    stage.write("config/lem/settings.toml", OFF)
    row = named(gathered(stage.look()), IGNORED)
    assert (row.need, row.found) == ("optional", False)
    assert row.detail == (
        f"branch.explainer = false in {stage.lem_home / 'settings.toml'}, and Lem ignores "
        "it: every approval and every pull request gets its explainer page"
    )
    assert "can remove the line" in row.used_for
    assert row.line == "lem settings set branch.explainer default --home"


def test_criterion_9_doctor_names_the_local_line_by_its_own_file(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    checkout = stage.repository()
    stage.write(f"repo/{LOCAL_NAME}", OFF)
    (row,) = explainer_rows(stage.look(checkout))
    assert LOCAL_NAME in (row.detail or "")
    assert row.line == "lem settings set branch.explainer default --local"


@pytest.mark.usefixtures("skill")
def test_criterion_9_the_old_line_does_nothing_a_merge_of_his_still_owes_its_page(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    (where.checkout / LOCAL).write_text(OFF, encoding="utf-8")
    record = opened()
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    call = replace(READ, verdict="call", why="A look of the owner's.", at=clock.now())
    tasks.create(where.state, replace(record, landing=replace(landing, reads=(call,))))
    task = record.task.slug
    seen = explainer_seen.seen_of(where.checkout, task)
    said = explainer_page.told(seen)
    assert (said.owed, said.why, said.tip) == (True, None, TIP)
    folder = places.task_folder(where.state, task)
    assert said.page == str(folder / "explainer" / TIP / "explainer.html")


@pytest.fixture
def skill(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home whose Claude Code loads the explainer's skill."""
    home = tmp_path / "home"
    found = home / ".claude" / "skills" / SKILL / "SKILL.md"
    found.parent.mkdir(parents=True)
    found.write_text("# the skill\n", encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    return home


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
    assert "ignores it" in OWN_EXPLAINER


@pytest.mark.parametrize(
    ("scope", "named_file"), [(Scope.home, HOME), (Scope.local, LOCAL_NAME)], ids=slug
)
def test_the_doctors_line_takes_it_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, scope: Scope, named_file: str
) -> None:
    committed(monkeypatch, {})
    setup = given(tmp_path, team="[branch]\nbase = 'main'\n")
    path = (
        setup.home / "settings.toml" if scope == Scope.home else setup.checkout / LOCAL
    )
    said = set_in(setup, "branch.explainer", "false", scope)
    assert (said.line, said.source) == ("explainer = false", named_file)
    assert tomllib.loads(path.read_text())["branch"] == {"explainer": False}
    assert setup.loaded().settings.branch.explainer is False
    back = set_in(setup, "branch.explainer", "default", scope)
    assert back.source == DEFAULT
    assert setup.loaded().settings.branch.explainer is True
