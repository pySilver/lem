"""What a decision's row says (`board_model.importance`, `decision_says` and `chosen_at` on
`main`): why it is important, in full on its row and in a few words on the tab's overview, how
and why it was taken and by whom, each level of the ladder it climbed, and which of its options
it took.

A decision is important when a reason of the newest proposal names it (it makes the pull request
not green), when it went past the personas, when no level of the ladder settled it, or when it
is the owner's help on a breaker.
"""

import re
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.views.criteria import picked
from lem.board.views.criteria.terms import BY_WHOM, LADDER, PAST_PERSONAS, taker
from lem.board.views.words import capital
from lem.model.decisions import answered, experts

if TYPE_CHECKING:
    from lem.records.decisions import Taken
    from lem.records.record import Record

# Who went past the personas, in the few words of the tab's overview.
SHORT_WHOM = MappingProxyType(
    {"experts": "the expert models", "dialectic": "the dialectic"}
)
# The short label before a colon that a lead writes for an option (`B: a line of its own`).
OPTION_LABEL = re.compile(r"^([A-Za-z0-9]{1,3}):\s")


def past_of(taken: Taken) -> str | None:
    """How the decision went past the personas: taken, or answered, by a level above them."""
    if taken.by in PAST_PERSONAS:
        return f"it went past the personas: {taker(taken)} took it"
    said = dict(taken.levels)
    levels_past = [one for one in PAST_PERSONAS if said.get(one, "").strip()]
    if not levels_past:
        return None
    who = BY_WHOM[levels_past[0]]
    return f"it went past the personas: {who} answered it"


def settled_of(taken: Taken) -> str | None:
    """`past_of` in a few words, for the overview of the tab: `the dialectic settled
    it`, and `two experts chose it`, since experts who chose can leave it the owner's."""
    if taken.by == experts.LEVEL:
        return f"{answered.named(taken)} chose it"
    if taken.by in PAST_PERSONAS:
        who = SHORT_WHOM[taken.by]
        return f"{who} settled it"
    said = dict(taken.levels)
    levels_past = [one for one in PAST_PERSONAS if said.get(one, "").strip()]
    if not levels_past:
        return None
    who = SHORT_WHOM[levels_past[0]]
    return f"{who} answered it"


def named_in(record: Record, taken: Taken) -> bool:
    """Whether a reason of the newest proposal names the decision: it makes the pull request
    not green."""
    proposed = record.landing.proposed if record.landing else None
    reasons = proposed.reasons if proposed else ()
    return any(line.startswith(f"decision {taken.id} ") for line in reasons)


def reasons_of(record: Record, taken: Taken) -> tuple[tuple[str, str], ...]:
    """Why the decision is important: each reason in full, as its row says it, and in a few
    words, as the overview of the tab says it; empty when it is not important."""
    named = named_in(record, taken)
    helped = taken.by == "owner" and taken.breaker is not None
    past, settled = past_of(taken), settled_of(taken)
    found = (
        ("it makes the pull request not green", "makes the pull request not green")
        if named
        else None,
        (past, settled) if past and settled else None,
        (
            "no level of the ladder settled it: the agent’s pick stands",
            "no level of the ladder settled it",
        )
        if taken.unsettled
        else None,
        (
            f"it is your help on breaker {taken.breaker}",
            f"your help on breaker {taken.breaker}",
        )
        if helped
        else None,
    )
    return tuple(pair for pair in found if pair)


def importance(record: Record, taken: Taken) -> str | None:
    """Why the decision is important, or None."""
    found = reasons_of(record, taken)
    return ", and ".join(full for full, _ in found) or None


def brief(record: Record, taken: Taken) -> str | None:
    """Why the decision is important in a few words (`makes the pull request not green`), or
    None."""
    found = reasons_of(record, taken)
    return ", and ".join(short for _, short in found) or None


def how_who(taken: Taken) -> tuple[str, str]:
    """How the decision was taken and why, and by whom, in a few words."""
    if taken.by == "owner" and taken.breaker is not None:
        words = f": “{taken.words}”" if taken.words else ""
        how = f"your help on breaker {taken.breaker}{words}, because {taken.why}"
        return how, f"by you, on breaker {taken.breaker}"
    if taken.unsettled:
        how = f"the agent’s pick, which no level of the ladder settled, because {taken.why}"
        return how, "the agent’s pick, which no level settled"
    who = taker(taken)
    chosen = picked.said(taken) if taken.by == experts.LEVEL else ""
    return f"taken by {who}{chosen}, because {taken.why}", f"by {who}"


def levels(taken: Taken) -> tuple[str, ...]:
    """Each level of the ladder the decision climbed, in the ladder's order, then any other."""
    said = dict(taken.levels)
    named = dict(LADDER)
    keys = [key for key in named if key in said]
    keys += [key for key in said if key not in named]
    return tuple(level_line(key, said[key]) for key in keys)


def level_line(key: str, said: str) -> str:
    """One level of the ladder: its name in bold (its key, for a level the ladder does not
    know), and what it said."""
    shown = dict(LADDER).get(key) or capital(key)
    return f"**{shown}:** {said}"


def chosen_at(taken: Taken) -> int:
    """The option the decision took, by its place in its options, or -1: the same text, or
    the same short label before a colon when one option alone has it."""
    if taken.chose in taken.options:
        return taken.options.index(taken.chose)
    wanted = label_of(taken.chose)
    labels = list(map(label_of, taken.options))
    if wanted is None or labels.count(wanted) != 1:
        return -1
    return labels.index(wanted)


def label_of(option: str) -> str | None:
    """The short label before an option's colon, or None."""
    found = OPTION_LABEL.match(option)
    return found[1] if found else None
