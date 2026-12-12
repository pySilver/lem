"""The reach rule of a git command in a task's session: no push and no stash anywhere, and a
command that changes a repository only in the task's own worktree, on its own branch.

The command's place is the folder it runs in (the event's `cwd`, a `cd` before it on the line)
moved by each `-C`; `--git-dir` or `--work-tree`, and a folder written with a variable, leave it
unknown, and a change in an unknown place is refused with the worktree's folder to write. A change
in a folder of no checkout of the task's repository (a throwaway repository in `/tmp`) is not the
task's to guard and goes through; one in the main checkout or another task's worktree is refused.
A command that only reads (`status`, `log`, `diff`, a `config --get`) goes through anywhere, as
does a `fetch` that writes only origin's copies, and `clone` and `init` make a repository of their
own.
"""

from types import MappingProxyType
from typing import NamedTuple

from lem.hooks import reach_place, reach_rebase, reach_refs, reach_words

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

# The options of git itself, before its command, that take the next word as their value.
VALUED = frozenset(
    (
        "-C",
        "-c",
        "--git-dir",
        "--work-tree",
        "--namespace",
        "--config-env",
        "--super-prefix",
        "--attr-source",
    )
)
FOLDER = "-C"
SETTING = "-c"
AIMED = frozenset(("--git-dir", "--work-tree"))
READS = frozenset(
    (
        "",
        "status",
        "log",
        "diff",
        "show",
        "rev-parse",
        "ls-files",
        "ls-tree",
        "ls-remote",
        "grep",
        "blame",
        "annotate",
        "cat-file",
        "describe",
        "shortlog",
        "for-each-ref",
        "merge-base",
        "name-rev",
        "rev-list",
        "show-ref",
        "show-branch",
        "help",
        "version",
        "var",
        "check-ignore",
        "check-attr",
        "check-ref-format",
        "count-objects",
        "whatchanged",
        "range-diff",
        "cherry",
        "diff-tree",
        "diff-files",
        "diff-index",
        "verify-commit",
        "verify-tag",
        "format-patch",
        "archive",
        "fsck",
        "clone",
        "init",
    )
)
# The commands that read in one form and change in another: the first words that change.
FIRST_CHANGES = MappingProxyType(
    {
        "reflog": frozenset(("expire", "delete", "drop")),
        "remote": frozenset(
            (
                "add",
                "remove",
                "rm",
                "rename",
                "set-url",
                "set-head",
                "set-branches",
                "prune",
                "update",
            )
        ),
        "notes": frozenset(
            ("add", "append", "copy", "edit", "merge", "remove", "prune")
        ),
        "submodule": frozenset(
            (
                "add",
                "update",
                "init",
                "deinit",
                "sync",
                "set-branch",
                "set-url",
                "absorbgitdirs",
            )
        ),
    }
)
CONFIG = "config"
CONFIG_WRITES = frozenset(
    (
        "set",
        "unset",
        "edit",
        "rename-section",
        "remove-section",
        "--unset",
        "--unset-all",
        "--add",
        "--replace-all",
        "--rename-section",
        "--remove-section",
        "-e",
        "--edit",
    )
)
CONFIG_READ_WORDS = frozenset(("get", "list", "-l"))
CONFIG_READ_STARTS = ("--get", "--list")
CONFIG_VALUED = frozenset(
    ("--type", "-f", "--file", "--blob", "--default", "--comment")
)
# A setting and its value: what `git config` with two plain words writes.
SET = 2
PUSH = (
    "Lem refused this git push: in a task's session Lem pushes and merges the task's branch "
    "itself (`lem land propose`). Commit on the task's branch, and leave the push to Lem."
)
STASH = (
    "Lem refused `git stash`: every worktree of the repository shares one stash, and a "
    "`stash pop` can take another task's changes. Set work aside in a commit on the task's "
    "branch instead, and undo it with `git reset --soft HEAD^` when you take it up again."
)
ALWAYS = MappingProxyType({"push": PUSH, "stash": STASH})


class Line(NamedTuple):
    """A git command: the folder it runs in (None when Lem cannot tell), the settings given on
    its line with `-c`, its command and the command's words."""

    place: str | None
    configs: tuple[str, ...]
    sub: str
    args: tuple[str, ...]


def refusal(
    words: Sequence[str],
    place: str | None,
    task: reach_place.Task | None,
    environ: Mapping[str, str],
) -> str | None:
    """Why the git command of `words`, the words after `git`, run in the folder `place`, is
    refused; None when it goes through. OSError when a file of git or git itself does not
    answer."""
    line = line_of(words, place)
    always = ALWAYS.get(line.sub)
    if always is not None:
        return always
    if task is None or not changes(line):
        return None
    return placed(line, task, environ)


def placed(
    line: Line, task: reach_place.Task, environ: Mapping[str, str]
) -> str | None:
    """Why the change of `line` is refused where it runs: in an unknown folder, in the main
    checkout or another task's worktree, or on a branch, a tag or a worktree that is not the
    task's own; None when it changes only the task's worktree and branch."""
    if line.place is None:
        return (
            "Lem refused this git command: it changes a repository, and Lem cannot tell in "
            "which folder it runs (a variable, or a `cd` Lem cannot follow). Write the "
            f"folder as it is: `git -C {task.worktree} ...`."
        )
    kind = reach_place.kind_of(task, line.place)
    if kind == reach_place.OUTSIDE:
        return None
    if kind == reach_place.OTHER:
        return (
            f"Lem refused this git command in {line.place}: in a task's session a git command "
            f"that changes a repository runs only in the task's worktree, {task.worktree}. "
            f"Run it there: `git -C {task.worktree} ...`."
        )
    refused = reach_refs.refusal(line.sub, line.args, task)
    return refused or reach_rebase.refusal(line, line.place, environ)


def line_of(words: Sequence[str], place: str | None) -> Line:
    """The git command of `words`, run in the folder `place`."""
    at = command_at(words)
    head = list(reach_words.options(words[:at], VALUED))
    sub = "".join(words[at : at + 1])
    args = tuple(words[at + 1 :])
    here = moved(place, head)
    return Line(here, configs_of(head), sub, args)


def command_at(words: Sequence[str]) -> int:
    """Where git's command is in `words`, past git's own options and their values."""
    at = 0
    while at < len(words) and words[at].startswith("-"):
        at += 2 if words[at] in VALUED else 1
    return at


def moved(place: str | None, head: Sequence[reach_words.Option]) -> str | None:
    """The folder git runs in from `place`, moved by each `-C` of git's options `head`; None
    when `--git-dir` or `--work-tree` aims it elsewhere, or Lem cannot tell it."""
    for name, said in head:
        if name == FOLDER:
            place = reach_place.folder(place, said)
        elif name in AIMED:
            place = None
    return place


def configs_of(head: Sequence[reach_words.Option]) -> tuple[str, ...]:
    """The settings git's options `head` give with `-c`."""
    return tuple(said for name, said in head if name == SETTING)


def changes(line: Line) -> bool:
    """Whether the git command of `line` changes a repository."""
    sub, args = line.sub, line.args
    if sub in READS:
        return False
    if sub == CONFIG:
        return config_writes(args)
    if sub in reach_refs.SHARED:
        return reach_refs.changes(sub, args)
    first = FIRST_CHANGES.get(sub)
    if first is None:
        return True
    return bool(args) and args[0] in first


def config_writes(args: tuple[str, ...]) -> bool:
    """Whether `git config` with `args` writes a setting."""
    if CONFIG_WRITES.intersection(args):
        return True
    if any(
        arg in CONFIG_READ_WORDS or arg.startswith(CONFIG_READ_STARTS) for arg in args
    ):
        return False
    return len(reach_words.plain(args, CONFIG_VALUED)) >= SET
