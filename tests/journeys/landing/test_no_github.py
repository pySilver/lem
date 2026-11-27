"""A task that ended in a repository that GitHub does not know, on a real repository and the
`gh` adapter (`lem.adapters.forge_gh`): its cleanup reads this machine's git alone, with no fetch
and no look at the forge, so it runs there as anywhere.

Three such origins: a local folder, which the adapter refuses by name; an address on GitHub that
git reaches through `url.<origin>.insteadOf` but GitHub does not know, which `gh` answers with
"Could not resolve to a Repository" (two-mac-trial on the Mac mini, 2026-11-27); and an address
git cannot reach at all, so a fetch would fail. Beside them: a checkout with no origin base, an
answered task, a dropped task whose pull request is open on the forge, and the owner's row of the
dropped task's cleanup, which leaves with its worktree. Before the drop, the step that asks GitHub
there is refused `unknown-repo`, with exit 1.
"""

import dataclasses
import stat
from datetime import timedelta
from typing import TYPE_CHECKING, cast

import pytest

from fakes.repo import git_env, run_git
from journeys.test_skeleton import BRANCH, JOURNEY, SLUG, built, command, made, upto
from lem.adapters import forge_gh
from lem.app import wiring
from lem.app.owner import looking, scope
from lem.app.sessions import acts, log
from lem.app.sessions.here import Here
from lem.model.owner import need, verbs
from lem.ports.place import Place
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from journeys.test_skeleton import Envelope, World
    from lem.ports.forge import Forge
    from lem.records.base import Moment

type Capsys = pytest.CaptureFixture[str]
# The address origin names in the trial's repository, which GitHub does not know.
UNKNOWN = "git@github.com:owner/gone.git"
# What `gh` says for it, in the words it said of the trial's repository (the Mac mini's
# `lem.log`, 2026-11-27).
SAID = "GraphQL: Could not resolve to a Repository with the name 'owner/gone'. (repository)"
GH = f'#!/bin/sh\necho "{SAID}" >&2\nexit 1\n'
DROP = command("task", "move", "SLUG", "dropped", "--line", "the owner stops the trial")
CLEAN = command("land", "clean", "SLUG")
NEXT = command("land", "next", "SLUG")
# Origin's base in the test's checkout, as its last fetch wrote it.
ORIGIN_BASE = "refs/remotes/origin/main"
# The row of a dropped task whose cleanup no session runs.
CLEANS = verbs.CLEANS["dropped"]


def place_of(world: World, environ: dict[str, str]) -> Place:
    """The place of the journey's main checkout, with the command's environment."""
    return Place(checkout=world.checkout, home=world.folder / "home", environ=environ)


def gh_forge(
    monkeypatch: pytest.MonkeyPatch, world: World, origin: str
) -> wiring.Ports:
    """The ports of the journey with the `gh` adapter for the forge, over an origin of the
    kind `origin` names (`folder`, `unknown` or `gone`), and a `gh` on the PATH that knows no
    repository."""
    if origin != "folder":
        reached = (
            world.repo.origin if origin == "unknown" else world.folder / "gone.git"
        )
        run_git(world.checkout, "config", "remote.origin.url", UNKNOWN)
        run_git(world.checkout, "config", f"url.{reached}.insteadOf", UNKNOWN)
    folder = world.folder / "bin"
    folder.mkdir()
    gh = folder / "gh"
    gh.write_text(GH)
    gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
    place = place_of(world, {**git_env(), "PATH": f"{folder}:{git_env()['PATH']}"})
    ports = dataclasses.replace(wiring.bound(place), forge=forge_gh.bind(place))
    monkeypatch.setattr(wiring, "bound", lambda place: ports)
    return ports


def test_the_next_step_of_a_ready_task_where_github_does_not_know_the_repository_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    """Criterion 3: before the drop, `lem land next SLUG` asks GitHub for the task's pull
    request, and GitHub's "Could not resolve to a Repository" is the refusal `unknown-repo`
    with exit 1, the repository by name and the way on, not a fault."""
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    gh_forge(monkeypatch, world, "unknown")
    found = NEXT(capsys, world)
    assert (found["code"], found["ok"]) == (1, False), found
    refusal = found["refusal"]
    assert refusal["code"] == "unknown-repo"
    assert "GitHub does not know the repository owner/gone" in refusal["why"]
    assert "create owner/gone on GitHub" in refusal["fix"]
    assert f"git -C {world.checkout} remote set-url origin" in refusal["fix"]


def kept_branch(cleaned: Envelope, world: World) -> None:
    """The clean ended with the worktree gone, and the branch with its own commit kept, with
    the line that deletes it."""
    assert (cleaned["code"], cleaned["ok"]) == (0, True), cleaned
    assert not world.worktree.exists()
    assert cleaned["result"]["branch_gone"] is False
    assert f"git branch -D {BRANCH}" in cleaned["result"]["branch_left"]
    assert run_git(world.checkout, "branch", "--list", BRANCH) != ""
    assert world.record()["landing"]["phase"] == "ended"


@pytest.mark.parametrize("origin", ["folder", "unknown", "gone"])
def test_a_dropped_task_is_cleaned_where_github_does_not_know_the_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys, origin: str
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    gh_forge(monkeypatch, world, origin)
    dropped = DROP(capsys, world)
    assert dropped["ok"] is True, dropped
    kept_branch(CLEAN(capsys, world), world)


def test_a_checkout_with_no_origin_base_cleans_the_worktree_and_keeps_the_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    """Decision 5: a task cut from the local base after a failed fetch, whose origin git
    cannot reach at its cleanup either; no base is shown to hold the branch, so it stays."""
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    gh_forge(monkeypatch, world, "gone")
    assert run_git(world.checkout, "for-each-ref", ORIGIN_BASE) != ""
    run_git(world.checkout, "update-ref", "-d", ORIGIN_BASE)
    assert run_git(world.checkout, "for-each-ref", ORIGIN_BASE) == ""
    assert DROP(capsys, world)["ok"] is True
    kept_branch(CLEAN(capsys, world), world)


def test_an_answered_task_is_cleaned_where_github_does_not_know_the_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    for _, step in JOURNEY:
        assert step(capsys, world)["ok"] is True
        if step is built:
            break
    gh_forge(monkeypatch, world, "unknown")
    (world.task_folder / "investigation.md").write_text("# The answer\n\nIt says so.\n")
    found = command(
        *("task", "investigated", "SLUG", "--kind", "question", "--call", "answer"),
        *("--line", "the README says receive already"),
    )
    assert found(capsys, world)["ok"] is True
    answered = command("task", "move", "SLUG", "answered", "--line", "answered")
    assert answered(capsys, world)["ok"] is True
    cleaned = CLEAN(capsys, world)
    assert (cleaned["code"], cleaned["ok"]) == (0, True), cleaned
    assert not world.worktree.exists()
    assert cleaned["result"]["branch_gone"] is False
    assert "the answered task's commits" in cleaned["result"]["branch_left"]


@dataclasses.dataclass
class Watched:
    """A forge that records the name of each of its parts a caller reads."""

    inner: object
    asked: list[str] = dataclasses.field(default_factory=list)

    def __getattr__(self, name: str) -> object:
        self.asked.append(name)
        return getattr(self.inner, name)


def test_a_dropped_tasks_open_pull_request_stays_on_the_forge_and_its_cleanup_asks_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    """Criterion 2: the pull request on record is open; the clean removes the worktree and
    leaves the pull request to the owner, with no call to the forge."""
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge-review")
    assert world.record()["landing"]["pull"]["number"] == 1
    assert DROP(capsys, world)["ok"] is True
    ports = wiring.bound(place_of(world, git_env()))
    watched = Watched(inner=ports.forge)
    forge = cast("Forge", watched)
    monkeypatch.setattr(
        wiring, "bound", lambda place: dataclasses.replace(ports, forge=forge)
    )
    kept_branch(CLEAN(capsys, world), world)
    assert watched.asked == []
    assert world.forge.pulls[1].state == "open"


def waits(world: World, ports: wiring.Ports, now: Moment) -> list[str]:
    """What waits for the owner for the task at `now`, read from the state folder as the
    board reads it, each row by its verb."""
    here = Here(where=places.workspace(world.checkout), ports=ports)
    seen = looking.looked(here, now)
    record = tasks.read(world.checkout / places.STATE, SLUG)
    rows = scope.scoped(seen, SLUG, now).rows
    return [verbs.verb(row, record.task, record.landing) for row in rows]


def test_the_owners_row_of_the_dropped_task_leaves_with_its_worktree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    """Criterion 4: the task's session is gone from the terminal and the drop is past the
    grace, so the row is there while the worktree stays, and gone after the clean."""
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    ports = gh_forge(monkeypatch, world, "unknown")
    assert DROP(capsys, world)["ok"] is True
    since = tasks.read(world.checkout / places.STATE, SLUG).task.since
    opened = acts.Open(session="S-GONE", name=SLUG, phase="fast", why="new", at=since)
    log.append(world.task_folder, opened)
    later = since + need.GRACE + timedelta(minutes=1)
    assert waits(world, ports, since) == []
    assert waits(world, ports, later) == [CLEANS]
    assert CLEAN(capsys, world)["ok"] is True
    assert waits(world, ports, later) == []
