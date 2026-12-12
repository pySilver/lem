"""What the later steps of an ask add to it (`records/asks.py`): each page it opened at the
Mac, and each effect an answer owes while it has not run
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac" and "One answer,
wherever it comes from")."""

from typing import Literal

from lem.records.base import Frozen, Moment, TaskPath

# How a page ended: his answer read, an answer Lem could not read, Lem's stop (after his answer
# typed in the terminal or, for an ask of Lem 0.4.23, sent from the Inbox; after a withdrawal; or
# after "go alone" or "busy" of Lem 0.4.26), or his close with no answer. `lem ask page`
# reports Lem's stop by its cause (`model/asks/page_cause.py`).
type Ended = Literal["answered", "unread", "stopped", "dismissed"]
type Effect = Literal["withdraw", "stop"]


class PageAnswer(Frozen, frozen=True, kw_only=True):
    """What the owner's page of the criteria ended with, as `lem ask page` read it in Lem's own
    process: the option he picked (None for none), his notes in their order, and whether he
    pressed Approve. The criteria's ask keeps no answer of its own on its question, so this is
    the one record of his note on the page, and the proof of his word that `lem criteria change`
    and `approve` with `--source page` read
    (`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 3, decision
    40)."""

    pick: str | None = None
    notes: tuple[str, ...] = ()
    approved: bool = False


class PageWords(Frozen, frozen=True, kw_only=True):
    """His own words for one question on a page of Lem's, which `lem ask page` read in Lem's
    own process and could not take as an answer by itself (his words under `Other:`, or with no
    pick), kept on the question for the session's take, and when Lem read them. They are the
    proof of his word that `lem ask took --typed WORDS --question ASK/N --from-page` reads
    (`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 3; decisions 40
    and 42): his words in the session's transcript are not there to find."""

    words: str
    at: Moment


class Page(Frozen, frozen=True, kw_only=True):
    """A page the ask opened at the Mac: its number in the ask, the keys of the questions it
    shows in their order (each a question's `number`, as text), its process, its address and
    the path of its file, when it opened, how and when it ended, and, for a page of the
    criteria that ended with his answer, that answer (`said`; a key a record of the release
    before does not have, and reads as None)."""

    number: int
    keys: tuple[str, ...]
    pid: int
    address: str
    path: TaskPath
    opened: Moment
    ended: Ended | None = None
    ended_at: Moment | None = None
    said: PageAnswer | None = None


class Due(Frozen, frozen=True, kw_only=True):
    """An effect that an answer owes while it has not run: the withdrawal of answered questions
    in the Inbox (each `MESSAGE/KEY`, with an idempotency key of the ask and the answer, and the
    words of its message, kept so that a second send is the same message), or the stop of a page
    that runs."""

    effect: Effect
    supersedes: tuple[str, ...] = ()
    idempotency_key: str | None = None
    body: str | None = None
    page: int | None = None
    since: Moment


class HeldWithdrawal(Frozen, frozen=True, kw_only=True):
    """The withdrawal of questions of an ask that the Inbox had not taken yet: its words and the
    part of its key that names why (`model/asks/owed.py`), kept until the receipt of the ask's
    send gives the keys it names, and the moment it was decided."""

    body: str
    named: str
    since: Moment
