"""What the card's own waiter keeps between its polls for a pick by time (`by_time.py`): Lem's
home folder, the environment that reaches agterm, its clock and its read of agterm's input, the
owner's rule as it last read it (at most once a minute: one snapshot for each poll), and the
moment it first saw the rule on, from which a card's minutes count when it was asked before. So
a rule switched on over cards that wait takes none for its minutes, and a waiter that starts
again takes no batch.

His activity is read only when a card is due: the stamp of his last message first, agterm's
input second, and both again right before the write.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.app.asking import agterm_idle, keys, saved
from lem.app.owner import auto_pick
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.owner import pick
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from datetime import datetime, timedelta
    from pathlib import Path

    from lem.records.questions import Question

# How often the waiter reads the owner's settings again: "at most once a minute" (the review
# round of step 2b).
STEP = pick.MINUTE


@dataclass(kw_only=True)
class Watch:
    """A waiter's watch of its card: where it reads, how, and what it last read."""

    home: Path
    environ: Mapping[str, str]
    now: Callable[[], datetime] = clock.now
    idle: Callable[[Mapping[str, str]], timedelta | None] = agterm_idle.idle
    rule: pick.Rule = field(default_factory=pick.Rule)
    read: datetime | None = None
    since: datetime | None = None

    def looked(self, now: datetime) -> pick.Rule:
        """The rule now, read again when a minute passed; a home file that does not read is
        the rule off, which takes nothing."""
        if self.read is not None and now - self.read < STEP:
            return self.rule
        self.read = now
        try:
            self.rule = auto_pick.rule(self.home, self.environ)
        except Refusal:
            self.rule = pick.Rule()
        on = self.rule.minutes is not None
        self.since = (self.since or now) if on else None
        return self.rule

    def due(self, folder: Path, page: str, now: datetime) -> Question | None:
        """The card `page` of the task in `folder` when the rule takes it now, else None."""
        rule = self.looked(now)
        if self.since is None:
            return None
        record = tasks.read(folder.parents[1], folder.name)
        asked = saved.named(record, keys.question_id(page))
        if asked is None:
            return None
        return asked if pick.due(rule, record, asked, self.since, now) else None

    def quiet(self, now: datetime) -> bool:
        """Whether the owner was quiet for the rule's minutes: no message on record, then no
        input in agterm; agterm is asked only after the first holds."""
        heard = auto_pick.last_heard(self.home)
        if not pick.quiet(self.rule, heard, agterm_idle.NEVER, now):
            return False
        idle = None if self.rule.while_active else self.idle(self.environ)
        return pick.quiet(self.rule, heard, idle, now)
