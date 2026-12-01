"""The words before a command that only wrap it, which the load fence reads past: `timeout N`
(with its options), `time` (with `-p`) and `env NAME=VALUE`, so that `timeout 900 TEST` is a test
run as `TEST` is. A wrapper of any other form, and any other syntax of the shell, stays a word of
its part (`shell_parts.py`).
"""

import itertools
import re

# A word that sets a variable for the command after it.
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
# The options of `timeout` that take the next word as their value.
VALUED = frozenset(("-s", "-k", "--signal", "--kill-after"))
TIME_POSIX = "-p"
OPTION = "-"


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
        assigned = itertools.takewhile(ASSIGNMENT.match, rest)
        return after + len(list(assigned))
    if same(word, "time"):
        return after + int(rest[:1] == [TIME_POSIX])
    if same(word, "timeout"):
        return past_timeout(words, after)
    return at


def past_timeout(words: list[str], at: int) -> int:
    """Where the command begins past the options and the time of a `timeout` whose words start
    at `at`."""
    while "".join(words[at : at + 1]).startswith(OPTION):
        at += 2 if words[at] in VALUED else 1
    return at + 1


def same(word: str, name: str) -> bool:
    """Whether `word` runs the program `name`: the word itself, after `./`, or an absolute path
    that ends in `/` and the word."""
    absolute = word.startswith("/") and word.endswith(f"/{name}")
    return word in {name, f"./{name}"} or absolute
