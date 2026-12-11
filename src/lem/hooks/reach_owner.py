"""A command in the owner's name, which no builder runs: only the task's session runs his word,
with his typed words or his reply as proof (criterion 14).

Read two ways. The rule reads a command's words: `lem land merge` and `lem decisions log` with
`--by owner`, `--typed` or `--reply`; `lem criteria approve` by the owner (none of Lem's own
`--small`, `--read`, `--alone`) or with a proof; `lem criteria change` with a proof; and `lem land
answer` and `lem ask took` in any form, since each records his answer (`ask took --inbox` too,
`app/asks/took_inbox.py`). When the guard fails, `matched` reads the event's text as `hooks/run`
reads it with `grep`, the same patterns: a builder's `agent_type` with any JSON spacing, and one of
`lem land merge`, `lem land answer`, `lem decisions log`, `lem criteria approve`, `lem criteria
change` with `--by owner`, `--typed` or `--reply`, or `lem ask took`. That match cannot tell a
command from a quote of it, so on a fault it also refuses a commit message that quotes one.
"""

import itertools
import re

from lem.hooks import wrapper_words

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Sequence

# The `agent_type` of Lem's builder: the plugin's agent (`lem:lem-builder`, a probe of
# 2026-12-11 with Claude Code 2.1.345 gave a plugin agent's type as `PLUGIN:NAME`) and a
# project's own copy of it.
BUILDERS = frozenset(("lem:lem-builder", "lem-builder"))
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
# The text match of a fault, the same as `hooks/run`'s.
BUILDER_TEXT = re.compile(r'"agent_type"\s*:\s*"(?:lem:)?lem-builder"')
HIS_TEXT = re.compile(
    r"lem\s+(?:land\s+(?:merge|answer)|decisions\s+log|criteria\s+(?:approve|change))"
)
PROOF_TEXT = re.compile(r"--by[\s=]+owner|--typed|--reply")
TOOK_TEXT = re.compile(r"lem\s+ask\s+took")


def in_his_name(words: Sequence[str]) -> bool:
    """Whether the command of `words` acts in the owner's name."""
    if not words or not wrapper_words.same(words[0], "lem"):
        return False
    verb = tuple(words[1:3])
    if verb in ANY_FORM:
        return True
    if verb == APPROVE and not LEMS_OWN.intersection(words):
        return True
    return verb in WITH_PROOF and by_owner(words[3:])


def by_owner(words: Sequence[str]) -> bool:
    """Whether `words` give `--by owner` or a proof of his word."""
    if any(word.startswith(PROOFS) or word == BY_JOINED for word in words):
        return True
    return BY in itertools.pairwise(words)


def matched(text: str) -> bool:
    """Whether the event's text names a builder and a command in the owner's name."""
    if not BUILDER_TEXT.search(text):
        return False
    if TOOK_TEXT.search(text):
        return True
    return bool(HIS_TEXT.search(text) and PROOF_TEXT.search(text))
