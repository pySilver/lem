"""What the card's own waiter keeps between its polls for a pick by time (`by_time.py`): Lem's
home folder, the environment that reaches agterm, its clock and its read of agterm's input, the
owner's rule as it last read it (at most once a minute: one snapshot for each poll), and the
time his settings file was last written, from which a card's minutes count when it was asked
before (`auto_pick.written`). That moment is the file's, not the waiter's: a card whose session
waits again and again matures all the same, and a rule switched on over cards that wait takes
none for its minutes. An edit of any key of the file starts every interval again: the safe side.

His activity is read only when a card is due: the stamp of his last message, agterm's input, and
the stamp again, last. A card is due as a card past his yes (`pick.due`) or as the criteria page
before it (`pick_criteria.due`, whose read must have read `criteria.md` as it is).
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.app.asking import agterm_idle, keys, saved
from lem.app.criteria import by_time as criteria_by_time
from lem.app.owner import auto_pick
from lem.kernel import clock, errors, logs, paths
from lem.model.owner import pick
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from datetime import datetime, timedelta
    from pathlib import Path

    from lem.records.questions import Question

# How often the waiter reads the owner's settings again: "at most once a minute", and how often it
# reads the record once its card can be due: "at most once every 15 seconds" (the review rounds
# of step 2b).
STEP = pick.MINUTE
CHECK = pick.MINUTE / 4


@dataclass(frozen=True, kw_only=True)
class Due:
    """A card the rule takes now, and whether it is the criteria page, which a pick approves
    without the owner, rather than a card past his yes, whose recommended option it takes."""

    asked: Question
    criteria: bool = False


@dataclass(frozen=True, kw_only=True)
class Claim:
    """What Lem's claim of a card's page gave: whether Lem's value is the card's outcome, and
    the id of another page that took it instead, as agterm answers the session's slot and not
    a page."""

    taken: bool
    foreign: str | None = None


@dataclass(kw_only=True)
class Watch:
    """A waiter's watch of its card: where it reads, how, the agterm session it runs in, what it
    last read, and the moment before which it reads nothing of the card (`next`)."""

    home: Path
    environ: Mapping[str, str]
    session: str | None = None
    now: Callable[[], datetime] = clock.now
    idle: Callable[[Mapping[str, str]], timedelta | None] = agterm_idle.idle
    rule: pick.Rule = field(default_factory=pick.Rule)
    read: datetime | None = None
    written: datetime | None = None
    next: datetime | None = None
    notices: list[str] = field(default_factory=list)

    def looked(self, now: datetime) -> pick.Rule:
        """The rule now, read again when a minute passed; a home file that does not read is
        the rule off, which takes nothing. A new rule makes the card's next look now."""
        if self.read is not None and now - self.read < STEP:
            return self.rule
        self.read = now
        try:
            found = auto_pick.rule(self.home, self.environ)
        except errors.Refusal:
            found = pick.Rule()
        written = auto_pick.written(self.home)
        if found != self.rule or written != self.written:
            self.next = None
        self.rule = found
        self.written = written
        return found

    def due(self, folder: Path, page: str, now: datetime) -> Due | None:
        """The card `page` of the task in `folder` when the rule takes it now, else None. The
        record is read only from the moment the card can first be due, then at most once every
        CHECK; a card that is not the task's newest is no longer this waiter's to take."""
        rule = self.looked(now)
        early = self.next is not None and now < self.next
        if self.written is None or rule.minutes is None or early:
            return None
        record = tasks.read(folder.parents[1], folder.name)
        asked = saved.named(record, keys.question_id(page))
        if asked is None or newest(record.task.questions) != asked.id:
            self.next = now + CHECK
            return None
        ready = max(asked.asked, self.written) + rule.minutes * pick.MINUTE
        self.next = max(ready, now + CHECK)
        if pick.due(rule, record, asked, self.written, now):
            return Due(asked=asked)
        if criteria_by_time.due(folder, record, asked, (rule, self.written, now)):
            return Due(asked=asked, criteria=True)
        return None

    def claimed(self, now: datetime, page: str, claim: Callable[[], Claim]) -> bool:
        """Whether the owner was quiet and Lem's claim of the page `page` took it; a claim that
        went to another page is said (`misrouted`)."""
        if not self.quiet(now):
            return False
        found = claim()
        if found.foreign is not None:
            self.misrouted(page, found.foreign)
        return found.taken

    def misrouted(self, page: str, foreign: str) -> None:
        """Say that Lem's value went to the page `foreign` and not to the card `page`: in the
        waiter's result and in one line of `lem.log`. No pick is written."""
        said = (
            f"Lem's claim of card {page} answered the page {foreign} that took the session's "
            f"slot: no pick was written, and the question of {foreign} must be asked again"
        )
        self.notices.append(said)
        logs.noted(self.home, f"lem ask: {said}")

    def quiet(self, now: datetime) -> bool:
        """Whether the owner was quiet for the rule's minutes: a first look at the stamp of
        his message, then agterm's input, then the stamp again, last, so that a prompt he sent
        during the scan stops the pick."""
        if self.rule.while_active:
            return True
        if not pick.quiet(
            self.rule, auto_pick.last_heard(self.home), agterm_idle.NEVER, now
        ):
            return False
        idle = self.idle(self.environ)
        return pick.quiet(self.rule, auto_pick.last_heard(self.home), idle, now)


def newest(questions: tuple[Question, ...]) -> str | None:
    """The id of the newest card of the task's questions."""
    cards = [one for one in questions if one.topic == "card"]
    return max(cards, key=lambda one: one.asked).id if cards else None


def watching(environ: Mapping[str, str], session: str) -> Watch:
    """The watch of a waiter in the agterm session `session`, whose process has `environ`,
    with Lem's home folder it names."""
    return Watch(home=paths.home(environ), environ=environ, session=session)
