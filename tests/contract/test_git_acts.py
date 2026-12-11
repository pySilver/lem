"""The acts of the `Git` port on real git, in a throwaway repository with a bare origin
(`docs/plans/2026-12-11-suite-git-acts-and-cleanup.md`, area 3 of the merged list).

C058: the base checkout follows origin only by a fast-forward to the commit the call read of the
ref. A checkout on another branch, a detached one, one with a local commit and one whose history
went apart from origin's are each refused, with the head and the files as they were.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.repo import RealRepo, git_env, run_git, write
from lem.adapters import git_cli
from lem.adapters.git_cli_shell import Shell
from lem.ports.git_facts import GitRefused
from lem.ports.place import Place

if TYPE_CHECKING:
    from pathlib import Path

ORIGIN_MAIN = "origin/main"
STATES = ("another-branch", "detached", "local-commit", "diverged")


@pytest.fixture
def repo(tmp_path: Path) -> RealRepo:
    """A repository whose `main` is on origin, with one file."""
    return RealRepo.init(tmp_path, {"kept": b"initial"})


def adapter(repo: RealRepo) -> git_cli.GitCli:
    """The real adapter over the repository."""
    return git_cli.bind(
        Place(checkout=repo.checkout, home=repo.checkout.parent, environ=git_env())
    )


def local_commit(repo: RealRepo) -> None:
    """A commit of the owner's on the main checkout's branch, which origin lacks."""
    write(repo.checkout, {"mine": b"the owner's"})
    run_git(repo.checkout, "add", "mine")
    run_git(repo.checkout, "commit", "--quiet", "--message", "the owner's own commit")


@pytest.mark.parametrize("state", STATES)
def test_a_fast_forward_refuses_a_checkout_it_cannot_follow(
    repo: RealRepo, state: str
) -> None:
    if state == "another-branch":
        run_git(repo.checkout, "switch", "--quiet", "--create", "mine")
    elif state == "detached":
        run_git(repo.checkout, "switch", "--quiet", "--detach")
    else:
        local_commit(repo)
    if state != "local-commit":
        repo.outside_commit("main", {"remote": b"a teammate's"})
        run_git(repo.checkout, "fetch", "--quiet", "origin")
    head = run_git(repo.checkout, "rev-parse", "HEAD")
    made = adapter(repo).fast_forward(repo.checkout, ORIGIN_MAIN)
    assert isinstance(made, GitRefused), f"the {state} checkout followed to {made}"
    assert run_git(repo.checkout, "rev-parse", "HEAD") == head
    assert not (repo.checkout / "remote").exists()
    assert (repo.checkout / "kept").read_bytes() == b"initial"
    assert not run_git(repo.checkout, "status", "--porcelain")


def test_a_fast_forward_lands_on_the_commit_it_read(
    repo: RealRepo, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = repo.outside_commit("main", {"remote": b"first"})
    run_git(repo.checkout, "fetch", "--quiet", "origin")
    later = repo.outside_commit("main", {"remote": b"later"})

    def read_then_fetched(git: Shell, where: Path, rev: str) -> str | None:
        """The commit of `rev`; once the call read origin's base, a fetch brings a teammate's
        later commit there, as a fetch that runs beside it does."""
        found = Shell.commit_at(git, where, rev)
        if rev == ORIGIN_MAIN:
            run_git(where, "fetch", "--quiet", "origin")
        return found

    monkeypatch.setattr(git_cli.GitCli, "commit_at", read_then_fetched)
    made = adapter(repo).fast_forward(repo.checkout, ORIGIN_MAIN)
    assert made == first, f"the checkout followed to {made}, not to {first}"
    assert run_git(repo.checkout, "rev-parse", "HEAD") == first != later
    assert (repo.checkout / "remote").read_bytes() == b"first"
