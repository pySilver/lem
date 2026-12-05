"""A developer's own default for who merges: his home file and his local file may say
`branch.land = "owner"`, and of the rest of `[branch]` only `explainer = false`
(`test_own_explainer.py`), and the merge is the owner's when any of the three files says it
(`settings/land.py`); `from` names the nearest file that says it."""

import itertools
import os
import tomllib
from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.repo import RealRepo
from lem.kernel.errors import Refusal
from lem.settings import landing
from lem.settings.personal import OWN_LAND
from lem.settings.places import LOCAL, Scope
from lem.settings.show import shown
from unit.settings.given import Given, given, slug
from unit.settings.test_set import set_in

if TYPE_CHECKING:
    from pathlib import Path

DEFAULT = "Lem's default"
TEAM = ".lem/settings.toml"
LOCAL_NAME = ".lem/settings.local.toml"
HOME = "~/config/lem/settings.toml"
OWNER_LINE = "[branch]\nland = 'owner'\n"


def branch(value: str | None) -> str | None:
    """A file whose `[branch]` holds `land = VALUE`; None, no file."""
    return None if value is None else f"[branch]\nland = '{value}'\n"


def homed(monkeypatch: pytest.MonkeyPatch, setup: Given) -> None:
    """The process's home folder of Lem, the one of `setup`, as a landing reads it."""
    monkeypatch.setenv("HOME", setup.environ["HOME"])
    monkeypatch.setenv("XDG_CONFIG_HOME", setup.environ["XDG_CONFIG_HOME"])


def files_of(team: str | None, local: str | None, home: str | None) -> dict[str, str]:
    """The files of a case: the team's file always, empty when it says nothing of `land`."""
    named = {"local": branch(local), "home": branch(home)}
    return {"team": branch(team) or ""} | {
        place: text for place, text in named.items() if text is not None
    }


# Each case the developer's files allow: the team's, the local and the home file's
# `branch.land` (None, no line), then the value in force, its `from`, and whether only his own
# files make the merge his.
JOINED = [
    (None, None, None, "agent", DEFAULT, False),
    ("agent", None, None, "agent", TEAM, False),
    ("owner", None, None, "owner", TEAM, False),
    (None, "owner", None, "owner", LOCAL_NAME, True),
    ("agent", "owner", None, "owner", LOCAL_NAME, True),
    ("owner", "owner", None, "owner", LOCAL_NAME, False),
    (None, None, "owner", "owner", HOME, True),
    ("agent", None, "owner", "owner", HOME, True),
    ("owner", None, "owner", "owner", TEAM, False),
    (None, "owner", "owner", "owner", LOCAL_NAME, True),
    ("agent", "owner", "owner", "owner", LOCAL_NAME, True),
    ("owner", "owner", "owner", "owner", LOCAL_NAME, False),
]


@pytest.mark.parametrize(
    ("team", "local", "home", "land", "source", "own"), JOINED, ids=slug
)
def test_the_merge_is_the_owners_when_any_of_the_three_files_says_so(
    tmp_path: Path,
    team: str | None,
    local: str | None,
    home: str | None,
    land: str,
    source: str,
    *,
    own: bool,
) -> None:
    setup = given(tmp_path, **files_of(team, local, home))
    found = setup.loaded()
    assert found.settings.branch.land == land
    assert found.sources["branch.land"] == source
    assert found.own_land is own
    said = shown(setup.checkout, setup.environ)
    assert said.settings is not None
    assert (said.settings.branch.land, said.sources["branch.land"]) == (land, source)


# Every case where a developer's own file says "agent": the other 15 of the 27.
REFUSED = [
    (team, local, home)
    for team, local, home in itertools.product(
        (None, "agent", "owner"), (None, "agent", "owner"), (None, "agent", "owner")
    )
    if "agent" in (local, home)
]


@pytest.mark.parametrize(("team", "local", "home"), REFUSED, ids=slug)
def test_a_developers_own_agent_is_refused_with_why(
    tmp_path: Path, team: str | None, local: str | None, home: str | None
) -> None:
    with pytest.raises(Refusal) as caught:
        given(tmp_path, **files_of(team, local, home)).loaded()
    assert caught.value.code == "settings"
    assert caught.value.fix == OWN_LAND
    named = LOCAL_NAME if local == "agent" else HOME
    assert caught.value.why.startswith(f"{named}: ")
    assert "branch.land" in caught.value.why


def test_the_refusals_line_says_why() -> None:
    assert OWN_LAND == (
        'only branch.land = "owner" and branch.explainer = false here: the owner\'s own file '
        "can make the merge his, and cannot give the project's merge to the agent; "
        ".lem/settings.toml holds the rest of [branch]"
    )


@pytest.mark.parametrize(
    ("place", "line", "key"),
    [
        ("home", "base = 'main'", "branch.base"),
        ("home", "one_lab = 'agent'", "branch.one_lab"),
        ("local", "history = 'keep'", "branch.history"),
        ("home", "protected = ['main']", "branch.protected"),
        ("local", "lnad = 'owner'", "branch.lnad"),
    ],
    ids=slug,
)
def test_any_other_key_of_branch_in_his_own_file_is_refused_with_why(
    tmp_path: Path, place: str, line: str, key: str
) -> None:
    with pytest.raises(Refusal) as caught:
        given(tmp_path, **{place: f"[branch]\n{line}\n"}).loaded()
    assert caught.value.code == "settings-key"
    named = HOME if place == "home" else LOCAL_NAME
    assert caught.value.why == f"{named}: {key} is no key of [branch]"
    assert caught.value.fix == OWN_LAND


def test_the_machines_file_may_not_hold_branch(tmp_path: Path) -> None:
    with pytest.raises(Refusal) as caught:
        given(tmp_path, machine="[branch]\nland = 'owner'\n").loaded()
    assert caught.value.code == "table-place"
    assert caught.value.fix == f"move [branch] to {HOME} or {TEAM} or {LOCAL_NAME}"


@pytest.mark.parametrize(
    ("scope", "named"), [(Scope.home, HOME), (Scope.local, LOCAL_NAME)], ids=slug
)
def test_set_writes_his_own_owner_and_default_takes_it_out(
    tmp_path: Path, scope: Scope, named: str
) -> None:
    setup = given(tmp_path, team="[branch]\nbase = 'main'\nland = 'agent'\n")
    path = (
        setup.home / "settings.toml" if scope == Scope.home else setup.checkout / LOCAL
    )
    said = set_in(setup, "branch.land", "owner", scope)
    assert (said.line, said.in_force, said.source) == ('land = "owner"', "owner", named)
    assert said.said == f"branch.land is from {named}"
    assert tomllib.loads(path.read_text())["branch"] == {"land": "owner"}
    assert setup.loaded().settings.branch.land == "owner"
    back = set_in(setup, "branch.land", "default", scope)
    assert (back.in_force, back.source) == ("agent", TEAM)
    assert back.said == f"branch.land is from {TEAM}; {named} names none"
    assert not path.exists()


@pytest.mark.parametrize("scope", [Scope.home, Scope.local], ids=slug)
def test_set_refuses_his_own_agent_and_writes_nothing(
    tmp_path: Path, scope: Scope
) -> None:
    setup = given(tmp_path, team="[branch]\nland = 'owner'\n")
    with pytest.raises(Refusal) as caught:
        set_in(setup, "branch.land", "agent", scope)
    assert caught.value.fix == OWN_LAND
    assert not (setup.home / "settings.toml").exists()
    assert not (setup.checkout / LOCAL).exists()


def test_set_refuses_another_key_of_branch_in_his_own_file(tmp_path: Path) -> None:
    setup = given(tmp_path)
    with pytest.raises(Refusal) as caught:
        set_in(setup, "branch.base", "main", Scope.home)
    assert caught.value.code == "settings-key"
    assert caught.value.fix == OWN_LAND
    assert not (setup.home / "settings.toml").exists()


def test_set_machine_refuses_branch_with_the_two_files_that_hold_it(
    tmp_path: Path,
) -> None:
    with pytest.raises(Refusal) as caught:
        set_in(given(tmp_path), "branch.land", "owner", Scope.machine)
    assert caught.value.code == "table-place"
    assert caught.value.fix == "write it with --home or --local"


def test_the_command_writes_it_and_show_says_the_value_and_its_file(
    tmp_path: Path,
) -> None:
    team = b"[branch]\nbase = 'main'\nland = 'agent'\n"
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": team})
    environ = {**os.environ, "XDG_CONFIG_HOME": str(tmp_path / "config")}
    ran = lem(
        "settings",
        "set",
        "branch.land",
        "owner",
        "--home",
        cwd=repo.checkout,
        env=environ,
    )
    assert ran.code == 0, ran.stdout + ran.stderr
    found = lem("settings", "show", cwd=repo.checkout, env=environ).result()
    assert isinstance(found, dict)
    assert found["settings"]["branch"]["land"] == "owner"
    assert found["from"]["branch.land"].endswith("config/lem/settings.toml")


@pytest.mark.parametrize(
    ("team", "home", "land", "own"),
    [
        ("agent", None, "agent", False),
        ("agent", "owner", "owner", True),
        ("owner", "owner", "owner", False),
        ("owner", None, "owner", False),
    ],
    ids=slug,
)
def test_the_landing_reads_the_joined_value_and_whose_word_it_is(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    team: str,
    home: str | None,
    land: str,
    *,
    own: bool,
) -> None:
    files = {"team": f"[branch]\nbase = 'main'\nland = '{team}'\n"}
    if home is not None:
        files["home"] = f"[branch]\nland = '{home}'\n"
    setup = given(tmp_path, **files)
    homed(monkeypatch, setup)
    found = landing.landing_of(setup.checkout)
    assert (found.land, found.own_land, found.base) == (land, own, "main")
    assert found.team.branch.land == team


def test_the_landing_reads_his_local_file_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    setup = given(tmp_path, team="[branch]\nbase = 'main'\n", local=OWNER_LINE)
    homed(monkeypatch, setup)
    found = landing.landing_of(setup.checkout)
    assert (found.land, found.own_land) == ("owner", True)


def test_a_file_of_the_release_before_with_no_branch_reads_as_before(
    tmp_path: Path,
) -> None:
    found = given(
        tmp_path,
        team="[branch]\nland = 'agent'\n",
        local="[naps]\non = false\n",
        home="[ask]\nstyle = 'bold'\n",
    ).loaded()
    assert (found.settings.branch.land, found.sources["branch.land"]) == ("agent", TEAM)
    assert found.own_land is False
