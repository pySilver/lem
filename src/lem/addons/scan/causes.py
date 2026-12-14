"""The cause a finding of the scan names, as `lem scan begin` printed it: one the scan filed, open
and waiting for the owner's pick in the scan's review or kept with an item that waits, which keeps
the finding in the report, or one the reviewer refuted, which the finding files again only with
the new fact its refutation did not know, as `proposals.md`, "It is new", asks of a refute (the
plan of 2026-12-08, decisions 22 to 24; the plan of 2026-12-13, decision 11).

A finding names its cause and its new fact itself, or takes them from a held finding it names
that named a refuted cause with a new fact: the session that shows the cause again need not
state the fact again.
"""

from typing import TYPE_CHECKING

from lem.records.base import Frozen
from lem.records.scan_reads import Cause, Refuted

if TYPE_CHECKING:
    from lem.addons.scan.given import CauseGiven, FindingGiven
    from lem.records.scan_claim import Claim

# A cause by its checkout and its proposal's name, and each cause so.
type Key = tuple[str, str]
type Keyed = dict[Key, Cause]


class Named(Frozen, frozen=True, kw_only=True):
    """What the cause a finding names makes of it: the cause, why the finding stays in the
    report for it, the proposal's body, and the refuted cause it names with a new fact."""

    cause: Cause | None = None
    kept: str | None = None
    body: str
    refuted: Refuted | None = None


def keyed(causes: tuple[Cause, ...]) -> Keyed:
    """Each cause by its checkout and its proposal's name."""
    return {(one.checkout, one.name): one for one in causes}


def key_of(cause: CauseGiven | Refuted) -> Key:
    """The cause's checkout and its proposal's name."""
    return cause.checkout, cause.name


def given_of(claim: Claim, finding: FindingGiven) -> tuple[Key | None, str]:
    """The cause the finding names, by its checkout and its proposal's name, and its new fact:
    its own, else those of the first held finding it names that named a refuted cause with a
    new fact; None and an empty fact for none."""
    held = tuple(
        one.refuted
        for one in claim.held
        if one.name in finding.same_as and one.refuted is not None
    )
    own = None if finding.filed is None else key_of(finding.filed)
    key = own or next((key_of(one) for one in held), None)
    facts = (one.fact for one in held if key_of(one) == key)
    return key, (finding.new_fact or "").strip() or next(facts, "")


def cause_of(
    claim: Claim, key: Key | None, fact: str
) -> tuple[Cause | None, str | None]:
    """The filed or refuted cause at `key`, and why the finding stays in the report for it;
    None for either when there is none."""
    if key is None:
        return None, None
    waits = keyed(claim.filed).get(key)
    if waits is not None:
        return waits, filed_why(waits)
    cause = keyed(claim.refuted).get(key)
    if cause is None or fact:
        return cause, None
    return cause, (
        f"the same cause as {cause.name} in {cause.checkout}, which the reviewer refuted "
        f"({cause.reason}), and no new fact"
    )


def filed_why(cause: Cause) -> str:
    """Why a finding stays in the report for the filed cause `cause`: it is open and waits for
    the owner's pick, which gives it no item yet, or its item waits."""
    same = f"the same cause as {cause.name} in {cause.checkout}"
    if cause.item_path is None:
        return f"{same}, open and waiting for the owner's pick in the scan's review"
    return f"{same}, whose item {cause.item_path} waits"


def named_of(claim: Claim, finding: FindingGiven) -> Named:
    """The cause the finding names, why it keeps the finding in the report, and the body, with
    the new fact when the cause is a refuted one."""
    key, fact = given_of(claim, finding)
    cause, kept = cause_of(claim, key, fact)
    body = finding.body.strip()
    if cause is None or cause.reason is None or not fact:
        return Named(cause=cause, kept=kept, body=body)
    return Named(
        cause=cause,
        kept=kept,
        body=f"{body}\n\nNew since {cause.name} was refuted: {fact}",
        refuted=Refuted(checkout=cause.checkout, name=cause.name, fact=fact),
    )
