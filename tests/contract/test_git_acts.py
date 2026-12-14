"""The acts of the `Git` port on real git, with a bare origin for the cases that need one
(`docs/plans/2026-12-11-suite-git-acts-and-cleanup.md`, area 3 of the merged list).

C051 and C052 (`git-push`): a push sends the commit it names, not the branch's later head, and a
push whose lease origin no longer holds is refused, with origin's other commit kept. C056 and C057
(`git-delete`): a branch, local or origin's, is deleted only at the commit named, and a worktree
with changes is not removed. C058: the base checkout follows origin only by a fast-forward to the
commit the call read of the ref. A checkout on another branch, a detached one, one with a local
commit and one whose history went apart from origin's are each refused, with the head and the
files as they were. C060: a reset refuses a worktree with changes, a path git ignores that it
would write, and a head that moved after its first read, and keeps the bytes of each.

The tag of a start again (`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, task 1;
criterion 3) is made at the commit named, on this checkout only, and a tag of that name at another
commit stays where it is: Lem moves no tag.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.repo import RealRepo, git_env, local_checkout, run_git, write
from lem.adapters import git_cli, git_cli_acts
from lem.adapters.forge_gh_pulls import Refs
from lem.adapters.git_cli_shell import Shell
from lem.ports.faults import Unanswered
from lem.ports.git_facts import GitRefused
from lem.ports.place import Place

if TYPE_CHECKING:
    from pathlib import Path

ORIGIN_MAIN = "origin/main"
STATES = ("another-branch", "detached", "local-commit", "diverged")
TASK = "task"
KEEP = "keep"
LOCAL = b"local data"
FILES = {"kept": b"initial", "other": b"saved"}


@pytest.fixture
def repo(tmp_path: Path) -> RealRepo:
    """A repository whose `main` is on origin, with two files."""
    return RealRepo.init(tmp_path, FILES)


def adapter(checkout: Path) -> git_cli.GitCli:
    """The real adapter over the repository."""
    return git_cli.bind(
        Place(checkout=checkout, home=checkout.parent, environ=git_env())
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
    made = adapter(repo.checkout).fast_forward(repo.checkout, ORIGIN_MAIN)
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
    made = adapter(repo.checkout).fast_forward(repo.checkout, ORIGIN_MAIN)
    assert made == first, f"the checkout followed to {made}, not to {first}"
    assert run_git(repo.checkout, "rev-parse", "HEAD") == first != later
    assert (repo.checkout / "remote").read_bytes() == b"first"


def next_head(repo: RealRepo, message: str) -> str:
    """A new commit on the main checkout's branch, which origin lacks."""
    run_git(repo.checkout, "commit", "--quiet", "--allow-empty", "--message", message)
    return run_git(repo.checkout, "rev-parse", "HEAD")


@pytest.mark.parametrize("row", ["named-commit", "lease"])
def test_a_push_sends_the_named_commit_and_keeps_a_commit_it_did_not_lease(
    repo: RealRepo, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    lease = run_git(repo.checkout, "rev-parse", "HEAD")
    if row == "lease":
        # Lem pushed A last; a teammate's fast-forward T of A lands after Lem read origin.
        run_git(
            repo.checkout, "push", "--quiet", "origin", f"{lease}:refs/heads/{TASK}"
        )
        kept = next_head(repo, "the teammate's")
        run_git(repo.checkout, "push", "--quiet", "origin", f"{kept}:refs/heads/{TASK}")
        monkeypatch.setattr(git_cli_acts.Rewrite, "on_origin", lambda *_: lease)
        named = next_head(repo, "Lem's")
    else:
        named = next_head(repo, "the checked tip")
        kept = next_head(repo, "a later commit")
        lease = None
    made = adapter(repo.checkout).push(repo.checkout, TASK, lease, commit=named)
    if row == "lease":
        assert isinstance(made, GitRefused), f"the push over the lease sent {made}"
        assert made.lease, made.said
        assert repo.head_of(TASK) == kept, "origin lost the teammate's commit"
    else:
        assert made == named
        assert repo.head_of(TASK) == named != kept, "the push sent the later head"


@pytest.mark.parametrize("row", ["local-branch", "origin-branch", "dirty-worktree"])
def test_a_delete_acts_only_at_the_commit_named_and_no_dirty_worktree_goes(
    repo: RealRepo, row: str
) -> None:
    old = run_git(repo.checkout, "rev-parse", "HEAD")
    new = next_head(repo, "a commit made after the read")
    run_git(repo.checkout, "branch", KEEP, new)
    run_git(repo.checkout, "push", "--quiet", "origin", KEEP)
    if row == "dirty-worktree":
        tree = repo.checkout.parent / "tree"
        run_git(repo.checkout, "worktree", "add", "--quiet", str(tree), KEEP)
        (tree / "kept").write_bytes(LOCAL)
        with pytest.raises(Unanswered):
            adapter(repo.checkout).worktree_remove(repo.checkout, tree)
        assert (tree / "kept").read_bytes() == LOCAL, "the worktree's change is lost"
        return
    if row == "origin-branch":
        forge = Refs(checkout=repo.checkout, environ=git_env())
        assert not forge.delete_ref(f"refs/heads/{KEEP}", old)
        assert repo.head_of(KEEP) == new, "origin's branch went at another commit"
        assert forge.delete_ref(f"refs/heads/{KEEP}", new)
        assert repo.head_of(KEEP) is None
        return
    git = adapter(repo.checkout)
    assert not git.branch_delete(repo.checkout, KEEP, old)
    assert run_git(repo.checkout, "rev-parse", KEEP) == new, "the branch went"
    assert git.branch_delete(repo.checkout, KEEP, new)


def test_a_tag_is_made_at_the_commit_named_and_one_at_another_commit_stays(
    repo: RealRepo,
) -> None:
    old = run_git(repo.checkout, "rev-parse", "HEAD")
    new = next_head(repo, "a commit made after the tag")
    git = adapter(repo.checkout)
    name = f"lem/again/{TASK}"
    assert git.tag(repo.checkout, name, old) is None
    assert git.tag(repo.checkout, name, old) is None
    assert isinstance(git.tag(repo.checkout, name, new), GitRefused)
    assert run_git(repo.checkout, "rev-parse", f"refs/tags/{name}") == old
    assert run_git(repo.origin, "tag", "--list") == ""


def commit_after_the_tip_check(
    monkeypatch: pytest.MonkeyPatch, made: list[str]
) -> None:
    """Make a commit in the checkout once the reset read its head and asks whether the
    worktree is clean, as a builder's commit beside the reset does."""
    clean = git_cli_acts.clean

    def checked(shell: Shell, where: Path, *, untracked: bool = True) -> bool:
        found = clean(shell, where, untracked=untracked)
        write(where, {"c.txt": b"new work"})
        run_git(where, "add", "c.txt")
        run_git(where, "commit", "--quiet", "--message", "new work")
        made.append(run_git(where, "rev-parse", "HEAD"))
        return found

    monkeypatch.setattr(git_cli_acts, "clean", checked)


@pytest.mark.parametrize("row", ["dirty", "ignored", "moved-after-the-check"])
def test_a_reset_refuses_and_keeps_the_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    tree = local_checkout(tmp_path, FILES)
    old = run_git(tree, "rev-parse", "HEAD")
    run_git(tree, "rm", "--quiet", "kept")
    run_git(tree, "commit", "--quiet", "--message", "remove kept")
    head = run_git(tree, "rev-parse", "HEAD")
    made: list[str] = []
    path = tree / ("kept" if row == "ignored" else "other")
    if row == "ignored":
        write(tree, {".git/info/exclude": b"kept\n"})
    if row == "moved-after-the-check":
        commit_after_the_tip_check(monkeypatch, made)
    else:
        path.write_bytes(LOCAL)
    refused = adapter(tree).reset(tree, old, head)
    assert isinstance(refused, GitRefused), f"the {row} worktree was reset to {refused}"
    assert run_git(tree, "rev-parse", "HEAD") == (made[0] if made else head)
    if made:
        assert (tree / "c.txt").read_bytes() == b"new work"
        assert path.read_bytes() == b"saved"
    else:
        assert path.read_bytes() == LOCAL, f"the {row} bytes are lost"
