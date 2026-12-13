"""Each verdict read against its record, and each open finding the judge found fixed read against
the review's findings: what `lem proposals verdict` checks in full before it writes anything."""

from typing import TYPE_CHECKING, Literal

from lem.addons.proposals import names, review_findings, verdicts
from lem.addons.proposals.record import Proposal
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

type Word = Literal["refuted", "passed"]


class Judged(Frozen, frozen=True, kw_only=True):
    """One verdict, checked: the proposal's name and place, refuted or passed, the reason or
    the area, the proposal, and a pass's harm and line of why (0 and empty for a refute)."""

    name: str
    named: names.Named
    word: Word
    said: str
    proposal: Proposal
    harm: int = 0
    why: str = ""


def judged_all(
    state: Path, given: verdicts.VerdictsGiven
) -> tuple[tuple[Judged, ...], verdicts.Records]:
    """Every verdict checked against its record, and the records read; refused at the first
    verdict that does not hold, and for no verdict at all."""
    if not given.verdicts:
        raise Refusal(
            "verdict-none",
            "`verdicts` is empty: a verdict file judges one proposal at least",
            f"give {verdicts.FORM}",
        )
    records: verdicts.Records = {}
    seen: set[names.Named] = set()
    every = tuple(
        judged_one(state, verdict, seen, records) for verdict in given.verdicts
    )
    return every, records


def judged_one(
    state: Path,
    verdict: verdicts.VerdictGiven,
    seen: set[names.Named],
    records: verdicts.Records,
) -> Judged:
    """One verdict checked against its record."""
    word, said = verdicts.call_of(verdict)
    harm, why = verdicts.weighed(verdict, word)
    named = verdicts.named_of(verdict, seen)
    return Judged(
        name=names.name_of(named.kind, named.day, named.number),
        named=named,
        word="refuted" if word == "refuted" else "passed",
        said=said.strip(),
        proposal=verdicts.proposal_of(named, verdicts.record_of(state, named, records)),
        harm=harm,
        why=why,
    )


def closed_all(
    state: Path, given: verdicts.VerdictsGiven, found: review_findings.Findings
) -> tuple[tuple[str, str], ...]:
    """Each finding of `fixed` with its reason, by its name; refused for a name given twice,
    an empty reason, or a finding that is not open."""
    open_names = {one.name for one in review_findings.open_of(state, found)}
    seen: set[names.Named] = set()
    return tuple(closed_one(one, seen, open_names) for one in given.fixed)


def closed_one(
    one: verdicts.FixedGiven, seen: set[names.Named], open_names: set[str]
) -> tuple[str, str]:
    """One finding of `fixed`, checked: its name and its reason."""
    named = verdicts.named_of(one, seen)
    name = names.name_of(named.kind, named.day, named.number)
    reason = one.reason.strip()
    if name not in open_names or not reason:
        raise Refusal(
            "verdict-fixed",
            f"`fixed` names {name}, which is no open finding, or gives it no reason",
            "name in `fixed` only a pass whose review the list gives as open, each with its "
            "reason",
        )
    return name, reason
