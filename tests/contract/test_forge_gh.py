"""The `gh` adapter (`lem.adapters.forge_gh`) against the `Forge` port's contract, with a stand-in
for `gh` on the test's PATH (`gh_standin.py`): a `LocalForge` over a real origin, answered in
gh's own JSON, that records every call. No call leaves the machine.

Besides the contract: a merge pins the head it was given with `--match-head-commit`, as GitHub
reads that flag, so GitHub merges no head that Lem did not check. A start again's close
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, task 1; criterion 5) posts its
comment of text only and closes the request, with no merge and its branch's copy kept.
"""

import json
import os
import stat
import sys
from dataclasses import dataclass
from pathlib import Path

import msgspec

from contract.suites.forge import TEXT, ForgeContract, no_count
from fakes.repo import RealRepo, git_env, run_git
from lem.adapters import forge_gh
from lem.ports.forge_facts import MergeDone, MergeOutcome
from lem.ports.place import Place

TESTS = Path(__file__).resolve().parents[1]
LAUNCHER = """#!/bin/sh
exec {python} -I -B -c 'import runpy, sys; sys.path.insert(0, "{tests}"); \
runpy.run_module("contract.gh_standin", run_name="__main__")' "$@"
"""
FILES = {"README.md": b"one\n"}
# The origin's address as a checkout of a GitHub repository names it; git reaches the test's
# own origin through `url.<origin>.insteadOf`.
GITHUB = "https://github.com/owner/project.git"
PIN = "--match-head-commit"


@dataclass(frozen=True)
class GhWorld:
    """The adapter, the repository behind the stand-in, and the stand-in's state file."""

    forge: forge_gh.ForgeGh
    repo: RealRepo
    state: Path

    def push(self, branch: str, files: dict[str, bytes | None]) -> str:
        return self.repo.outside_commit(branch, files)

    def head(self, branch: str) -> str | None:
        return self.repo.head_of(branch)

    def settle(self, number: int, outcome: MergeOutcome) -> MergeOutcome:
        return outcome

    def calls(self) -> list[list[str]]:
        """Every call of gh, in order."""
        return json.loads(self.state.read_text()).get("calls", [])


def gh_world(folder: Path) -> GhWorld:
    """A real repository, the stand-in for `gh` first on the PATH, and the adapter over them."""
    repo = RealRepo.init(folder / "repo", dict(FILES))
    run_git(repo.checkout, "config", "remote.origin.url", GITHUB)
    run_git(repo.checkout, "config", f"url.{repo.origin}.insteadOf", GITHUB)
    state = folder / "gh-state.json"
    begun = {
        "origin": str(repo.origin),
        "checkout": str(repo.checkout),
        "teammate": str(repo.teammate),
    }
    state.write_bytes(msgspec.json.encode(begun))
    bin_folder = folder / "bin"
    bin_folder.mkdir()
    launcher = bin_folder / "gh"
    launcher.write_text(LAUNCHER.format(python=sys.executable, tests=TESTS))
    launcher.chmod(launcher.stat().st_mode | stat.S_IXUSR)
    path = f"{bin_folder}{os.pathsep}{os.environ['PATH']}"
    environ = {**git_env(), "PATH": path, "GH_STANDIN_STATE": str(state)}
    place = Place(checkout=repo.checkout, home=folder / "home", environ=environ)
    return GhWorld(forge=forge_gh.bind(place), repo=repo, state=state)


class TestForgeGh(ForgeContract):
    def world(self, folder: Path) -> GhWorld:
        return gh_world(folder)


def test_a_merge_passes_the_proposed_head_as_the_head_github_must_match(
    tmp_path: Path,
) -> None:
    world = gh_world(tmp_path)
    head = world.push("fix-the-login", {"a.txt": b"a\n"})
    draft = world.forge.draft_pull("fix-the-login", "main", "Fix", "body")
    assert draft.draft
    opened = world.forge.ready_pull(draft.number)
    assert not opened.draft
    outcome = world.forge.merge(opened.number, head, "squash", TEXT, at_call=no_count)
    merging = [call for call in world.calls() if call[:2] == ["pr", "merge"]]
    assert len(merging) == 1
    assert PIN in merging[0]
    assert merging[0][merging[0].index(PIN) + 1] == head
    assert isinstance(outcome, MergeDone)
    assert outcome.merged_head == head


def test_a_close_posts_its_comment_then_closes_the_request_and_merges_nothing(
    tmp_path: Path,
) -> None:
    world = gh_world(tmp_path)
    head = world.push("gift-note-export", {"a.txt": b"a\n"})
    opened = world.forge.open_pull("gift-note-export", "main", "Export", "body")
    said = "The work goes on in gift-note-export-2."
    world.forge.close_pull(opened.number, said)
    closed = world.forge.pull(opened.number)
    assert (closed.state, closed.merge_commit) == ("closed", None)
    assert [one.body for one in world.forge.comments(opened.number)] == [said]
    assert world.head("gift-note-export") == head
