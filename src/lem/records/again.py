"""`tasks/SLUG/again.json`: the owner's start again of a task, in a file of its own that no task
record names and no older release reads
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`,
"How it works"; the task's decisions 6 and 8).

It keeps four things. Each ask of the start again (`Asked`): the moment Lem put the start again to
the owner, and for one in his Inbox the question his reply answers; a refusal after his word held
writes one too, with no question, so that only a word of his after that refusal proves the next
run. And the intent (`Intent`), written once his word held and the refusals passed: the new task's
slug, its branch and the commit it starts from, the fetch's line, and his word, which a run again
reads in place of his Inbox or his session. And whether the run wrote `learned.md`, so that a run
again after the old worktree went never writes it again without the plan; and whether the start
again ran to its end (`done`), after which its intent is history: the old task is an ended task,
and a word to start it again meets the line that names `/lem new`.
"""

from lem.records.base import Frozen, Moment, Sha, Slug
from lem.records.owner_word import OwnerWord


class Asked(Frozen, frozen=True, kw_only=True):
    """One ask of the start again: when Lem put it to the owner, and in his Inbox the thread and
    the message of its question, with the key of its question block."""

    at: Moment
    thread_id: str | None = None
    message_id: str | None = None
    key: str | None = None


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
