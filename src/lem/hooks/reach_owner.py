"""A command in the owner's name, which no agent the task's session started runs: only the
session's own agent runs his word, with his typed words or his reply as proof (criterion 14 of
`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, criteria 1 to 4 of
`docs/plans/2026-12-12-every-agent-held-to-owner-word.md`).

Read two ways. The rule reads a command's words: `lem land merge` and `lem decisions log` with
`--by owner`, `--typed` or `--reply`; `lem criteria approve` by the owner (none of Lem's own
`--small`, `--read`, `--alone`) or with a proof; `lem criteria change` with a proof; `lem land
answer`, `lem land repair` and `lem ask took` in any form, since each records his answer (`ask
took --inbox` too, `app/asks/took_inbox.py`; `land repair --none` ends the repair his word
started); and `lem task again` in any form, his start again of a task, which ends it
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, task 4). Lem is any word whose
last part is `lem` (`lem`, `.venv/bin/lem`, an absolute path), wherever it stands in the command,
so that a runner before it (`uv run lem`, `python -m lem`, `sudo lem`) runs it too, and the noun
and the verb are read past Lem's own options (`lem --repo PATH land merge`). When the guard fails,
`matched` reads the event's text as `hooks/run` reads it with `grep`, the same patterns: the key
`"agent_id"` with a value that is not empty, with any JSON spacing, which only an agent the session
started has; and `lem`, or a quoted path that ends in it, with any number of words before the noun
(a quoted path with spaces is several), then `lem land answer`, `lem land repair`, `lem ask took`,
`lem task again` or `lem criteria approve` in any form but Lem's own approvals, or `lem land
merge`, `lem decisions log` or `lem criteria change` with `--by owner`, `--typed` or `--reply`.
The key matches only the event's own: a command or a file's text is a JSON string, whose quotes
JSON writes with a backslash before them, and the inputs of the tools the hook holds have no key
`agent_id`. That match cannot tell a command from a quote of it, so on a fault it also refuses a
commit message that quotes one.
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
