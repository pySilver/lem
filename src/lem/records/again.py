"""`tasks/SLUG/again.json`: the owner's start again of a task, in a file of its own that no task
record names.

It keeps four things. Each ask of the start again (`Asked`): the moment Lem put the start again
to the owner, and for one in his Inbox the question his reply answers and the session it went to
(`to`, a key the release before drops); a refusal of the start again's checks after his word
held writes one too, with no question, so that only a word of his after that refusal proves the
next run (a busy step lock and `again-base` write none). And the intent
(`Intent`), written once his word held and the refusals passed: the new task's slug, its branch
and the commit it starts from, the fetch's line, and his word, which a run again reads in place
of his Inbox or his session. And whether the run wrote `learned.md`, so that a run again after
the old worktree went never writes it again without the plan; and whether the start again ran to
its end (`done`), after which its intent is history. A pick of his that `lem ask show` listed to
a session is noted in the task's record (`HeardPick`), never here: only that record has a lock.
"""

from lem.records.base import Frozen, Moment, Sha, Slug
from lem.records.owner_word import OwnerWord


class Asked(Frozen, frozen=True, kw_only=True):
    """One ask of the start again: when Lem put it to the owner, and in his Inbox the thread and
    the message of its question, the key of its question block, and the session the Inbox
    brings his reply to (`to`, as `identity.named` names it; None when it went as nobody)."""

    at: Moment
    thread_id: str | None = None
    message_id: str | None = None
    key: str | None = None
    to: str | None = None


class Intent(Frozen, frozen=True, kw_only=True):
    """The start again his word proved: the new task, its branch, the commit of the base it
    starts from, the line of a fetch that did not run, his word, and when it was written."""

    new: Slug
    branch: str
    start: Sha
    said: str | None = None
    word: OwnerWord
    at: Moment


class Again(Frozen, frozen=True, kw_only=True):
    """The file whole: the asks in their order, the intent once there is one, whether the
    start again wrote `learned.md`, and whether it ran to its end."""

    asks: tuple[Asked, ...] = ()
    intent: Intent | None = None
    learned: bool = False
    done: bool = False


class HeardPick(Frozen, frozen=True, kw_only=True):
    """A reply of the owner's to a start again's question, a pick or his other words, that `lem
    ask show` listed to a session of the task: its id, and that session, as `identity.named`
    names it."""

    reply: str
    session: str
