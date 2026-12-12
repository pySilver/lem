"""A workspace for the cases of a task that goes alone: a checkout with Lem set up on fakes, whose
command runs in the owner's own session of agterm, and the fake Plannotator as its Inbox
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`). The owner's "go alone" and "with
me" are words of Lem 0.4.26 that this release has no command for
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 4), so a case writes the
record as such a word of 0.4.26 left it (`World.worded`)."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Literal

import msgspec
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from lem.app.asks import send
from lem.kernel import clock
from lem.model.task import merge_mark
from lem.records.asks import Sender
from lem.store import places, tasks
from unit.asks import world as asks
from unit.sessions.terminal import with_caller
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from unit.sessions.terminal import LookingTerminal

SLUG = asks.SLUG
MORNING = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
LATER = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)
# A word of the owner's on a task that Lem 0.4.26 took: "go alone" or "with me".
type Said = Literal["alone", "with-me"]
# Criterion 1's interview: the form he answered already, the empty cell with its guess "Yes",
# and a question in words that has no recommended option. The choice of the form holds its
# context, a numbered story, each option's pro and cost and the `Why:` of its guess (criteria 4
# and 7 of `docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`).
INTERVIEW = """# The export of notes in order

:::question
Which export form?

The export writes the notes of one day to disk.

1. The owner exports the 3 notes of 5 December.
2. He opens the export to read the second note.

- [ ] A — one file for every note; pro: each note opens alone; cost: 3 files to send
- [ ] B — one file for each day; pro: one file to send; cost: he scrolls to the note

Recommended: A
Why: he reads one note at a time.
:::

:::question
Keep an empty cell for a missing note?

- [ ] Yes
- [ ] No

Recommended: Yes
:::

:::question-text
What does the file name say?
:::
"""


def worded_before(
    record: Record, said: Said, at: datetime, *, plan_only: bool = False
) -> Record:
    """The record as the owner's word `said` of Lem 0.4.26, said at `at`, left it: "with me"
    keeps the word and its moment; "go alone" keeps them, writes his merge mark (why "go alone")
    when the task has none, and for the stop after the plan keeps a stop the task has under his
    "plan only", sets one of his word's on a task with none, and with no "plan only" clears a
    stop his word set and keeps one of the open. The asks stay as they are."""
    task = record.task
    if said == "with-me":
        return replace(record, task=replace(task, mode="with-owner", mode_since=at))
    if plan_only:
        stop = (True, task.plan_only_word if task.plan_only else True)
    elif task.plan_only_word:
        stop = (False, False)
    else:
        stop = (task.plan_only, False)
    worded = replace(
        task, mode="alone", mode_since=at, plan_only=stop[0], plan_only_word=stop[1]
    )
    return merge_mark.marked(replace(record, task=worded), merge_mark.GO_ALONE, at)


@dataclass
class World:
    """The checkout, its ports and the caller's session, the fake Inbox, and its terminal."""

    checkout: Path
    here: Here
    inbox: FakePlannotator
    terminal: LookingTerminal

    def read(self, slug: str = SLUG) -> Record:
        """The task's record now."""
        return tasks.read(self.checkout / places.STATE, slug)

    def put(self, text: str = INTERVIEW) -> None:
        """The session puts the ask `text` into the task's thread."""
        path = asks.ask_file(self.checkout.parent / "session", text)
        asks.put_ask(self.checkout, self.inbox, path)

    def worded(
        self,
        said: Said,
        at: datetime = MORNING,
        slug: str = SLUG,
        *,
        plan_only: bool = False,
    ) -> Record:
        """The task's record as the owner's word `said` of Lem 0.4.26, said at `at`, left it
        (`worded_before`)."""
        record = self.read(slug)
        return tasks.update(
            self.checkout / places.STATE,
            slug,
            lambda now: worded_before(now, said, at, plan_only=plan_only),
            record.revision,
        )


def world_of(checkout: Path) -> World:
    """A workspace in `checkout`, with its own fake Inbox and terminal."""
    terminal = with_caller()
    here = here_of(checkout, terminal)
    inbox = FakePlannotator(session=asks.SESSION)
    return World(checkout=checkout, here=here, inbox=inbox, terminal=terminal)


def sent_as_before(world: World, slug: str = SLUG) -> None:
    """The newest ask of the task `slug`, a question of its interview, as Lem 0.4.23 sent it:
    written, then sent to the owner's Inbox. Lem 0.4.27 kept the same put in the session, a talk's
    place; an ask of 0.4.23, which keeps no place, reads as one of the Inbox, and the send writes
    its receipt."""
    state = world.checkout / places.STATE
    record = world.read(slug)
    *before, kept = record.task.asks
    assert kept.place == "session"
    old = msgspec.structs.replace(kept, place="inbox")
    tasks.update(
        state,
        slug,
        lambda now: msgspec.structs.replace(
            now, task=msgspec.structs.replace(now.task, asks=(*before, old))
        ),
        record.revision,
    )
    sender = Sender(by="session", claude=asks.SESSION)
    send.sent(world.inbox, (state, slug), old, sender, clock.now())
