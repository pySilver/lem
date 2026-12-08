"""The cause a finding of the scan names, as `lem scan begin` printed it: one the scan filed whose
item waits, which keeps the finding in the report, or one the reviewer refuted, which the finding
files again only with the new fact its refutation did not know, as `proposals.md`, "It is new",
asks of a refute (the plan of 2026-12-08, decisions 22 to 24).
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.addons.scan.given import FindingGiven
    from lem.records.scan_claim import Claim
    from lem.records.scan_reads import Cause

# Each cause by its checkout and its proposal's name.
type Keyed = dict[tuple[str, str], Cause]


def keyed(causes: tuple[Cause, ...]) -> Keyed:
    """Each cause by its checkout and its proposal's name."""
    return {(one.checkout, one.name): one for one in causes}


def cause_of(claim: Claim, finding: FindingGiven) -> tuple[Cause | None, str | None]:
    """The filed or refuted cause the finding names, and why the finding stays in the report
    for it; None for either when there is none."""
    named = finding.filed
    if named is None:
        return None, None
    key = (named.checkout, named.name)
    waits = keyed(claim.filed).get(key)
    if waits is not None:
        return waits, (
            f"the same cause as {waits.name} in {waits.checkout}, whose item {waits.item_path} "
            "waits"
        )
    cause = keyed(claim.refuted).get(key)
    if cause is None or (finding.new_fact or "").strip():
        return cause, None
    return cause, (
        f"the same cause as {cause.name} in {cause.checkout}, which the reviewer refuted "
        f"({cause.reason}), and no new fact"
    )


def body_of(finding: FindingGiven, cause: Cause | None) -> str:
    """The proposal's body, with the new fact when it names a refuted cause."""
    body = finding.body.strip()
    fact = (finding.new_fact or "").strip()
    if cause is None or cause.reason is None or not fact:
        return body
    return f"{body}\n\nNew since {cause.name} was refuted: {fact}"
