"""`ModelGit`: the `Git` port over a repository held in memory, for the model level and the
contract suite (`tests/contract/suites/git.py`).

The commits, the branches, the remote's branches and the ones last fetched live in memory; a
worktree's files live on disk, so a test writes a file and commits it through the port as it
would with real git. A tree is a mapping of path to bytes, and its id and a commit's sha are
sha1 digests, 40 hex characters. A merge and a rebase are three-way, path by path: a path both
sides changed to different bytes is a conflict.

`outside_commit` and `outside_merge` stand for what someone else does on the remote: a
teammate's push, under the teammate's name, a merge on GitHub. `Remote` is what `LocalForge`
merges through. `refused_commit` stands for a commit hook that refuses every commit.
`merge_resolved` stands for a builder's commit of a merge that stopped on a conflict.
"""

import difflib
import hashlib
import shutil
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.ports.faults import Unanswered
from lem.ports.git_facts import (
    LEASE,
    Commit,
    Conflict,
    DiffStat,
    GitRefused,
    Lines,
    RebaseState,
)

if TYPE_CHECKING:
    from collections.abc import Collection
    from pathlib import Path

    from lem.ports.forge_facts import MergeMethod

type Tree = dict[str, bytes]
type FilePatch = (
    tuple[bytes | None, bytes | None] | tuple[bool, bool, tuple[bytes, ...]]
)

# The author of the commits a test makes, and of a teammate's, as `tests/fakes/repo.py` names them.
OWN = "Lem Test"
TEAMMATE = "A Teammate"
# A branch and origin's branch as last fetched, by their full refs.
HEADS = "refs/heads/"
FETCHED = "refs/remotes/origin/"
# The longest line git names in a hunk's header, in bytes (`struct func_line` of xdiff).
FUNCTION_SIZE = 80


def tree_id(tree: Tree) -> str:
    """The id of a tree: the digest of its sorted paths and their bytes' digests."""
    lines = "".join(
        f"{path}\0{hashlib.sha1(tree[path], usedforsecurity=False).hexdigest()}\n"
        for path in sorted(tree)
    )
    return hashlib.sha1(f"tree\n{lines}".encode(), usedforsecurity=False).hexdigest()


def file_patch(before: bytes | None, after: bytes | None) -> FilePatch:
    """Compare text hunks without whitespace or line numbers, as Git compares patches."""
    was, now = before or b"", after or b""
    if b"\0" in was or b"\0" in now:
        return before, after
    patch = difflib.diff_bytes(
        difflib.unified_diff,
        was.splitlines(keepends=True),
        now.splitlines(keepends=True),
    )
    lines = tuple(
        b"".join(line.split()) for line in patch if not line.startswith(b"@@")
    )
    return before is None, after is None, lines


@dataclass(frozen=True)
class Landed:
    """A merge the remote made: its commit, and the commit of the base it went onto."""

    commit: str
    base_parent: str


@dataclass(frozen=True)
class Stored:
    """A commit in the model: its tree, parents, message and author."""

    tree: Tree
    parents: tuple[str, ...]
    message: str
    author: str = OWN


@dataclass(frozen=True)
class Merging:
    """A merge that stopped in a worktree: the commit it takes in, and the tree it made with our
    side of each file in conflict."""

    other: str
    tree: Tree


@dataclass
class Worktree:
    """A worktree: its branch, and a rebase or a merge that stopped in it."""

    branch: str
    rebase: RebaseState | None = None
    before_rebase: str | None = None
    merging: Merging | None = None


def function_of(line: bytes) -> str | None:
    """The line git names in a hunk's header when it is the one found before the hunk, with no
    diff driver: one that begins with a letter, `_` or `$`, cut to its first 80 bytes and
    without its trailing white space."""
    head = line[:1]
    if not head or not (head.isalpha() or head in {b"_", b"$"}):
        return None
    return line[:FUNCTION_SIZE].rstrip().decode(errors="replace")


def hunk_lines(before: list[bytes], start: int, end: int) -> Lines:
    """The lines `start` to `end` (0-based, `end` past the last) of the older file that one
    hunk changes, as git numbers them, with the line git names before them."""
    named = map(function_of, reversed(before[:start]))
    function = next((found for found in named if found), None)
    if start == end:
        return Lines(first=start, last=start, function=function)
    return Lines(first=start + 1, last=end, function=function)


def three_way(base: Tree, ours: Tree, theirs: Tree) -> tuple[Tree, tuple[str, ...]]:
    """The three-way merge of two trees over their base, path by path, and the paths both
    sides changed to different bytes, which keep our side in the tree."""
    result: Tree = {}
    clashes: list[str] = []
    for path in sorted(base.keys() | ours.keys() | theirs.keys()):
        was, mine, other = base.get(path), ours.get(path), theirs.get(path)
        if other in {mine, was}:
            kept = mine
        elif mine == was:
            kept = other
        else:
            clashes.append(path)
            kept = mine
        if kept is not None:
            result[path] = kept
    return result, tuple(clashes)


def merged(base: Tree, ours: Tree, theirs: Tree) -> Tree | Conflict:
    """The three-way merge of two trees over their base, path by path."""
    result, clashes = three_way(base, ours, theirs)
    return Conflict(files=clashes) if clashes else result


def marked(ours: bytes | None, theirs: bytes | None) -> bytes:
    """A file in conflict as a stopped merge leaves it on disk."""
    return b"".join(
        (
            b"<<<<<<< ours\n",
            ours or b"",
            b"=======\n",
            theirs or b"",
            b">>>>>>> theirs\n",
        )
    )


@dataclass
class ModelGit:
    """A repository, its remote and its worktrees, in memory but the worktrees' files."""

    checkout: Path
    objects: dict[str, Stored] = field(default_factory=dict)
    branches: dict[str, str] = field(default_factory=dict)
    remote: dict[str, str] = field(default_factory=dict)
    fetched: dict[str, str] = field(default_factory=dict)
    worktrees: dict[Path, Worktree] = field(default_factory=dict)
    count: int = 0
    origin: str | None = "git@github.com:acme/shop.git"
    refused_commit: str | None = None
    ignored: set[str] = field(default_factory=set)

    # ---- making a world ----

    @classmethod
    def init(cls, checkout: Path, files: Tree, branch: str = "main") -> ModelGit:
        """A repository at `checkout` with one commit of `files` on `branch`, pushed and
        fetched."""
        model = cls(checkout=checkout)
        first = model.store(dict(files), (), "the first commit")
        model.branches[branch] = model.remote[branch] = model.fetched[branch] = first
        model.worktrees[checkout] = Worktree(branch=branch)
        model.lay(checkout, dict(files))
        return model

    def store(
        self, tree: Tree, parents: tuple[str, ...], message: str, author: str = OWN
    ) -> str:
        """Keep a commit and give its sha."""
        self.count += 1
        body = f"{tree_id(tree)}\n{' '.join(parents)}\n{message}\n{self.count}"
        sha = hashlib.sha1(body.encode(), usedforsecurity=False).hexdigest()
        self.objects[sha] = Stored(
            tree=tree, parents=parents, message=message, author=author
        )
        return sha

    def outside_commit(
        self, branch: str, files: dict[str, bytes | None], start: str = "main"
    ) -> str:
        """A commit someone else pushed to the remote's `branch`, made from the remote's
        `start` when the branch is new: `files` over its tree, None for a removed file."""
        parent = self.remote.get(branch) or self.remote[start]
        tree = dict(self.objects[parent].tree)
        for path, body in files.items():
            if body is None:
                tree.pop(path, None)
            else:
                tree[path] = body
        self.remote[branch] = self.store(
            tree, (parent,), f"outside: {', '.join(files)}", TEAMMATE
        )
        return self.remote[branch]

    def outside_merge_commit(
        self, branch: str, other: str, files: dict[str, bytes]
    ) -> str:
        """A merge commit of the remote's `other` into its `branch` that someone else pushed,
        with `files` edited in the merge itself."""
        head, theirs = self.remote[branch], self.remote[other]
        common = self.merge_base(self.checkout, head, theirs)
        start = self.objects[common].tree if common else {}
        result = merged(start, self.objects[head].tree, self.objects[theirs].tree)
        if isinstance(result, Conflict):
            raise Unanswered("git", f"the merge of {other} conflicts on {result.files}")
        self.remote[branch] = self.store(
            {**result, **files}, (head, theirs), f"Merge {other}", TEAMMATE
        )
        return self.remote[branch]

    def lay(self, where: Path, tree: Tree, *, keep: Collection[str] = ()) -> None:
        """Make the files of `where` the files of `tree`, with local files in `keep`."""
        for path in self.on_disk(where):
            if path not in tree and path not in keep:
                (where / path).unlink()
        for path, body in tree.items():
            target = where / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)

    def on_disk(self, where: Path) -> Tree:
        """The files of a worktree as they are on disk."""
        if not where.is_dir():
            return {}
        return {
            str(path.relative_to(where)): path.read_bytes()
            for path in where.rglob("*")
            if path.is_file()
        }

    def worktree(self, where: Path) -> Worktree:
        """The worktree at `where`, or the fault a real git would give."""
        found = self.worktrees.get(where)
        if found is None:
            raise Unanswered("git", f"{where} is no worktree of {self.checkout}")
        return found

    def resolve(self, where: Path, rev: str) -> str | None:
        """A ref, `HEAD`, `origin/BRANCH`, a full ref of a branch or of origin's, or a sha, as a
        sha."""
        if rev == "HEAD":
            return self.branches.get(self.worktree(where).branch)
        if rev.startswith("origin/"):
            return self.fetched.get(rev.removeprefix("origin/"))
        if rev.startswith(FETCHED):
            return self.fetched.get(rev.removeprefix(FETCHED))
        if rev.startswith(HEADS):
            return self.branches.get(rev.removeprefix(HEADS))
        if rev in self.branches:
            return self.branches[rev]
        return rev if rev in self.objects else None

    def must(self, where: Path, rev: str) -> str:
        """`resolve`, or the fault for a rev git does not know."""
        sha = self.resolve(where, rev)
        if sha is None:
            raise Unanswered("git", f"unknown revision {rev}")
        return sha

    def ancestors(self, sha: str) -> set[str]:
        """`sha` and every commit it descends from."""
        seen: set[str] = set()
        todo = [sha]
        while todo:
            current = todo.pop()
            if current not in seen:
                seen.add(current)
                todo.extend(self.objects[current].parents)
        return seen

    # ---- GitHistory ----

    def tip(self, where: Path, ref: str) -> str | None:
        return self.resolve(where, ref)

    def tree(self, where: Path, rev: str) -> str:
        return tree_id(self.objects[self.must(where, rev)].tree)

    def merge_base(self, where: Path, first: str, second: str) -> str | None:
        common = self.ancestors(self.must(where, first)) & self.ancestors(
            self.must(where, second)
        )
        best = [
            sha
            for sha in common
            if not any(sha in self.ancestors(other) - {other} for other in common)
        ]
        return best[0] if best else None

    def is_ancestor(self, where: Path, older: str, newer: str) -> bool:
        return self.must(where, older) in self.ancestors(self.must(where, newer))

    def commits_of(self, since: str, until: str) -> list[str]:
        """The commits of `until` that `since` lacks, oldest first (`git rev-list --reverse`):
        a commit is stored after its parents, so the order of storing is an order of history."""
        wanted = self.ancestors(until) - self.ancestors(since)
        return [sha for sha in self.objects if sha in wanted]

    def replayed(
        self, onto: str, head: str, *, reapply: bool
    ) -> tuple[str, Conflict | None]:
        """Replay the commits of `head` that `onto` lacks onto `onto`, as `git rebase` does:
        a merge commit is dropped, with any edit only it made, and a commit whose change `onto`
        holds already is dropped too unless `reapply`. The new tip, or where it stopped and
        the conflict."""
        current = onto
        for sha in self.commits_of(onto, head):
            stored = self.objects[sha]
            if len(stored.parents) > 1:
                continue
            parent = self.objects[stored.parents[0]].tree if stored.parents else {}
            applied = merged(parent, self.objects[current].tree, stored.tree)
            if isinstance(applied, Conflict):
                return current, applied
            if applied == self.objects[current].tree and not reapply:
                continue
            current = self.store(applied, (current,), stored.message, stored.author)
        return current, None

    def merge_in(self, where: Path, ref: str, files: dict[str, bytes]) -> str:
        """A merge commit of `ref` into the worktree's branch, made by hand, with `files`
        edited in the merge itself: the change a plain rebase drops."""
        place = self.worktree(where)
        head, other = self.must(where, "HEAD"), self.must(where, ref)
        common = self.merge_base(where, head, other)
        start = self.objects[common].tree if common else {}
        result = merged(start, self.objects[head].tree, self.objects[other].tree)
        if isinstance(result, Conflict):
            raise Unanswered("git", f"the merge of {ref} conflicts on {result.files}")
        made = self.store({**result, **files}, (head, other), f"Merge {ref}")
        self.branches[place.branch] = made
        self.lay(where, self.objects[made].tree)
        return made

    def commits(self, where: Path, since: str, until: str) -> tuple[Commit, ...]:
        found = self.commits_of(self.must(where, since), self.must(where, until))
        return tuple(self.commit_of(sha) for sha in found)

    def commit_of(self, sha: str) -> Commit:
        """The commit `sha` as the port gives it."""
        stored = self.objects[sha]
        return Commit(
            sha=sha,
            parents=stored.parents,
            subject=stored.message.splitlines()[0],
            author=stored.author,
        )

    def patch_of(self, sha: str) -> dict[str, FilePatch]:
        """How the patch of `sha` compares to other patches, path by path."""
        stored = self.objects[sha]
        parent = self.objects[stored.parents[0]].tree if stored.parents else {}
        return {
            path: file_patch(parent.get(path), stored.tree.get(path))
            for path in parent.keys() | stored.tree.keys()
            if parent.get(path) != stored.tree.get(path)
        }

    def diff_stat(self, where: Path, since: str, until: str) -> DiffStat:
        before = self.objects[self.must(where, since)].tree
        after = self.objects[self.must(where, until)].tree
        paths = tuple(
            sorted(
                p for p in before.keys() | after.keys() if before.get(p) != after.get(p)
            )
        )
        added = sum(len(after.get(p, b"").splitlines()) for p in paths)
        removed = sum(len(before.get(p, b"").splitlines()) for p in paths)
        return DiffStat(paths=paths, added=added, removed=removed)

    def merge_tree(self, where: Path, base: str, tip: str) -> str | Conflict:
        ours, theirs = self.must(where, base), self.must(where, tip)
        common = self.merge_base(where, ours, theirs)
        start = self.objects[common].tree if common else {}
        result = merged(start, self.objects[ours].tree, self.objects[theirs].tree)
        return result if isinstance(result, Conflict) else tree_id(result)

    # ---- GitChanges ----

    def files(self, where: Path, rev: str, folder: str) -> tuple[str, ...]:
        tree = self.objects[self.must(where, rev)].tree
        inside = f"{folder.strip('/')}/"
        return tuple(sorted(path for path in tree if path.startswith(inside)))

    def changed_paths(self, where: Path, since: str, until: str) -> tuple[str, ...]:
        return self.diff_stat(where, since, until).paths

    def changed_lines(
        self, where: Path, since: str, until: str, path: str
    ) -> tuple[Lines, ...]:
        was = self.objects[self.must(where, since)].tree.get(path, b"")
        now = self.objects[self.must(where, until)].tree.get(path, b"")
        if b"\0" in was or b"\0" in now:
            return ()
        before, after = was.splitlines(), now.splitlines()
        matcher = difflib.SequenceMatcher(None, before, after, autojunk=False)
        return tuple(
            hunk_lines(before, start, end)
            for tag, start, end, _, _ in matcher.get_opcodes()
            if tag != "equal"
        )

    def left_out(self, where: Path, onto: str, tip: str) -> tuple[Commit, ...]:
        base, head = self.must(where, onto), self.must(where, tip)
        theirs = [
            self.patch_of(sha)
            for sha in self.commits_of(head, base)
            if len(self.objects[sha].parents) == 1
        ]
        return tuple(
            self.commit_of(sha)
            for sha in self.commits_of(base, head)
            if len(self.objects[sha].parents) == 1 and self.patch_of(sha) in theirs
        )

    def remerge(self, where: Path, commit: str) -> str:
        stored = self.objects[self.must(where, commit)]
        auto, clashes = self.auto_merge(stored.parents)
        changed = sorted(
            path
            for path in auto.keys() | stored.tree.keys()
            if path in clashes or auto.get(path) != stored.tree.get(path)
        )
        return "".join(self.remerged(path, stored.tree.get(path)) for path in changed)

    def merge_head(self, where: Path) -> str | None:
        found = self.worktrees.get(where)
        stopped = found.merging if found else None
        return stopped.other if stopped else None

    def auto_merge(self, parents: tuple[str, ...]) -> tuple[Tree, tuple[str, ...]]:
        """What git would make of the parents alone: the merge of the first two over their
        base, or the one parent's tree."""
        if len(parents) < 2:
            return (self.objects[parents[0]].tree if parents else {}), ()
        ours, theirs = parents[0], parents[1]
        common = self.merge_base(self.checkout, ours, theirs)
        start = self.objects[common].tree if common else {}
        return three_way(start, self.objects[ours].tree, self.objects[theirs].tree)

    def remerged(self, path: str, body: bytes | None) -> str:
        """One file of a remerge diff: its name and the lines the commit holds."""
        lines = (body or b"").decode(errors="replace").splitlines()
        added = "".join(f"+{line}\n" for line in lines)
        return f"diff --git a/{path} b/{path}\n{added}"

    # ---- GitPlaces ----

    def main_checkout(self, start: Path) -> Path:
        if start != self.checkout and start not in self.worktrees:
            raise Unanswered("git", f"{start} is not in a repository")
        return self.checkout

    def branch_of(self, where: Path) -> str | None:
        return self.worktree(where).branch

    def clean(self, where: Path, *, untracked: bool = True) -> bool:
        head = self.resolve(where, "HEAD")
        if head is None:
            return False
        tree, disk = self.objects[head].tree, self.on_disk(where)
        if any(disk.get(path) != body for path, body in tree.items()):
            return False
        extra = disk.keys() - tree.keys()
        return not untracked or extra == self.ignored_paths(extra)

    def ignored_paths(self, paths: set[str]) -> set[str]:
        """The paths under the model's literal exclude entries."""
        return {
            path
            for path in paths
            if any(path == name or path.startswith(f"{name}/") for name in self.ignored)
        }

    def show(self, where: Path, rev: str, path: str) -> bytes | None:
        return self.objects[self.must(where, rev)].tree.get(path)

    def rebase_state(self, where: Path) -> RebaseState | None:
        return self.worktree(where).rebase

    def remote_head(self, where: Path, branch: str) -> str | None:
        return self.fetched.get(branch)

    def origin_url(self, where: Path) -> str | None:
        return self.origin

    # ---- GitRewrite ----

    def fetch(self, where: Path) -> None:
        self.fetched = dict(self.remote)

    def rebase(
        self, worktree: Path, onto: str, *, reapply: bool
    ) -> str | Conflict | GitRefused:
        place = self.worktree(worktree)
        if place.rebase is not None or place.merging is not None:
            return GitRefused(said="a rebase or a merge is in progress")
        if not self.clean(worktree):
            return GitRefused(said="cannot rebase: you have unstaged changes")
        head, target = self.must(worktree, "HEAD"), self.must(worktree, onto)
        current, stopped = self.replayed(target, head, reapply=reapply)
        if stopped is not None:
            place.rebase = RebaseState(onto=target, files=stopped.files)
            place.before_rebase = head
            return stopped
        self.branches[place.branch] = current
        self.lay(worktree, self.objects[current].tree)
        return current

    def abort(self, worktree: Path) -> None:
        place = self.worktree(worktree)
        place.rebase = None
        place.before_rebase = None
        self.lay(worktree, self.objects[self.must(worktree, "HEAD")].tree)

    def merge(
        self, worktree: Path, ref: str, message: str
    ) -> str | Conflict | GitRefused:
        place = self.worktree(worktree)
        if place.rebase is not None or place.merging is not None:
            return GitRefused(said="fatal: You have not concluded your merge")
        if not self.clean(worktree, untracked=False):
            return GitRefused(
                said="error: Your local changes would be overwritten by merge"
            )
        head, other = self.must(worktree, "HEAD"), self.must(worktree, ref)
        if other in self.ancestors(head):
            return head
        common = self.merge_base(worktree, head, other)
        start = self.objects[common].tree if common else {}
        ours, theirs = self.objects[head].tree, self.objects[other].tree
        result, clashes = three_way(start, ours, theirs)
        if clashes:
            place.merging = Merging(other=other, tree=result)
            marks = {path: marked(ours.get(path), theirs.get(path)) for path in clashes}
            self.lay(worktree, {**result, **marks})
            return Conflict(files=clashes)
        made = self.store(result, (head, other), message)
        self.branches[place.branch] = made
        self.lay(worktree, result)
        return made

    def merge_resolved(self, where: Path, files: dict[str, bytes]) -> str:
        """The commit of a stopped merge, with `files` as the builder resolved them, as `git
        add --all` and `git commit --no-edit` make it."""
        place = self.worktree(where)
        stopped = place.merging
        if stopped is None:
            raise Unanswered("git", "fatal: There is no merge to commit")
        head = self.must(where, "HEAD")
        tree = {**stopped.tree, **files}
        made = self.store(tree, (head, stopped.other), "Merge")
        self.branches[place.branch] = made
        place.merging = None
        self.lay(where, tree)
        return made

    def commit(
        self, worktree: Path, message: str, paths: tuple[str, ...]
    ) -> str | GitRefused:
        if self.refused_commit is not None:
            return GitRefused(said=self.refused_commit)
        place = self.worktree(worktree)
        if place.merging is not None:
            return GitRefused(said="fatal: cannot do a partial commit during a merge.")
        head = self.must(worktree, "HEAD")
        tree = dict(self.objects[head].tree)
        disk = self.on_disk(worktree)
        for path in paths:
            if path in disk:
                tree[path] = disk[path]
            else:
                tree.pop(path, None)
        self.branches[place.branch] = self.store(tree, (head,), message)
        return self.branches[place.branch]

    def push(
        self, worktree: Path, branch: str, expect: str | None, *, commit: str
    ) -> str | GitRefused:
        there = self.remote.get(branch)
        if there != expect:
            return GitRefused(said=f"{LEASE}: {branch} is at {there}, not {expect}")
        self.remote[branch] = self.fetched[branch] = self.must(worktree, commit)
        return self.remote[branch]

    # ---- GitBranches ----

    def worktree_add(self, checkout: Path, path: Path, branch: str, start: str) -> None:
        if path in self.worktrees or path.exists():
            raise Unanswered("git", f"{path} already exists")
        if branch not in self.branches:
            self.branches[branch] = self.must(checkout, start)
        self.worktrees[path] = Worktree(branch=branch)
        self.lay(path, self.objects[self.branches[branch]].tree)

    def worktree_remove(self, checkout: Path, path: Path) -> None:
        self.worktree(path)
        del self.worktrees[path]
        shutil.rmtree(path)

    def branch_add(self, checkout: Path, branch: str, start: str) -> str | GitRefused:
        if branch in self.branches:
            return GitRefused(said=f"fatal: a branch named '{branch}' already exists")
        self.branches[branch] = self.must(checkout, start)
        return self.branches[branch]

    def reset(self, worktree: Path, commit: str, expect: str) -> str | GitRefused:
        place = self.worktree(worktree)
        if self.branches.get(place.branch) != expect:
            return GitRefused(said=f"the branch is not at {expect}")
        if not self.clean(worktree):
            return GitRefused(said="the worktree has changes that no commit holds")
        target = self.must(worktree, commit)
        tree = self.objects[target].tree
        local = self.on_disk(worktree).keys() - self.objects[expect].tree.keys()
        if any(
            path == tracked
            or path.startswith(f"{tracked}/")
            or tracked.startswith(f"{path}/")
            for path in local
            for tracked in tree
        ):
            return GitRefused(said="the reset would overwrite an untracked file")
        if self.branches.get(place.branch) != expect:
            return GitRefused(said=f"the branch is not at {expect}")
        self.lay(worktree, tree, keep=local)
        self.branches[place.branch] = target
        return target

    def branch_delete(self, checkout: Path, branch: str, expect: str) -> bool:
        if self.branches.get(branch) != expect:
            return False
        if any(place.branch == branch for place in self.worktrees.values()):
            return False
        del self.branches[branch]
        return True

    def fast_forward(self, checkout: Path, ref: str) -> str | GitRefused:
        if self.worktree(checkout).merging is not None:
            return GitRefused(said="fatal: You have not concluded your merge")
        head, target = self.must(checkout, "HEAD"), self.must(checkout, ref)
        if head not in self.ancestors(target):
            return GitRefused(said="fatal: Not possible to fast-forward, aborting.")
        self.branches[self.worktree(checkout).branch] = target
        self.lay(checkout, self.objects[target].tree)
        return target

    # ---- Remote, for LocalForge ----

    def head_of(self, branch: str) -> str | None:
        """The remote's `branch`."""
        return self.remote.get(branch)

    def merge_into(
        self, base: str, head: str, *, method: MergeMethod, message: str
    ) -> Landed | Conflict:
        """Merge the commit `head` into the remote's `base`, as the forge does: one squashed
        commit, a merge commit, or each commit replayed."""
        target = self.remote[base]
        if method == "rebase":
            made, stopped = self.replayed(target, head, reapply=False)
            if stopped is not None:
                return stopped
            self.remote[base] = made
            return Landed(commit=made, base_parent=target)
        common = self.merge_base(self.checkout, target, head)
        start = self.objects[common].tree if common else {}
        result = merged(start, self.objects[target].tree, self.objects[head].tree)
        if isinstance(result, Conflict):
            return result
        parents = (target,) if method == "squash" else (target, head)
        self.remote[base] = self.store(result, parents, message)
        return Landed(commit=self.remote[base], base_parent=target)

    def delete_remote(self, branch: str, expect: str) -> bool:
        """Delete the remote's `branch` only at `expect`."""
        if self.remote.get(branch) != expect:
            return False
        del self.remote[branch]
        return True
