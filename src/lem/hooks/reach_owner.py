"""Only the task session's own agent runs a command in the owner's name, with his proof.

Read the words past runners, paths and Lem's own options. An approval of the criteria
counts unless it is Lem's own. Proof on a change or approval, or an owner's merge or
decision, counts too. Every `lem land answer`, `lem land repair`, `lem ask took` and
`lem task again` records his word, even `land repair --none` which ends his repair.

On a fault `matched` reads the event's text with the same patterns as `hooks/run`.
A nonempty `agent_id` marks a subagent. Quotes in the command are escaped in JSON,
so they cannot supply that key. The match cannot tell a command from a quote of it,
so it also refuses a commit message that quotes one.
"""

import itertools
import re

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Sequence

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
ANY_FORM = frozenset(
    (("land", "answer"), ("land", "repair"), ("ask", "took"), ("task", "again"))
)
APPROVE = ("criteria", "approve")
# The approvals Lem makes by its own rule (`lem criteria approve`).
LEMS_OWN = frozenset(("--small", "--read", "--alone"))
PROOFS = ("--typed", "--reply")
BY = ("--by", "owner")
BY_JOINED = "--by=owner"
# The text match of a fault, the same as `hooks/run`'s: an agent the session started, and `lem`
# with one closing quote of a quoted path to it (`\\"` in the event's JSON, or `'`) and any
# words between it and the noun.
STARTED_TEXT = re.compile(r'"agent_id"\s*:\s*"[^"]')
NOUN_TEXT = r"(?<![\w-])lem(?:\\?[\"'])?\s+(?:\S+\s+)*"
ANY_TEXT = re.compile(
    rf"{NOUN_TEXT}(?:land\s+(?:answer|repair)|ask\s+took|task\s+again)"
)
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
    """Whether the event's text names an agent the session started and a command in the
    owner's name."""
    if not STARTED_TEXT.search(text):
        return False
    # JSON spells a command's newline, tab and carriage return with a backslash.
    text = re.sub(r"\\[nrt]", " ", text)
    if ANY_TEXT.search(text):
        return True
    if APPROVE_TEXT.search(text) and not OWN_TEXT.search(text):
        return True
    return bool(HIS_TEXT.search(text) and PROOF_TEXT.search(text))
