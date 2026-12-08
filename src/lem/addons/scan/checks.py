"""The checks of a run's findings against what `lem scan begin` printed for it, before anything is
written: a session it did not print, a held finding the kept records do not hold, a filed cause
it did not print, and a repository that is neither a checkout it read nor `lem`, are refused
(the plan of 2026-12-08, questions 4 and 5, and decisions 22 to 24).
"""

from typing import TYPE_CHECKING

from lem.addons.scan import causes
from lem.addons.scan.given import LEM
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.addons.scan.given import EndGiven, FindingGiven
    from lem.records.scan_claim import Claim

FIX = "give only what lem scan begin printed for this run"

type Check = Callable[[Claim, FindingGiven], bool]


def written(_claim: Claim, finding: FindingGiven) -> bool:
    """Whether every text of the finding is written, its cause and move in one line each."""
    lines = (finding.cause.strip(), finding.move.strip())
    texts = (*lines, finding.body.strip(), finding.where.strip())
    one_line = not any("\n" in line for line in lines)
    return one_line and all(texts)


def owned(claim: Claim, finding: FindingGiven) -> bool:
    """Whether the finding's repository is a checkout the run read, or Lem."""
    paths = {checkout.path for checkout in claim.checkouts}
    return finding.owner == LEM or finding.owner in paths


def seen(claim: Claim, finding: FindingGiven) -> bool:
    """Whether the finding names a session, and only sessions `begin` printed."""
    pairs = {(one.checkout, one.transcript) for one in finding.sessions}
    printed = {
        (checkout.path, transcript.path)
        for checkout in claim.checkouts
        for transcript in checkout.transcripts
    }
    return bool(pairs) and pairs <= printed


def held(claim: Claim, finding: FindingGiven) -> bool:
    """Whether each held finding it names is one the kept records hold."""
    return set(finding.same_as) <= {one.name for one in claim.held}


def caused(claim: Claim, finding: FindingGiven) -> bool:
    """Whether the cause it names is one `begin` printed."""
    named = finding.filed
    every = causes.keyed((*claim.filed, *claim.refuted))
    return named is None or (named.checkout, named.name) in every


# Each check of a finding, with the code and the words of its refusal.
CHECKS: tuple[tuple[Check, str, str], ...] = (
    (
        written,
        "scan-finding",
        "an empty text, or a cause or a move of more than one line",
    ),
    (owned, "scan-owner", "a repository that is no checkout the run read, nor lem"),
    (seen, "scan-session", "no session, or one that lem scan begin did not print"),
    (held, "scan-held", "a held finding that the kept records do not hold"),
    (caused, "scan-cause", "a cause that lem scan begin did not print"),
)


def checked(claim: Claim, given: EndGiven) -> EndGiven:
    """The run, once each part of it is one `begin` printed."""
    if not given.read.strip():
        raise Refusal(
            "run-read",
            "`read`, what the run read, is empty",
            "say in a line what the run read",
        )
    paths = {checkout.path for checkout in claim.checkouts}
    unknown = [one.checkout for one in given.unread if one.checkout not in paths]
    if unknown:
        raise Refusal(
            "scan-checkout", f"{unknown[0]} is no checkout begin printed", FIX
        )
    for index, finding in enumerate(given.findings, 1):
        finding_checked(claim, index, finding)
    return given


def finding_checked(claim: Claim, index: int, finding: FindingGiven) -> None:
    """Refuse the finding `index` at the first check it fails."""
    for check, code, words in CHECKS:
        if not check(claim, finding):
            raise Refusal(code, f"finding {index} has {words}", FIX)
