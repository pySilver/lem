"""The words before a command that only wrap it, which the load fence reads past: `timeout N`
(with its options), `time` (with `-p`) and `env` with `-u NAME` and `NAME=VALUE`, so that
`timeout 900 TEST` is a test run as `TEST` is. A wrapper of any other form, and any other syntax
of the shell, stays a word of its part (`shell_parts.py`). `unread` names the wrapper word, or
the variable that `export`, `unset` and their kin name, whose change of the environment the lookup
of a tool's version does not follow.
"""

import itertools
import re

# A word that sets a variable for the command after it.
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
# The options of `timeout` that take the next word as their value.
VALUED = frozenset(("-s", "-k", "--signal", "--kill-after"))
TIME_POSIX = "-p"
OPTION = "-"
# The option of `env` that unsets a variable, as `-u NAME` or `-uNAME`; macOS's env reads both,
# and refuses GNU's `--unset NAME` (exit 127) and `--unset=NAME` (exit 1), 2026-12-21.
UNSET = "-u"
# The variables whose change the lookup does not follow: the PATH, and those that set the version
# that pyenv, rbenv or mise names (mise 2026.9.11 names another pnpm under `MISE_PNPM_VERSION`).
UNFOLLOWED = re.compile(r"PATH|PYENV_VERSION|RBENV_VERSION|MISE_\w+_VERSION")
# The shell's words that set or unset each variable they name, for the parts after them too, and
# the name in each of their words: alone, or before `=VALUE` or `+=VALUE`.
SETTERS = frozenset(("export", "declare", "typeset", "readonly", "local", "unset"))
NAMED = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?=\+?=|$)")


def past(words: list[str], at: int) -> int:
    """Where the command that starts at `at` begins, past each wrapper before it."""
    moved = past_one(words, at)
    while moved != at:
        at, moved = moved, past_one(words, moved)
    return at


def past_one(words: list[str], at: int) -> int:
    """Where the command begins past the one wrapper at `at`; `at` when none is there."""
    word = "".join(words[at : at + 1])
    after = at + 1
    rest = words[after:]
    if same(word, "env"):
        unset = past_unsets(words, after)
        assigned = itertools.takewhile(ASSIGNMENT.match, words[unset:])
        return unset + len(list(assigned))
    if same(word, "time"):
        return after + int(rest[:1] == [TIME_POSIX])
    if same(word, "timeout"):
        return past_timeout(words, after)
    return at


def past_unsets(words: list[str], at: int) -> int:
    """Where the words of an `env` go on past each `-u NAME` and `-uNAME` from `at`."""
    while "".join(words[at : at + 1]).startswith(UNSET):
        at += 2 if words[at] == UNSET else 1
    return at


def past_timeout(words: list[str], at: int) -> int:
    """Where the command begins past the options and the time of a `timeout` whose words start
    at `at`."""
    while "".join(words[at : at + 1]).startswith(OPTION):
        at += 2 if words[at] in VALUED else 1
    return at + 1


def unread(words: list[str]) -> str | None:
    """The first word of `words` that changes an environment in a way the lookup of a version
    does not follow: the PATH or a version variable that `NAME=value` sets, `-u` unsets or a
    command of `SETTERS` names, or an option that no wrapper reads past (`env -i`); None when
    none does."""
    lead = itertools.takewhile(ASSIGNMENT.match, words)
    at = past(words, len(list(lead)))
    head = "".join(words[at : at + 1])
    names = filter(UNFOLLOWED.fullmatch, changes(words, at))
    return next(names, head if head.startswith(OPTION) else None)


def changes(words: list[str], at: int) -> list[str]:
    """The name of each variable that the wrappers before the command at `at` of `words` set or
    unset, then of each that the command names when it is one of `SETTERS`."""
    names = changed(words[:at])
    command = words[at:]
    if "".join(command[:1]) in SETTERS:
        found = map(NAMED.match, command[1:])
        names.extend(match.group() for match in found if match)
    return names


def changed(words: list[str]) -> list[str]:
    """The name of each variable that `words`, the wrappers before a command, set with
    `NAME=value` or unset with `-u NAME` or `-uNAME`."""
    names: list[str] = []
    for word, after in itertools.pairwise((*words, "")):
        if ASSIGNMENT.match(word):
            names.append(word.partition("=")[0])
        elif word.startswith(UNSET):
            names.append(word.removeprefix(UNSET) or after)
    return names


def same(word: str, name: str) -> bool:
    """Whether `word` runs the program `name`: the word itself, after `./`, or an absolute path
    that ends in `/` and the word."""
    absolute = word.startswith("/") and word.endswith(f"/{name}")
    return word in {name, f"./{name}"} or absolute
