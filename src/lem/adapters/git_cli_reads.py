"""Which git calls of the `git` adapter only read the local repository, by their words: those
start by `posix_spawn` (`hooks/spawn.py`), and every other call starts as `subprocess` starts it,
with every descriptor of the server closed in the child (`git_cli_shell.py`).

A call reads when its first word is a command that never writes and never reaches a remote
(`rev-parse`, `for-each-ref`, `merge-base`, `log`, `diff` and the others of `READS`), or is one
of the read forms of a command that can also write: `branch --show-current`, `config` with
`--get`, `hash-object` with no `-w`, `symbolic-ref` with one name and no other words but its
read flags, `worktree list`. A fetch, a push, a merge, a commit, a worktree's add or removal, a
branch's creation or deletion, a ref's update, and any call whose words this module does not
know, is no read: a long child must never hold a descriptor of another call (decision 25 of the
task lighter-board-server).
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

type Words = tuple[str, ...]

# The commands that only read, in any of their forms.
READS = frozenset(
    (
        "cat-file",
        "diff",
        "for-each-ref",
        "log",
        "ls-files",
        "ls-tree",
        "merge-base",
        "rev-list",
        "rev-parse",
        "show",
        "show-ref",
    )
)
# The option with which `log`, `diff` and `show` write a file.
OUTPUT = "--output"
# The flags `symbolic-ref` reads a ref with; any other word but the ref's name is a write.
REF_FLAGS = frozenset(("-q", "--quiet", "--short", "--recurse", "--no-recurse"))


def reads(args: Sequence[str]) -> bool:
    """Whether `git ARGS` only reads the local repository; no for a call whose first word is
    an option or a command this module does not know, and for one that writes its output to a
    file (`--output`)."""
    if not args or any(word.startswith(OUTPUT) for word in args):
        return False
    command = args[0]
    if command in READS:
        return True
    rule = FORMS.get(command)
    return rule is not None and rule(tuple(args[1:]))


def current_branch(rest: Words) -> bool:
    """`branch` reads only as `branch --show-current`."""
    return rest == ("--show-current",)


def got(rest: Words) -> bool:
    """`config` reads only with `--get`, which git takes with no write beside it."""
    return "--get" in rest


def unwritten(rest: Words) -> bool:
    """`hash-object` reads unless `-w` writes the object."""
    return "-w" not in rest


def one_ref(rest: Words) -> bool:
    """`symbolic-ref` reads with one name and its read flags alone; with two names, or with
    `-d` or `-m`, it writes."""
    named = [word for word in rest if word not in REF_FLAGS]
    return len(named) == 1 and not named[0].startswith("-")


def listed(rest: Words) -> bool:
    """`worktree` reads only as `worktree list`."""
    return rest[:1] == ("list",)


# The commands that can also write, each with the test of its read forms.
FORMS: MappingProxyType[str, Callable[[Words], bool]] = MappingProxyType(
    {
        "branch": current_branch,
        "config": got,
        "hash-object": unwritten,
        "symbolic-ref": one_ref,
        "worktree": listed,
    }
)
