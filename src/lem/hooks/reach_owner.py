"""A command in the owner's name, which no builder runs: only the task's session runs his word,
with his typed words or his reply as proof (criterion 14).

Read two ways. The rule reads a command's words: `lem land merge` and `lem decisions log` with
`--by owner`, `--typed` or `--reply`; `lem criteria approve` by the owner (none of Lem's own
`--small`, `--read`, `--alone`) or with a proof; `lem criteria change` with a proof; and `lem land
answer` and `lem ask took` in any form, since each records his answer (`ask took --inbox` too,
`app/asks/took_inbox.py`). Lem is any word whose last part is `lem` (`lem`, `.venv/bin/lem`, an
absolute path), wherever it stands in the command, so that a runner before it (`uv run lem`,
`python -m lem`, `sudo lem`) runs it too, and the noun and the verb are read past Lem's own
options (`lem --repo PATH land merge`). When the guard fails, `matched` reads the event's text as
`hooks/run` reads it with `grep`, the same patterns: a builder's `agent_type` with any JSON
spacing, and `lem` with at most `OPTION_WORDS` words before the noun, then `lem land answer`, `lem
ask took` or `lem criteria approve` in any form but Lem's own approvals, or `lem land merge`, `lem
decisions log` or `lem criteria change` with `--by owner`, `--typed` or `--reply`. That match
cannot tell a command from a quote of it, so on a fault it also refuses a commit message that
quotes one.
"""

import itertools
import re

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Sequence

# The `agent_type` of Lem's builder: the plugin's agent (`lem:lem-builder`, a probe of
# 2026-12-11 with Claude Code 2.1.345 gave a plugin agent's type as `PLUGIN:NAME`) and a
# project's own copy of it.
BUILDERS = frozenset(("lem:lem-builder", "lem-builder"))
LEM = "lem"
# Lem's own option before its noun that takes the next word as its value (`cli/place.py`).
REPO = "--repo"
OPTION = "-"
# The commands in his name with a proof or `--by owner`, and those in any form.
WITH_PROOF = frozenset(
    (
        ("land", "merge"),
        ("decisions", "log"),
        ("criteria", "approve"),
        ("criteria", "change"),
    )
)
ANY_FORM = frozenset((("land", "answer"), ("ask", "took")))
APPROVE = ("criteria", "approve")
# The approvals Lem makes by its own rule (`lem criteria approve`).
LEMS_OWN = frozenset(("--small", "--read", "--alone"))
PROOFS = ("--typed", "--reply")
BY = ("--by", "owner")
BY_JOINED = "--by=owner"
# The text match of a fault, the same as `hooks/run`'s: the words it reads past between `lem`
# and the noun (`--repo PATH`, a few more for a later option).
OPTION_WORDS = 4
BUILDER_TEXT = re.compile(r'"agent_type"\s*:\s*"(?:lem:)?lem-builder"')
NOUN_TEXT = rf"(?<![\w-])lem\s+(?:\S+\s+){{0,{OPTION_WORDS}}}"
ANY_TEXT = re.compile(rf"{NOUN_TEXT}(?:land\s+answer|ask\s+took)")
APPROVE_TEXT = re.compile(rf"{NOUN_TEXT}criteria\s+approve")
OWN_TEXT = re.compile(r"--(?:small|read|alone)")
HIS_TEXT = re.compile(rf"{NOUN_TEXT}(?:land\s+merge|decisions\s+log|criteria\s+change)")
PROOF_TEXT = re.compile(r"--by[\s=]+owner|--typed|--reply")


def in_his_name(words: Sequence[str]) -> bool:
    """Whether the command of `words` runs Lem in the owner's name."""
    lems = [at for at, word in enumerate(words) if is_lem(word)]
    return any(acts(words[at + 1 :]) for at in lems)


def is_lem(word: str) -> bool:
    """Whether the word `word` names the program `lem`: the word itself or a path to it."""
    return word.rpartition("/")[2] == LEM


def acts(words: Sequence[str]) -> bool:
    """Whether `words`, the words after `lem`, act in the owner's name."""
    at = noun_at(words)
    verb = tuple(words[at : at + 2])
    if verb in ANY_FORM:
        return True
    if verb == APPROVE and not LEMS_OWN.intersection(words):
        return True
    return verb in WITH_PROOF and by_owner(words[at + 2 :])


def noun_at(words: Sequence[str]) -> int:
    """Where Lem's noun is in `words`, past Lem's own options and the value of `--repo`."""
    at = 0
    while at < len(words) and words[at].startswith(OPTION):
        at += 2 if words[at] == REPO else 1
    return at


def by_owner(words: Sequence[str]) -> bool:
    """Whether `words` give `--by owner` or a proof of his word."""
    if any(word.startswith(PROOFS) or word == BY_JOINED for word in words):
        return True
    return BY in itertools.pairwise(words)


def matched(text: str) -> bool:
    """Whether the event's text names a builder and a command in the owner's name."""
    if not BUILDER_TEXT.search(text):
        return False
    # JSON spells a command's newline, tab and carriage return with a backslash.
    text = re.sub(r"\\[nrt]", " ", text)
    if ANY_TEXT.search(text):
        return True
    if APPROVE_TEXT.search(text) and not OWN_TEXT.search(text):
        return True
    return bool(HIS_TEXT.search(text) and PROOF_TEXT.search(text))
