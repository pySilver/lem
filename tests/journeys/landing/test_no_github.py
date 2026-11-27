"""A dropped task in a repository that GitHub does not know, on a real repository and the `gh`
adapter (`lem.adapters.forge_gh`): its cleanup reads git alone, so it runs there as anywhere.

Two such origins: a local folder, which the adapter refuses by name, and an address on GitHub
that git reaches through `url.<origin>.insteadOf` but GitHub does not know, which `gh` answers
with "Could not resolve to a Repository" (two-mac-trial on the Mac mini, 2026-11-27).
"""

import dataclasses
import stat
from typing import TYPE_CHECKING

import pytest

from fakes.repo import git_env, run_git
from journeys.test_skeleton import BRANCH, command, made, upto
from lem.adapters import forge_gh
from lem.app import wiring
from lem.ports.place import Place

if TYPE_CHECKING:
    from pathlib import Path

    from journeys.test_skeleton import World

type Capsys = pytest.CaptureFixture[str]
# The address origin names in the trial's repository, which GitHub does not know.
UNKNOWN = "git@github.com:owner/gone.git"
# What `gh` says for it, in the words it said of the trial's repository (the Mac mini's
# `lem.log`, 2026-11-27).
SAID = "GraphQL: Could not resolve to a Repository with the name 'owner/gone'. (repository)"
GH = f'#!/bin/sh\necho "{SAID}" >&2\nexit 1\n'
DROP = command("task", "move", "SLUG", "dropped", "--line", "the owner stops the trial")
CLEAN = command("land", "clean", "SLUG")


def gh_forge(monkeypatch: pytest.MonkeyPatch, world: World, origin: str) -> None:
    """The ports of the journey with the `gh` adapter for the forge, over an origin of the
    kind `origin` names, and a `gh` on the PATH that knows no repository."""
    if origin == "unknown":
        run_git(world.checkout, "config", "remote.origin.url", UNKNOWN)
        run_git(world.checkout, "config", f"url.{world.repo.origin}.insteadOf", UNKNOWN)
    folder = world.folder / "bin"
    folder.mkdir()
    gh = folder / "gh"
    gh.write_text(GH)
    gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
    environ = {**git_env(), "PATH": f"{folder}:{git_env()['PATH']}"}
    place = Place(checkout=world.checkout, home=world.folder / "home", environ=environ)
    ports = dataclasses.replace(wiring.bound(place), forge=forge_gh.bind(place))
    monkeypatch.setattr(wiring, "bound", lambda place: ports)


@pytest.mark.parametrize("origin", ["folder", "unknown"])
def test_a_dropped_task_is_cleaned_where_github_does_not_know_the_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys, origin: str
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    gh_forge(monkeypatch, world, origin)
    dropped = DROP(capsys, world)
    assert dropped["ok"] is True, dropped
    cleaned = CLEAN(capsys, world)
    assert (cleaned["code"], cleaned["ok"]) == (0, True), cleaned
    assert not world.worktree.exists()
    assert cleaned["result"]["branch_gone"] is False
    assert f"git branch -D {BRANCH}" in cleaned["result"]["branch_left"]
