"""`ModelGit`: the `Git` port over a repository held in memory, for the model level.

The commits, the branches, the tags, the remote's branches, the ones last fetched and origin's
default branch live in memory; a worktree's files live on disk, so a test writes a file and
commits it through the port as it would with real git. A tree is a mapping of path to bytes, and its id
and a commit's sha are sha1 digests, 40 hex characters. A merge and a rebase are three-way,
path by path: a path both sides changed to different bytes is a conflict.

`outside_commit` and `outside_merge` stand for what someone else does on the remote: a
teammate's push, under the teammate's name, a merge on GitHub. `Remote` is what `LocalForge`
merges through. `refused_commit` stands for a commit hook that refuses every commit.
`merge_resolved` stands for a builder's commit of a merge that stopped on a conflict.

A rebase that stops keeps its replay (`Replay`): the commit it made so far, the commit that
stopped and those after it, and an index of the paths it merged, the paths in conflict unmerged;
the worktree holds the merged files and git's marks in each file in conflict. `pending`, `stage`
and `go_on` read and finish it as git does; an abort keeps each untracked file.
"""

import difflib
import hashlib
import os
import shutil
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.ports.faults import Unanswered
from lem.ports.git_changes import Gone, Message, Removed
from lem.ports.git_facts import (
    LEASE,
    Commit,
    Conflict,
    DiffStat,
    GitRefused,
    Lines,
    Pending,
    RebaseState,
)
from lem.ports.git_refs import Tips
from lem.ports.git_worktree import Registered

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
TAGS = "refs/tags/"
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
    """A commit in the model: its tree, parents, message and author, and when it was made, in
    seconds since the epoch, as git's committer date."""

    tree: Tree
    parents: tuple[str, ...]
    message: str
    author: str = OWN
    committed: int = 0


@dataclass(frozen=True)
class Merging:
    """A merge that stopped in a worktree: the commit it takes in, and the tree it made with our
    side of each file in conflict."""

    other: str
    tree: Tree


@dataclass
class Replay:
    """A rebase that stopped: the commit it made so far, the commit that stopped and those it
    has still to replay, whether it reapplies a patch the base holds, and its index: each path
    it merged, and each path in conflict, which the index holds unmerged."""

    current: str
    stopped: str
    rest: tuple[str, ...]
    reapply: bool
    index: Tree
    unmerged: set[str]


@dataclass
class Worktree:
    """A worktree: its branch, and a rebase or a merge that stopped in it."""

    branch: str
    rebase: RebaseState | None = None
    merging: Merging | None = None
    replay: Replay | None = None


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


def removed_from(path: str, before: bytes, after: bytes | None) -> Removed | None:
    """The lines a range removes from the older commit's file `path`: a file deleted whole, a
    binary file (a NUL byte on either side, as git tells one) by its path with no lines, and
    None when it removes none. The lines are difflib's, which may pair a moved line otherwise
    than git's diff."""
    now = after or b""
    if before == after:
        return None
    if b"\0" in before or b"\0" in now:
        return Removed(path=path)
    was = before.splitlines()
    matcher = difflib.SequenceMatcher(None, was, now.splitlines(), autojunk=False)
    lines = tuple(
        line.decode(errors="replace")
        for tag, start, end, _, _ in matcher.get_opcodes()
        if tag in {"delete", "replace"}
        for line in was[start:end]
    )
    return Removed(path=path, lines=lines) if lines else None


def file_diff(path: str, before: bytes | None, after: bytes | None) -> str:
    """One file of a range's diff: its header, as git writes it, and its unified hunks."""
    was = (before or b"").decode(errors="replace").splitlines(keepends=True)
    now = (after or b"").decode(errors="replace").splitlines(keepends=True)
    old = "/dev/null" if before is None else f"a/{path}"
    new = "/dev/null" if after is None else f"b/{path}"
    hunks = difflib.unified_diff(was, now, old, new)
    return f"diff --git a/{path} b/{path}\n" + "".join(hunks)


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
    # origin's default branch as the clone records it (`origin/HEAD`); `init` names its branch
    default: str | None = None
    refused_commit: str | None = None
    ignored: set[str] = field(default_factory=set)
    # each tag's commit by its name under `refs/tags/`, local only, as `tag` makes it
    tags: dict[str, str] = field(default_factory=dict)

    # ---- making a world ----

    @classmethod
    def init(cls, checkout: Path, files: Tree, branch: str = "main") -> ModelGit:
        """A repository at `checkout` with one commit of `files` on `branch`, pushed and
        fetched."""
        model = cls(checkout=checkout, default=branch)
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
            tree=tree,
            parents=parents,
            message=message,
            author=author,
            committed=int(time.time()),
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
        """A ref, `HEAD`, `origin/BRANCH`, a full ref of a branch, of origin's or of a tag, or a
        sha, as a sha."""
        if rev == "HEAD":
            return self.branches.get(self.worktree(where).branch)
        named = (
            ("origin/", self.fetched),
            (FETCHED, self.fetched),
            (HEADS, self.branches),
            (TAGS, self.tags),
        )
        for prefix, refs in named:
            if rev.startswith(prefix):
                return refs.get(rev.removeprefix(prefix))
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
        shas = tuple(self.commits_of(onto, head))
        current, stopped = self.replay_from(onto, shas, reapply=reapply)
        if stopped is None:
            return current, None
        return current, Conflict(files=tuple(sorted(stopped.unmerged)))

    def replay_from(
        self, current: str, shas: tuple[str, ...], *, reapply: bool
    ) -> tuple[str, Replay | None]:
        """Replay `shas` onto `current`: the new tip, or where it stopped and its replay."""
        for at, sha in enumerate(shas):
            stored = self.objects[sha]
            if len(stored.parents) > 1:
                continue
            parent = self.objects[stored.parents[0]].tree if stored.parents else {}
            ours = self.objects[current].tree
            applied, clashes = three_way(parent, ours, stored.tree)
            if clashes:
                index = {
                    path: body for path, body in applied.items() if path not in clashes
                }
                rest = shas[at + 1 :]
                return current, Replay(current, sha, rest, reapply, index, set(clashes))
            if applied == ours and not reapply:
                continue
            current = self.store(applied, (current,), stored.message, stored.author)
        return current, None

    def stopped_at(self, where: Path, replay: Replay) -> Conflict:
        """Keep a rebase that stopped in `where`: its replay, and the worktree's files as git
        leaves them, each untracked file kept."""
        place = self.worktree(where)
        ours, theirs = (
            self.objects[replay.current].tree,
            self.objects[replay.stopped].tree,
        )
        marks = {
            path: marked(ours.get(path), theirs.get(path)) for path in replay.unmerged
        }
        keep = self.untracked(where)
        place.replay = replay
        files = tuple(sorted(replay.unmerged))
        onto = place.rebase.onto if place.rebase else replay.current
        place.rebase = RebaseState(onto=onto, files=files)
        self.lay(where, {**replay.index, **marks}, keep=keep)
        return Conflict(files=files)

    def untracked(self, where: Path) -> set[str]:
        """The files of `where` that neither HEAD nor a stopped rebase's index holds."""
        return self.on_disk(where).keys() - self.index_of(where)

    def index_of(self, where: Path) -> set[str]:
        """The paths the index of `where` holds: HEAD's, and a stopped rebase's."""
        place = self.worktree(where)
        head = self.resolve(where, "HEAD")
        held = set(self.objects[head].tree) if head else set()
        if place.replay is not None:
            held |= place.replay.index.keys() | place.replay.unmerged
        return held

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
            committed=stored.committed,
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

    def changed_paths(self, where: Path, since: str, until: str) -> tuple[str, ...]:
        return self.diff_stat(where, since, until).paths

    def gone(self, where: Path, since: str, until: str) -> tuple[Gone, ...]:
        # A move is paired by equal content only: git's `-M` pairs a moved file whose content
        # changed too (`contract/test_git.py`), and this model calls it a deletion.
        before = self.objects[self.must(where, since)].tree
        after = self.objects[self.must(where, until)].tree
        came = sorted(path for path in after if path not in before)
        return tuple(
            Gone(
                path=path,
                to=next((new for new in came if after[new] == before[path]), None),
            )
            for path in sorted(before)
            if path not in after
        )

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

    def patch(self, where: Path, since: str, until: str) -> str:
        # The form of git's diff in its file headers and hunks; the line of each file's blob
        # ids (`index`) is left out.
        before = self.objects[self.must(where, since)].tree
        after = self.objects[self.must(where, until)].tree
        changed = sorted(
            path
            for path in before.keys() | after.keys()
            if before.get(path) != after.get(path)
        )
        return "".join(
            file_diff(path, before.get(path), after.get(path)) for path in changed
        )

    def additions(self, where: Path, commit: Commit) -> str:
        """A merge inherits the lines already in either parent at that path."""
        parents = [self.objects[sha].tree for sha in commit.parents]
        added: list[bytes] = []
        for path, body in self.objects[commit.sha].tree.items():
            if any(parent.get(path) == body for parent in parents):
                continue
            added.append(path.encode())
            old = {row for tree in parents for row in tree.get(path, b"").split(b"\n")}
            added.extend(row for row in body.split(b"\n") if row not in old)
        return b"\n".join(added).decode(errors="replace")

    def bodies(self, where: Path, since: str, until: str) -> tuple[Message, ...]:
        found = self.commits_of(self.must(where, since), self.must(where, until))
        return tuple(
            Message(sha=sha, body=self.objects[sha].message.rstrip("\n"))
            for sha in found
        )

    def removed(self, where: Path, since: str, until: str) -> tuple[Removed, ...]:
        before = self.objects[self.must(where, since)].tree
        after = self.objects[self.must(where, until)].tree
        found = (
            removed_from(path, was, after.get(path))
            for path, was in sorted(before.items())
        )
        return tuple(one for one in found if one is not None)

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

    def commits_after(
        self, where: Path, earlier: str, tip: str, base: str
    ) -> tuple[Commit, ...]:
        before, head = self.must(where, earlier), self.must(where, tip)
        held = self.ancestors(self.must(where, base))
        lacked = set(self.commits_of(head, before)) - held
        theirs = [
            self.patch_of(sha) for sha in lacked if len(self.objects[sha].parents) == 1
        ]
        return tuple(
            self.commit_of(sha)
            for sha in self.commits_of(before, head)
            if sha not in held
            and len(self.objects[sha].parents) == 1
            and self.patch_of(sha) not in theirs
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

    def heads(self, where: Path) -> dict[str, str]:
        return dict(self.branches)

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

    def doc_modes(self, where: Path, rev: str) -> dict[str, str]:
        sha = self.resolve(where, rev)
        assert sha is not None
        return {
            name: "100644"
            for name in self.objects[sha].tree
            if name.startswith("docs/")
        }

    def show(self, where: Path, rev: str, path: str) -> bytes | None:
        sha = self.resolve(where, rev)
        return None if sha is None else self.objects[sha].tree.get(path)

    def rebase_state(self, where: Path) -> RebaseState | None:
        return self.worktree(where).rebase

    def remote_head(self, where: Path, branch: str) -> str | None:
        return self.fetched.get(branch)

    def origin_url(self, where: Path) -> str | None:
        return self.origin

    def tracked(self, where: Path, path: str) -> bool:
        return os.path.normpath(path) in self.index_of(where)

    # ---- GitRefs ----

    def origin_default(self, where: Path) -> str | None:
        return self.default

    def ref_of(self, where: Path, ref: str) -> str | None:
        if ref.startswith(FETCHED):
            return self.fetched.get(ref.removeprefix(FETCHED))
        if ref.startswith(TAGS):
            return self.tags.get(ref.removeprefix(TAGS))
        return self.branches.get(ref.removeprefix(HEADS))

    def holding(self, where: Path, path: str) -> tuple[str, ...]:
        named = (
            *self.branches.items(),
            *((f"origin/{branch}", sha) for branch, sha in self.fetched.items()),
        )
        return tuple(name for name, sha in named if path in self.objects[sha].tree)

    def unchanged(self, where: Path, path: str, body: bytes) -> bool:
        return self.on_disk(where).get(path) == body

    def branch_tips(self, where: Path) -> Tips:
        return Tips(
            local=dict(self.branches), fetched=dict(self.fetched), default=self.default
        )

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
        shas = tuple(self.commits_of(target, head))
        current, stopped = self.replay_from(target, shas, reapply=reapply)
        if stopped is not None:
            place.rebase = RebaseState(onto=target)
            return self.stopped_at(worktree, stopped)
        self.branches[place.branch] = current
        self.lay(worktree, self.objects[current].tree)
        return current

    def abort(self, worktree: Path) -> None:
        place = self.worktree(worktree)
        keep = self.untracked(worktree)
        place.rebase = None
        place.replay = None
        self.lay(worktree, self.objects[self.must(worktree, "HEAD")].tree, keep=keep)

    # ---- GitResolve ----

    def pending(self, where: Path) -> Pending:
        replay = self.worktree(where).replay
        # a stopped rebase's HEAD is the commit it made so far
        at = replay.current if replay else self.must(where, "HEAD")
        head = self.objects[at].tree
        index = replay.index if replay else head
        unmerged = replay.unmerged if replay else set()
        disk = self.on_disk(where)
        tracked = index.keys() | unmerged
        unstaged = sorted(
            path
            for path in tracked
            if path in unmerged or disk.get(path) != index.get(path)
        )
        staged = {
            path: self.entry(index.get(path), unmerged=path in unmerged)
            for path in sorted(tracked | head.keys())
            if path in unmerged or index.get(path) != head.get(path)
        }
        others = disk.keys() - tracked
        untracked = sorted(others - self.ignored_paths(set(others)))
        return Pending(
            unstaged=tuple(unstaged), staged=staged, untracked=tuple(untracked)
        )

    def entry(self, body: bytes | None, *, unmerged: bool) -> str:
        """An index entry as `pending` names it: unmerged, removed, or its bytes' digest."""
        if unmerged:
            return "unmerged"
        if body is None:
            return "removed"
        return hashlib.sha1(body, usedforsecurity=False).hexdigest()

    def stage(self, worktree: Path, paths: tuple[str, ...]) -> None:
        replay = self.worktree(worktree).replay
        if replay is None:
            raise Unanswered("git", "the model stages only in a stopped rebase")
        disk = self.on_disk(worktree)
        for path in paths:
            if path in disk:
                replay.index[path] = disk[path]
            elif path in replay.index or path in replay.unmerged:
                replay.index.pop(path, None)
            else:
                raise Unanswered("git", f"pathspec '{path}' did not match any files")
            replay.unmerged.discard(path)

    def go_on(self, worktree: Path) -> str | Conflict | GitRefused:
        place = self.worktree(worktree)
        replay = place.replay
        if replay is None:
            return GitRefused(said="fatal: No rebase in progress?")
        if replay.unmerged:
            return Conflict(files=tuple(sorted(replay.unmerged)))
        current = replay.current
        if replay.index != self.objects[current].tree:
            # a resolution that leaves the commit empty drops it, as git 2.55 does
            stored = self.objects[replay.stopped]
            current = self.store(
                replay.index, (current,), stored.message, stored.author
            )
        current, again = self.replay_from(current, replay.rest, reapply=replay.reapply)
        if again is not None:
            return self.stopped_at(worktree, again)
        keep = self.untracked(worktree)
        place.rebase = place.replay = None
        self.branches[place.branch] = current
        self.lay(worktree, self.objects[current].tree, keep=keep)
        return current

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
            return GitRefused(
                said=f"{LEASE}: {branch} is at {there}, not {expect}", lease=True
            )
        self.remote[branch] = self.fetched[branch] = self.must(worktree, commit)
        return self.remote[branch]

    # ---- GitBranches ----

    def worktree_add(
        self, checkout: Path, path: Path, branch: str, start: str | None
    ) -> GitRefused | None:
        if path in self.worktrees or path.exists():
            raise Unanswered("git", f"{path} already exists")
        if start is not None and branch in self.branches:
            return GitRefused(said=f"fatal: a branch named '{branch}' already exists")
        if start is None and branch not in self.branches:
            raise Unanswered("git", f"invalid reference: {branch}")
        if start is not None:
            self.branches[branch] = self.must(checkout, start)
        self.worktrees[path] = Worktree(branch=branch)
        self.lay(path, self.objects[self.branches[branch]].tree)
        return None

    def registered(self, checkout: Path, path: Path, branch: str) -> Registered | None:
        for where, place in self.worktrees.items():
            if where != self.checkout and (where == path or place.branch == branch):
                return Registered(path=str(where), missing=not where.exists())
        return None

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

    # ---- GitTags ----

    def tag(self, checkout: Path, name: str, commit: str) -> GitRefused | None:
        wanted = self.resolve(checkout, commit)
        if wanted is None:
            return GitRefused(said=f"{commit} names no commit")
        there = self.tags.setdefault(name, wanted)
        if there != wanted:
            return GitRefused(said=f"the tag {name} is at {there}, not at {wanted}")
        return None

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

    def holds(self, head: str, commit: str) -> bool:
        """Whether the remote's commit `head` holds `commit`."""
        return commit in self.ancestors(head)

    def delete_remote(self, branch: str, expect: str) -> bool:
        """Delete the remote's `branch` only at `expect`."""
        if self.remote.get(branch) != expect:
            return False
        del self.remote[branch]
        return True
