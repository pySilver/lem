"""How a program's arguments name the script file it runs, for a shell and for Python
(`criteria.shell_script` and `python_script` on `main`): which programs are a shell or Python,
which word is the script, which is an option, and which is an option's operand.
`checks_red.Command` reads a test's command with them.
"""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

# The shells a test command may start a script with, by the name of the program.
SHELLS = frozenset(("sh", "bash", "dash", "ksh", "zsh"))
# Python, by the name of the program: `python`, `python3` and `python3.N`, which end with exit 2
# when their script file is not there (`python3 -I -B missing.py`, checked on 2026-11-21).
PYTHON = re.compile(r"python(3(\.\d+)?)?")
# The file a folder holds that Python runs when the folder is its script.
MAIN = "__main__.py"
# What one word of a program's arguments says of its script file: the next word is it, the next
# word is this option's operand, there is none (standard input, a command, a module), this word
# is an option on its own, or this word is it.
NEXT = "next"
SKIP = "skip"
NONE = "none"
ON = "on"
SCRIPT = "script"
# The acts that take the next word, and those after which the next word is read.
TAKE_NEXT = frozenset((NEXT, SKIP))
READ_ON = frozenset((SKIP, ON))
LONG = "--"
DASH = "-"


@dataclass(frozen=True, kw_only=True, slots=True)
class Grammar:
    """How a program's arguments name the script file it runs: the marks of an option, the
    short options whose operand is a command or a module, the short options that take the rest
    of their word or the next one, and the words with a meaning of their own."""

    marks: tuple[str, ...]
    operand: frozenset[str]
    takes: str = ""
    exact: tuple[tuple[str, str], ...]

    def script(self, words: Sequence[str]) -> str | None:
        """The script file the arguments start, or None when they start none."""
        rest = iter(words)
        for word in rest:
            act = self.act(word)
            operand = next(rest, None) if act in TAKE_NEXT else None
            if act not in READ_ON:
                return {NEXT: operand, SCRIPT: word}.get(act)
        return None

    def act(self, word: str) -> str:
        """What one word says of the script file. Short options may share one word (`-IB`);
        the letters after one that takes an operand are that operand."""
        known = dict(self.exact).get(word)
        if known:
            return known
        if word.startswith(LONG):
            return NONE
        if not word.startswith(self.marks):
            return SCRIPT
        marks = [word.find(mark) for mark in self.takes]
        found = [index for index in marks if index != -1]
        cut = min(found, default=None)
        letters = set(word[1:cut])
        if word.startswith(DASH) and letters & self.operand:
            return NONE
        return SKIP if cut == len(word) - 1 else ON


SHELL_ARGS = Grammar(
    marks=(DASH, "+"),
    operand=frozenset("c"),
    exact=(
        ("-o", SKIP),
        ("+o", SKIP),
        (LONG, NEXT),
        (DASH, NONE),
        ("+", NONE),
    ),
)
PYTHON_ARGS = Grammar(
    marks=(DASH,),
    operand=frozenset("cm"),
    takes="WX",
    exact=((LONG, NEXT), ("--check-hash-based-pycs", SKIP), (DASH, NONE)),
)
