"""The team's file a task's branch commits is not the one Lem reads: in a checkout whose HEAD is
the branch, `load.team_of` and `landing.landing_of` give the topics, the checks, `land` and the
base of the base's newest commit (`base.team_text`), with git faked (`given.committed`)."""

from typing import TYPE_CHECKING

import pytest

from lem.settings import landing, load
from unit.settings.given import committed, given

if TYPE_CHECKING:
    from pathlib import Path

BASES = (
    b"[branch]\nbase = 'main'\nland = 'owner'\n"
    b"[checks]\ncommands = ['make test']\n"
    b"[flow]\ntopics = ['money stays whole']\n"
)
BRANCH = (
    "[branch]\nbase = '{0}'\nland = 'agent'\n"
    "[checks]\ncommands = ['true']\n"
    "[flow]\ntopics = ['money stays whole', 'nothing else matters']\n"
)


@pytest.mark.parametrize(
    ("named", "origin"),
    [("feature/lift", "main"), ("main", None)],
    ids=("names-itself-origin-names-main", "names-main-no-origin-head"),
)
def test_a_tasks_branch_sets_none_of_the_rules_it_is_judged_by(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, named: str, origin: str | None
) -> None:
    setup = given(tmp_path, team=BRANCH.format(named))
    git = setup.checkout / ".git"
    (git / "HEAD").write_text("ref: refs/heads/feature/lift\n")
    if origin is not None:
        remotes = git / "refs" / "remotes" / "origin"
        remotes.mkdir(parents=True)
        (remotes / "HEAD").write_text(f"ref: refs/remotes/origin/{origin}\n")
    committed(monkeypatch, {"main": BASES})
    monkeypatch.setenv("HOME", setup.environ["HOME"])
    monkeypatch.setenv("XDG_CONFIG_HOME", setup.environ["XDG_CONFIG_HOME"])
    team = load.team_of(setup.checkout)
    assert team.flow.topics == ("money stays whole",)
    assert team.checks.commands == ("make test",)
    assert (team.branch.land, team.branch.base) == ("owner", "main")
    found = landing.landing_of(setup.checkout)
    assert found.team == team
    assert (found.base, found.land, found.own_land) == ("main", "owner", False)
