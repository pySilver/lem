"""What holds a landing on record, for `lem land next SLUG --record` (`app/landing/next_record.py`),
with no git and no call to the forge: the hold and whether it waits for the owner's word, the
refusal of the merge of the proposed tip, and whether a word of his is needed now (`wanted`), with
the plain words of the refusal and of what a hold leaves next for the answer's `say`
(`record_said.py`).

A hold waits for the owner's word as the board's rows of what waits for him read it
(`model/owner/held.py`): his own, a breaker's, his park, and a block that waits for no other
task's landing. His stop of the checks holds the task on its tip until his next word
(`fixed.held_on`, `stages/land-repair.md`): it is no repair of the session's.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import fixed
from lem.records.holds import Blocked, BreakerHold, OwnerHold, Parked
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.record_status import Standing
    from lem.records.holds import Hold
    from lem.records.landing.merge import Refused
    from lem.records.record import Record

SHORT = 7
# Who refused a merge, in plain words.
REFUSERS = MappingProxyType({"github": "GitHub", "lem": "Lem"})


def kind_of(hold: Hold | None) -> str | None:
    """The kind of the task's hold, as its record names it."""
    if hold is None:
        return None
    return str(hold.__struct_config__.tag)


def owners(hold: Hold | None) -> bool:
    """Whether the hold waits for the owner's word: his own hold, a breaker's, his park, or a
    block that waits for no other task's landing."""
    if isinstance(hold, Blocked):
        return hold.after is None
    return isinstance(hold, (OwnerHold, BreakerHold, Parked))


def refusal_of(record: Record) -> Refused | None:
    """The refusal of the merge of the proposed tip on record, as `lem waiting` names it; None
    for a refusal of an older tip, or none."""
    landing = record.landing or Landing()
    refused, proposed = landing.refused, landing.proposed
    if refused is None or proposed is None or refused.tip != proposed.tip:
        return None
    return refused


def owned(found: Standing) -> Standing:
    """The answer `found` with whether a word of the owner's is needed now (`wanted`)."""
    return replace(found, owner=wanted(found))


def wanted(found: Standing) -> bool:
    """Whether a word of the owner's is needed now: a hold that waits for his word, his stop of
    the checks that holds the task, or his step, with no job at work."""
    if found.hold_owner:
        return True
    if found.hold is not None or found.job is not None:
        return False
    stopped = found.end is not None and found.end.outcome == fixed.STOP
    return stopped or found.actor == "owner"


def refusal(found: Standing) -> str | None:
    """The refusal of the merge of the proposed tip on record, with its line, in plain words."""
    refused = found.refused
    if refused is None:
        return None
    who, line = REFUSERS[refused.source], refused.line.rstrip(".")
    return f"{who} refused the merge of `{short(refused.tip)}` ({refused.kind}): {line}"


def held(found: Standing) -> str | None:
    """What comes next while the forge's conflict or an end of the checks holds the task, in
    plain words: the conflict's steps, the owner's next word after his stop, or the session's
    repair; None while neither holds it."""
    if found.conflict and found.hold is None:
        return "its session resolves the conflict and brings the change onto the base"
    end = found.end
    if end is None:
        return None
    if end.outcome == fixed.STOP:
        return "the landing waits for the owner's next word"
    return "its session repairs the change" if found.actor == "session" else None


def short(commit: str | None) -> str:
    """The commit's first characters, or `?` when none is on record."""
    return "?" if commit is None else commit[:SHORT]
