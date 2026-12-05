"""A workspace for the cases of the owner's words "go alone", "with me", "busy" and "back": a
checkout with Lem set up on fakes, whose command runs in the owner's own session of agterm, and
the fake Plannotator as its Inbox (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`)."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from fakes.plannotator import FakePlannotator
from lem.app.tasks import alone, alone_reach
from lem.model.task.alone_word import Said, Word
from lem.store import places, tasks
from unit.asks import world as asks
from unit.sessions.terminal import with_caller
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from unit.sessions.terminal import LookingTerminal

SLUG = asks.SLUG
MORNING = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
LATER = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)
# Criterion 1's interview: the form he answered already, the empty cell with its guess "Yes",
# and a question in words that has no recommended option.
INTERVIEW = """# The export of notes in order

:::question
Which export form?

- [ ] A — one file for every note
- [ ] B — one file for each day

Recommended: A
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


@dataclass
class World:
    """The checkout, its reach (ports, the caller's session, the fake Inbox), and its
    terminal."""

    checkout: Path
    reach: alone_reach.Reach
    terminal: LookingTerminal

    @property
    def inbox(self) -> FakePlannotator:
        """The fake Inbox."""
        inbox = self.reach.inbox
        assert isinstance(inbox, FakePlannotator)
        return inbox

    def read(self, slug: str = SLUG) -> Record:
        """The task's record now."""
        return tasks.read(self.checkout / places.STATE, slug)

    def put(self, text: str = INTERVIEW) -> None:
        """The session puts the ask `text` into the task's thread."""
        path = asks.ask_file(self.checkout.parent / "session", text)
        asks.put_ask(self.checkout, self.inbox, path)

    def said(
        self,
        word: Said,
        at: datetime = MORNING,
        slug: str = SLUG,
        *,
        plan_only: bool = False,
    ) -> alone.Said:
        """The owner's word `word` on the task, said at `at`."""
        made = Word(said=word, at=at, plan_only=plan_only)
        return alone.said(self.reach, slug, made)


def world_of(checkout: Path) -> World:
    """A workspace in `checkout`, with its own fake Inbox and terminal."""
    terminal = with_caller()
    here = here_of(checkout, terminal)
    inbox = FakePlannotator(session=asks.SESSION)
    reach = alone_reach.Reach(here=here, inbox=inbox)
    return World(checkout=checkout, reach=reach, terminal=terminal)
