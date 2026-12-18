"""The one reader of Plannotator's refusal of a withdrawal for the owner's unsent pick.

Plannotator 0.29.42 (its `planSupersede`, read in the installed binary on 2026-12-18) refuses a
plain `supersedes` ref that names a question the owner picked and did not send. It writes one
sentence for each such question, ends the whole send, and lists the thread's open questions:

    supersedes MSG: the person has picked "Merge" on MSG/q-1 and it may still be sent, so it was
    not replaced. Send what you meant to add as a reply in this thread instead: reply_to MSG,
    without supersedes. Only if your work changed the question so that pick no longer fits,
    replace it on purpose with supersedes ["MSG/q-1@1"]. Nothing was sent. Open questions in
    this thread: MSG/q-1 (Merge gift-note at d41e0a2?).

`read` takes those words whatever comes before them (the server's client keeps the tool's
`CODE: WHY`, the session's adapter gives `... was refused: WHY`) and gives the refs to send
again: each ref of the first send whose questions a sentence names, as the `MESSAGE/KEY@N` ids
the sentences give, and each other ref as it was. A whole-message ref names every question of
its message, so its replace names each other open question of that message that the list
names too, and no question of it stays open. The ids come from Plannotator's own words after the
quoted pick, and the list of each sentence is read as JSON: the pick is the owner's text, which
may hold any words or lines, so nothing is read from it. Any other refusal, and a pick sentence
whose id it cannot read, gives None, which stays an error as before.

The server's withdrawal (`addons/inbox/payload.py`) and a task's own (`app/asks/due.py`) send
that replace under one form of key (`key_of`), from the one digest of a key (`short`).
"""

import re
from itertools import chain

import msgspec

from lem.kernel.files import digest
from lem.records.base import Frozen

# Plannotator's words after the quoted pick of one sentence, up to the list of the id that
# replaces the question on purpose.
PICKED = re.compile(
    r" on (?P<question>[^\s/]+/[^\s/@]+) and it may still be sent, so it was not replaced\. "
    r"Send what you meant to add as a reply in this thread instead: reply_to \S+, without "
    r"supersedes\. Only if your work changed the question so that pick no longer fits, "
    r"replace it on purpose with supersedes (?P<ids>\[[^\]\n]*\])\."
)
# The words of each pick sentence, counted to find a sentence whose id `PICKED` cannot read.
STILL = "and it may still be sent, so it was not replaced."
# The last sentence of a refusal, with each open question of the thread as `ID (PROMPT)`.
LISTING = "Open questions in this thread: "
LISTED = re.compile(r"(?:^|; )(?P<question>[^\s;/()@]+/[^\s;/()@]+) \(")
REVISION = re.compile(r"(?P<question>[^\s/]+/[^\s/@]+)@\d+")
# The list of one pick sentence: one id, and nothing else.
ONE_ID = msgspec.json.Decoder(tuple[str])
# The hex digits of a digest in a key (`short`).
SHORT = 12


class Picks(Frozen, frozen=True, kw_only=True):
    """What a pick refusal gives: the refs to send again in `supersedes` (`refs`)."""

    refs: tuple[str, ...]


def read(why: str, refs: tuple[str, ...]) -> Picks | None:
    """The refs to send again in place of `refs`, the first send's `supersedes`, after the
    refusal `why`; None when `why` holds no pick sentence, a pick sentence whose id it cannot
    read, or one whose question no ref of `refs` names."""
    found = tuple(PICKED.finditer(why))
    if not found or len(found) != why.count(STILL):
        return None
    picked = tuple(filter(None, map(revised, found)))
    if len(picked) != len(found):
        return None
    if not all(covered(refs, one) for one in picked):
        return None
    listed = listing(why)
    again = chain.from_iterable(changed(ref, picked, listed) for ref in refs)
    return Picks(refs=tuple(dict.fromkeys(again)))


def revised(found: re.Match[str]) -> str | None:
    """The one id `MESSAGE/KEY@N` of a pick sentence, read as JSON; None when its list holds
    anything else."""
    try:
        one = ONE_ID.decode(found["ids"])[0]
    except msgspec.DecodeError:
        return None
    whole = REVISION.fullmatch(one)
    if whole is None or whole["question"] != found["question"]:
        return None
    return one


def covered(refs: tuple[str, ...], picked: str) -> bool:
    """Whether a ref of `refs` names the question of the id `picked`."""
    return any(names(ref, picked) for ref in refs)


def names(ref: str, picked: str) -> bool:
    """Whether the ref `ref` names the question of the id `picked`: the question itself, or the
    whole message it belongs to."""
    question = picked.partition("@")[0]
    return ref in {question, message_of(question)}


def message_of(question: str) -> str:
    """The message id of the id `MESSAGE/KEY` or `MESSAGE/KEY@N`."""
    return question.partition("/")[0]


def changed(
    ref: str, picked: tuple[str, ...], listed: tuple[str, ...]
) -> tuple[str, ...]:
    """The ref `ref` as it goes again: as it was, when no pick names its questions; else the
    ids of its picked questions, and, for a whole message, each other open question of it."""
    mine = tuple(one for one in picked if names(ref, one))
    if not mine or "/" in ref:
        return mine or (ref,)
    named = {one.partition("@")[0] for one in mine}
    others = (one for one in listed if message_of(one) == ref)
    return (*mine, *(one for one in others if one not in named))


def listing(why: str) -> tuple[str, ...]:
    """The ids of the open questions that the refusal's last sentence lists, in its order;
    none when it has no such sentence."""
    _, found, listed = why.rpartition(LISTING)
    if not found:
        return ()
    return tuple(one["question"] for one in LISTED.finditer(listed))


def key_of(first: str, refs: tuple[str, ...]) -> str:
    """The idempotency key of a replace on purpose: the first send's key `first` and a short
    digest of the refs `refs` it sends, so that a pick refusal at another revision gets a key of
    its own."""
    return f"{first}-{short(msgspec.json.encode(refs))}"


def short(body: bytes) -> str:
    """The first hex digits of the sha256 of `body`, for a key."""
    return digest(body)[:SHORT]
