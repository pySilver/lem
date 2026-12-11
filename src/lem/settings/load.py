"""Lem's settings for one checkout on this machine: the values in force, each with the file it
comes from (`reading.py` reads and checks the four files).

The team's file is the main checkout's: a task's worktree reads the same settings, so a branch
cannot change the checks, the base or the topics it is judged by. With no team's file Lem is
not set up there, and only the machine's and the developer's files are read.
"""

import os
from typing import TYPE_CHECKING

from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.settings import base, effective, files, land, places, reading
from lem.settings.machine import Machine
from lem.settings.team import Team

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.git import GitFacts

type Environ = Mapping[str, str]

INIT = "lem init --base BRANCH writes it"


class Loaded(Frozen, frozen=True, kw_only=True):
    """The settings in force, each key's `from`, the line that says the team's file is the
    base's commit, not the copy checked out in the main checkout, and whether only the
    developer's own files make the merge the owner's (`land.own_only`)."""

    settings: effective.Effective
    sources: dict[str, str]
    notice: str | None = None
    own_land: bool = False


def settings_of(
    checkout: Path | None,
    environ: Environ | None = None,
    git: GitFacts | None = None,
    home: Path | None = None,
) -> Loaded:
    """The settings in force for `checkout`, a main checkout where Lem is set up, or None
    outside one; the environment is the process's unless named, and Lem's home folder is
    `home`, else the one the environment names."""
    given = os.environ if environ is None else environ
    found = home or paths.home(given)
    return loaded(reading.Where(checkout=checkout, home=found, environ=given, git=git))


def loaded(where: reading.Where) -> Loaded:
    """The settings in force for the files of `where`, each checked."""
    named = reading.read(where)
    in_force = files.converted(
        effective.merged(named), effective.Effective, "the settings"
    )
    return Loaded(
        settings=in_force,
        sources=effective.sources(named),
        notice=notice_of(named, where),
        own_land=land.own_only(named, where.mine()),
    )


def notice_of(named: list[effective.Named], where: reading.Where) -> str | None:
    """The line that says the team's file is the base's commit, or None: that the main
    checkout is not on the base, or, on the base, that origin's copy is newer than its own."""
    said = (base.copy_of(name) for _, name in named)
    copy = next((one for one in said if one), None)
    if copy is None or where.checkout is None:
        return None
    held = copy.removeprefix(base.ORIGIN_COPY)
    if not base.on_base(where.checkout, where.git, copy):
        return (
            f"the main checkout is not on {held}, so Lem reads {places.TEAM} as {copy}'s "
            "newest commit has it, not the copy checked out there"
        )
    return (
        f"Lem reads {places.TEAM} as {copy} has it, newer than the commit of {held} the "
        "main checkout is on"
    )


def onboarded(checkout: Path, git: GitFacts | None = None) -> bool:
    """Whether Lem is set up in the main checkout `checkout`, by the reader of the team's file
    (`base.py`): a branch checked out there that deletes the file leaves Lem set up while the
    base holds it. Refused as the reader refuses."""
    body, _ = base.team_text(checkout, git)
    return body is not None


def team_of(checkout: Path) -> Team:
    """The team's settings of the main checkout `checkout`; refused where Lem is not set up
    (`base.held`), and when the team's or the local file does not read."""
    where = reading.Where(
        checkout=checkout, home=paths.home(os.environ), environ=os.environ
    )
    team, name = reading.read(where, places.TEAM_ONLY)[0]
    if not base.held(checkout, name):
        path = checkout / places.TEAM
        raise Refusal("no-settings", f"{path} is not there", INIT)
    reading.read(where, (places.Scope.local,))
    return files.converted(team, Team, name)


def base_of(team: Team) -> str:
    """The base branch; refused when the settings name none."""
    if team.branch.base is None:
        raise Refusal(
            "no-base",
            f"{places.TEAM} names no branch.base, so a task has nothing to start from",
            f"write branch.base into {places.TEAM}",
        )
    return team.branch.base


def machine_of(home: Path, environ: Mapping[str, str]) -> Machine:
    """This machine's file in Lem's home folder `home`, checked; its defaults when it is not
    there. `environ` names the file in a refusal (`~/.config/lem/machine.toml`)."""
    where = reading.Where(checkout=None, home=home, environ=environ)
    tables, name = reading.read(where, (places.Scope.machine,))[0]
    return files.converted(tables, Machine, name)
