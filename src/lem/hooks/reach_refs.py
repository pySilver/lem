"""The reach rule of a git command that changes a branch, a tag or a worktree, wherever it runs:
branches, tags and worktrees are shared by the main checkout and every worktree, so an agent of a
task's session changes only the task's own branch, no tag and no worktree.

A branch is changed by `branch` with `-d`, `-D`, `-f`, `-m`, `-M`, `-c`, `-C` or `-u`, or with a
name and no option that lists (a new branch); by `checkout -b`, `-B` or `--orphan`, and `switch -c`
or `-C`; by a `switch` to a branch, and a `checkout` of a branch of the repository (a local one,
or a remote's that git makes a local one of, as `--track` does), since the worktree's next commit
moves that branch;
a `checkout` or `switch` that detaches, and a `checkout` of files or of a commit, change none; by
`update-ref`; by the branch a `rebase` names after its base; and by a `fetch` whose
refspec writes a local ref (`main:main`). A plain `fetch` writes only origin's copies and goes
through anywhere. Any `tag` but a list of tags, and any `worktree` but `list`, is refused.
"""

from types import MappingProxyType

from lem.hooks import reach_words, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from pathlib import Path

    from lem.hooks.reach_place import Task

type Args = tuple[str, ...]

BRANCH = "branch"
TAG = "tag"
WORKTREE = "worktree"
FETCH = "fetch"
SHARED = frozenset((BRANCH, TAG, WORKTREE, FETCH))
HEAD = "HEAD"
HEADS = "refs/heads/"
# The options of `git branch` that change the branches the command names, and those that list.
NAMES_CHANGED = frozenset(
    (
        "-d",
        "-D",
        "--delete",
        "-m",
        "-M",
        "--move",
        "-c",
        "-C",
        "--copy",
        "-u",
        "--set-upstream-to",
        "--unset-upstream",
        "--edit-description",
    )
)
LISTS = frozenset(
    (
        "-l",
        "--list",
        "-a",
        "--all",
        "-r",
        "--remotes",
        "-v",
        "-vv",
        "--verbose",
        "--contains",
        "--no-contains",
        "--merged",
        "--no-merged",
        "--points-at",
        "--show-current",
        "--format",
        "--sort",
        "--column",
        "--no-column",
    )
)
BRANCH_VALUED = frozenset(("-u", "--set-upstream-to"))
# The options of `git tag` that only list or check tags, each also as the start of a word
# (`-n5`).
TAG_READS = (
    "-l",
    "--list",
    "-n",
    "--contains",
    "--no-contains",
    "--merged",
    "--no-merged",
    "--points-at",
    "-v",
    "--verify",
    "--column",
    "--no-column",
    "--sort",
    "--format",
)
# The options that make a branch, by command, each with its name as its value.
MAKES = MappingProxyType(
    {
        "checkout": frozenset(("-b", "-B", "--orphan")),
        "switch": frozenset(("-c", "-C", "--create", "--force-create", "--orphan")),
    }
)
# The options of `checkout` and `switch` that leave HEAD on no branch, the word for the branch
# checked out before, which Lem cannot read, and the folders and file of git's branches.
DETACHES = frozenset(("--detach", "-d"))
PREVIOUS = "-"
REMOTES = "refs/remotes"
PACKED = "packed-refs"
REBASE_VALUED = frozenset(
    (
        "--onto",
        "-s",
        "--strategy",
        "-X",
        "--strategy-option",
        "-x",
        "--exec",
    )
)
UPDATE_VALUED = frozenset(("-m",))
# The options of `git fetch` that take the next word as their value.
FETCH_VALUED = frozenset(
    (
        "-j",
        "--jobs",
        "--depth",
        "--deepen",
        "--shallow-since",
        "--shallow-exclude",
        "-o",
        "--server-option",
        "--upload-pack",
        "--negotiation-tip",
        "--refmap",
    )
)
# A refspec's mark of the ref it writes (`main:main`), and of a forced write (`+`).
INTO = ":"
FORCED = "+"
STDIN = "--stdin"
# What an update-ref of refs read from stdin names: no branch Lem can tell.
UNREAD = "(the refs on standard input)"
WORKTREES = (
    "Lem refused this `git worktree` command: worktrees are shared by the main checkout and "
    "every task, and Lem adds and removes a task's worktree itself."
)
TAGS = (
    "Lem refused this `git tag` command: tags are shared by the main checkout and every "
    "worktree, and no agent of a task's session changes one. Listing tags goes through."
)
WHOLE = MappingProxyType({WORKTREE: WORKTREES, TAG: TAGS})


def changes(sub: str, args: Args) -> bool:
    """Whether `git branch`, `git fetch`, `git tag` or `git worktree` with `args` changes
    something: a `fetch` only with a refspec that writes a local ref."""
    if sub == BRANCH:
        return branch_names(args) is not None
    if sub == FETCH:
        return fetched(args) is not None
    if sub == TAG:
        return bool(args) and not lists(args)
    return bool(args) and args[0] != "list"


def lists(args: Args) -> bool:
    """Whether `git tag` with `args` only lists or checks tags."""
    return any(arg.startswith(TAG_READS) for arg in args)


def refusal(sub: str, args: Args, task: Task) -> str | None:
    """Why the change of `sub` with `args` is refused: a worktree, a tag, or a branch that is
    not the task's; None when it changes only the task's own branch, or names none."""
    shared = WHOLE.get(sub)
    if shared is not None:
        return shared
    names = touched(sub, args, task) or []
    branch = task.branch() if names else None
    foreign = [name for name in names if not own(name, branch)]
    return refused(", ".join(foreign), branch, task) if foreign else None


def refused(foreign: str, branch: str | None, task: Task) -> str:
    """Why a change of the branches `foreign` is refused, the task's own being `branch`."""
    if branch is None:
        return (
            f"Lem refused this git command: it changes the branch {foreign}, and Lem cannot "
            f"read the task's branch from its record in {task.folder}, so it refuses a "
            "change of every branch named."
        )
    return (
        f"Lem refused this git command: it changes the branch {foreign}, and an agent of a "
        f"task's session changes only the task's own branch, {branch}, since branches are "
        "shared by the main checkout and every worktree."
    )


def touched(sub: str, args: Args, task: Task) -> list[str] | None:
    """The branches the command `sub` with `args` changes by name; None when it names none.
    OSError when a file of git does not read."""
    makes = MAKES.get(sub)
    if makes is not None:
        return made(args, makes) or switched(sub, args, makes, task)
    reader = READERS.get(sub)
    return reader(args) if reader else None


def switched(
    sub: str, args: Args, valued: frozenset[str], task: Task
) -> list[str] | None:
    """The branch a `checkout` or a `switch` with `args` puts the worktree on, whose next commit
    moves it: the name a `switch` gives, `-`, a branch of the repository that a `checkout`
    names, or the branch that `--track` makes of a remote's; None when it detaches, names no
    branch or more than one word, or checks out files or a commit."""
    valued = valued | {"--conflict", "--pathspec-from-file"}
    flags = reach_words.named(args, valued)
    operands = reach_words.plain(args, valued)
    if flags & DETACHES or len(operands) != 1:
        return None
    if sub == "checkout" and (
        ("--" in args and args[-1] != "--") or "--pathspec-from-file" in flags
    ):
        return None
    name = operands[0]
    if flags & {"-t", "--track"}:
        # Git uses the branch below the remote name, including any folders in that branch.
        remote = name.removeprefix(f"{REMOTES}/")
        return [remote.partition("/")[2] or name]
    if sub == "switch" or name == PREVIOUS or is_branch(task, name):
        return [name]
    return None


def is_branch(task: Task, name: str) -> bool:
    """Whether `name` is a branch of the task's repository, local or a remote's, as a file of
    git's folder or a line of its `packed-refs`; OSError when a file of git does not read."""
    from pathlib import Path

    common = Path(where.common_dir(f"{task.main}/.git"))
    remotes = common / REMOTES
    found = [f"{HEADS}{name}"]
    if remotes.is_dir():
        listed = [remote.name for remote in remotes.iterdir()]
        found.extend(f"{REMOTES}/{remote}/{name}" for remote in listed)
    if any((common / ref).is_file() for ref in found):
        return True
    return packed(common, name)


def packed(common: Path, name: str) -> bool:
    """Whether the `packed-refs` of git's folder `common` holds the branch `name`."""
    try:
        text = (common / PACKED).read_text(errors="replace")
    except FileNotFoundError:
        return False
    refs = (line.partition(" ")[2] for line in text.splitlines())
    return any(names(ref, name) for ref in refs)


def names(ref: str, name: str) -> bool:
    """Whether the ref `ref` is the branch `name`, local or a remote's."""
    if ref == f"{HEADS}{name}":
        return True
    prefix = f"{REMOTES}/"
    branch = ref.removeprefix(prefix).partition("/")[2]
    return ref.startswith(prefix) and branch == name


def made(args: Args, makes: frozenset[str]) -> list[str] | None:
    """The branches a `checkout` or a `switch` with `args` makes or moves by an option of
    `makes`."""
    found = reach_words.options(args, makes)
    return [said for name, said in found if name in makes] or None


def updated(args: Args) -> list[str]:
    """The ref an `update-ref` with `args` changes."""
    if STDIN in args:
        return [UNREAD]
    return reach_words.plain(args, UPDATE_VALUED)[:1]


def fetched(args: Args) -> list[str] | None:
    """The local refs a `git fetch` with `args` writes by a refspec (`main:main`); None for a
    fetch that writes only origin's copies, which goes through anywhere."""
    specs = reach_words.plain(args, FETCH_VALUED)[1:]
    written = [spec.partition(INTO)[2] for spec in specs if INTO in spec]
    return [ref.removeprefix(FORCED) for ref in written if ref] or None


def rebased(args: Args) -> list[str] | None:
    """The branch a `rebase` with `args` names after its base, which it checks out and moves."""
    return reach_words.plain(args, REBASE_VALUED)[1:2] or None


def branch_names(args: Args) -> list[str] | None:
    """The branches `git branch` with `args` changes: each it names after an option that
    changes, the new one it makes, or None when it only lists."""
    options = reach_words.named(args, BRANCH_VALUED)
    names = reach_words.plain(args, BRANCH_VALUED)
    if options & NAMES_CHANGED:
        return names
    if options & LISTS or not names:
        return None
    return names[:1]


def own(name: str, branch: str | None) -> bool:
    """Whether `name` is the task's own branch, `branch`."""
    if branch is None:
        return False
    return name in {branch, f"{HEADS}{branch}", HEAD}


# The commands whose words name the branches they change, each with its reader.
READERS = MappingProxyType(
    {
        BRANCH: branch_names,
        FETCH: fetched,
        "update-ref": updated,
        "rebase": rebased,
    }
)
