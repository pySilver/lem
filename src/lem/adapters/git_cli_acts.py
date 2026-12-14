"""The acts of the `Git` port through real git: a task branch's rewrite (`GitRewrite`) and the
worktrees and branches (`GitBranches`), and a tag (`GitTags`).

A merge makes a merge commit of the ref named, never a fast-forward and never a rebase; one that
stops on a conflict stays for a builder to resolve, and one git refuses leaves nothing behind. A
merge already in progress is refused and left as it is: only a merge the call started is ever
aborted. A
push sends the commit named, never what the branch holds by then, with a lease on the commit
Lem pushed last, or on no branch at all when it is new (`landing.md` H 3); a branch moves back
or is deleted only at the commit named, and is never deleted while a worktree has it.
"""

from typing import TYPE_CHECKING

from lem.adapters import git_cli_worktrees as worktrees
from lem.adapters.git_cli_facts import clean
from lem.adapters.git_cli_ref import reset_under_lock
from lem.adapters.git_cli_reset import ignored_collision
from lem.adapters.git_cli_shell import GIT, QUIET, Shell, all_words, last_words
from lem.adapters.git_cli_stops import UNRECORDED, merge_stopped, stop_of
from lem.ports.faults import Unanswered
from lem.ports.git_facts import LEASE, Conflict, GitRefused

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git_worktree import Registered

HEADS = "refs/heads/"
TAGS = "refs/tags/"
MERGE_IN_PROGRESS = (
    "a merge is in progress (MERGE_HEAD exists), and it was left as it is"
)
WORKTREE = "worktree"
NO_UPDATE_REFS = "--no-update-refs"


class Rewrite(Shell):
    """Fetch, rebase and its abort, a merge commit, commit, and a push with a lease."""

    def fetch(self, where: Path) -> None:
        self.said(where, "fetch", QUIET, "--prune", "origin")

    def rebase(
        self, worktree: Path, onto: str, *, reapply: bool
    ) -> str | Conflict | GitRefused:
        # a developer's `rebase.updateRefs = true` would move each other branch that points
        # into the replayed commits: only the task's branch moves
        chosen = ("--reapply-cherry-picks",) if reapply else ()
        ran = self.tried(
            worktree, *UNRECORDED, "rebase", QUIET, NO_UPDATE_REFS, *chosen, onto
        )
        if not ran.returncode:
            return self.head(worktree)
        return stop_of(self, worktree, ran)

    def abort(self, worktree: Path) -> None:
        self.said(worktree, "rebase", "--abort")

    def merge(
        self, worktree: Path, ref: str, message: str
    ) -> str | Conflict | GitRefused:
        if self.commit_at(worktree, "MERGE_HEAD") is not None:
            # a merge this call did not start is a builder's: it is never aborted here
            return GitRefused(said=MERGE_IN_PROGRESS)
        made = ("merge", QUIET, "--no-ff", "--no-edit", "--message", message, ref)
        ran = self.tried(worktree, *made)
        if not ran.returncode:
            return self.head(worktree)
        stopped = merge_stopped(self, worktree)
        if stopped:
            return Conflict(files=stopped)
        if stopped is not None:
            # a hook refused the merge's commit, which no conflict stopped: nothing stays
            self.said(worktree, "merge", "--abort")
        return GitRefused(said=all_words(ran.stderr or ran.stdout))

    def commit(
        self, worktree: Path, message: str, paths: tuple[str, ...]
    ) -> str | GitRefused:
        self.said(worktree, "add", "--all", "--", *paths)
        made = ("commit", QUIET, "--message", message, "--", *paths)
        ran = self.tried(worktree, *made)
        if ran.returncode:
            return GitRefused(said=all_words(ran.stderr or ran.stdout))
        return self.head(worktree)

    def push(
        self, worktree: Path, branch: str, expect: str | None, *, commit: str
    ) -> str | GitRefused:
        ref = HEADS + branch
        there = self.on_origin(worktree, ref)
        if there != (expect or ""):
            # git checks no lease for a push that changes nothing, so it is read here too
            return GitRefused(
                said=f"{LEASE}: origin's {ref} is not {expect}", lease=True
            )
        lease = f"--force-with-lease={ref}:{there}"
        sent = f"{commit}:{ref}"
        ran = self.tried(worktree, "push", QUIET, lease, "origin", sent)
        if ran.returncode and f"({LEASE})" in ran.stderr:
            # origin moved between the read above and the push
            return GitRefused(said=f"{LEASE}: {last_words(ran)}", lease=True)
        if ran.returncode:
            # a pre-push hook's words come on git's standard output and standard error, and
            # git's own last line says only that it failed: each line is kept
            return GitRefused(said=all_words(f"{ran.stdout}\n{ran.stderr}"))
        return commit

    def on_origin(self, where: Path, ref: str) -> str:
        """The commit origin has at `ref` now, or an empty text when it has none."""
        listed = self.said(where, "ls-remote", "origin", ref)
        return listed.split("\t", 1)[0]


class Tags(Shell):
    """A tag at the commit named, made only where no ref of its name is (`update-ref` with an
    empty old value), so that a tag made in between is never moved; one at that commit
    already is left as it is."""

    def tag(self, checkout: Path, name: str, commit: str) -> GitRefused | None:
        wanted = self.commit_at(checkout, commit)
        if wanted is None:
            return GitRefused(said=f"{commit} names no commit")
        ref = TAGS + name
        if self.commit_at(checkout, ref) == wanted:
            return None
        ran = self.tried(checkout, "update-ref", ref, wanted, "")
        there = self.commit_at(checkout, ref)
        if there == wanted:
            return None
        if there is not None:
            return GitRefused(said=f"the tag {name} is at {there}, not at {wanted}")
        return GitRefused(said=last_words(ran))


class Branches(Tags):
    """Add and remove a worktree (on a new branch, which git refuses over a head that is there,
    or on a head as it is), add a branch, move a branch back and delete one at the
    commit named, and fast-forward a checkout that is on the branch of the ref (`origin/main`
    moves `main` only) to the commit the ref named when the call read it; a checkout that
    ends anywhere else, as one with a commit of its own does, is refused; and a tag (`Tags`)."""

    def worktree_add(
        self, checkout: Path, path: Path, branch: str, start: str | None
    ) -> GitRefused | None:
        if path.exists():
            raise Unanswered(GIT, f"'{path}' already exists")
        if start is None:
            self.said(checkout, WORKTREE, "add", QUIET, str(path), branch)
            return None
        there = self.commit_at(checkout, HEADS + branch)
        made = ("--no-track", "-b", branch, str(path), start)
        ran = self.tried(checkout, WORKTREE, "add", QUIET, *made)
        if not ran.returncode:
            return None
        if there is None:
            # `-b` made the branch, and a later step failed: a checkout, a hook
            raise Unanswered(GIT, last_words(ran))
        # git's create-only step refused a head that was there: it made no worktree
        return GitRefused(said=last_words(ran))

    def worktree_remove(self, checkout: Path, path: Path) -> None:
        self.said(checkout, WORKTREE, "remove", str(path))

    def branch_add(self, checkout: Path, branch: str, start: str) -> str | GitRefused:
        ran = self.tried(checkout, "branch", "--no-track", branch, start)
        if ran.returncode:
            return GitRefused(said=last_words(ran))
        return self.said(checkout, "rev-parse", HEADS + branch)

    def reset(self, worktree: Path, commit: str, expect: str) -> str | GitRefused:
        if self.head(worktree) != expect:
            return GitRefused(said=f"the branch is not at {expect}")
        if not clean(self, worktree):
            return GitRefused(said="the worktree has changes that no commit holds")
        target = self.commit_at(worktree, commit)
        if target is None:
            return GitRefused(said=f"{commit} names no commit")
        collision = ignored_collision(self, worktree, expect, target)
        if collision is not None:
            return collision
        return reset_under_lock(self, worktree, target, expect)

    def branch_delete(self, checkout: Path, branch: str, expect: str) -> bool:
        if worktrees.holds(self, checkout, branch):
            return False
        ran = self.tried(checkout, "update-ref", "-d", HEADS + branch, expect)
        return not ran.returncode

    def fast_forward(self, checkout: Path, ref: str) -> str | GitRefused:
        named = ref.removeprefix("origin/")
        current = self.tried(checkout, "symbolic-ref", QUIET, "--short", "HEAD")
        if current.stdout.strip() != named:
            on = current.stdout.strip() or "a detached HEAD"
            return GitRefused(said=f"the checkout is on {on}, not on {named}")
        target = self.commit_at(checkout, ref)
        if target is None:
            return GitRefused(said=f"{ref} names no commit")
        ran = self.tried(checkout, "merge", "--ff-only", QUIET, target)
        if ran.returncode:
            return GitRefused(said=last_words(ran))
        if self.head(checkout) != target:
            return GitRefused(said=f"{named} has commits that {ref} lacks")
        return target

    def registered(self, checkout: Path, path: Path, branch: str) -> Registered | None:
        return worktrees.registered(self, checkout, path, branch)
