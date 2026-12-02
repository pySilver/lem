"""How a level of the ladder settled a decision, in its line of the pull request
(`main:land.decided`): the personas by their votes, and the experts by their answers on record,
each with the model families that gave them, and whether one lab settled it by `branch.one_lab`."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.decisions import experts

if TYPE_CHECKING:
    from lem.records.decisions import Taken

FAMILIES = MappingProxyType({1: "one model family", 2: "two model families"})
NO_FIT = "no option fit"
ONE_LAB = "; settled by one lab, with no second model family on record"


def kinds(count: int) -> str:
    """`one model family`, `two model families`, or the count in words of its own."""
    return FAMILIES.get(count, "{0} model families").format(count)


def voters(decision: Taken, part: int) -> set[str]:
    """The personas (part 0) or the model families (part 2) of a decision's votes, each
    voter written `PERSONA, FAMILY`."""
    parts = (name.partition(", ")[part] for name, _ in decision.votes)
    return set(filter(None, parts))


def voted(decision: Taken) -> str:
    """How the personas settled a decision: their votes, the personas and the model
    families, all for it."""
    count = len(voters(decision, 2))
    named = f", {kinds(count)}" if count else ""
    personas = len(voters(decision, 0))
    return f": {len(decision.votes)} votes of {personas} personas{named}, all for it"


def families(decision: Taken) -> str:
    """The known model families of the experts' answers, counted and named, and whether an
    answer is of a family nobody knows (`experts.UNKNOWN`), which is never a second one."""
    named = {answer.family for answer in decision.answered}
    known = sorted(named - {experts.UNKNOWN})
    listed = ", ".join(known)
    said = f"{kinds(len(known))} ({listed})" if known else "no known model family"
    return f"{said} and an unknown one" if experts.UNKNOWN in named else said


def agreed(decision: Taken) -> str:
    """The experts' answers on record, all for the option taken: `1 answer of one model family
    (claude), for it`, or `2 answers of ..., all for it`."""
    count = len(decision.answered)
    if count == 1:
        return f"1 answer of {families(decision)}, for it"
    return f"{count} answers of {families(decision)}, all for it"


def answered(decision: Taken, one_lab: experts.OneLab) -> str:
    """How the experts answered a decision: their answers on record and the model families,
    each family with its pick when not all took the option taken, and whether one lab settled
    it where `one_lab` lets it."""
    picks = [answer.pick or NO_FIT for answer in decision.answered]
    if all(pick == decision.chose for pick in picks):
        lab = ONE_LAB if one_lab == "agent" and experts.by_one_lab(decision) else ""
        return f": {agreed(decision)}{lab}"
    each = "; ".join(
        f"{answer.family}: {pick}"
        for answer, pick in zip(decision.answered, picks, strict=True)
    )
    return f": answers of {families(decision)}, {each}"


def said(decision: Taken, one_lab: experts.OneLab) -> str:
    """The votes of the personas, or the answers of the experts on record; nothing for a
    decision of another level."""
    if decision.by == "personas":
        return voted(decision)
    return answered(decision, one_lab) if decision.answered else ""
