"""The reviewer's verdicts on the proposals a run of the scan filed, read in each checkout's
records as `lem proposals list` reads them (`addons/proposals/listing.py`): refuted with its
reason; passed and open, waiting for the owner's pick in the scan's review; passed and kept into
its item, done once that item went; dropped by the owner; or still waiting for a verdict. A pass
an earlier release wrote, which `review/findings.json` does not hold, gives its item as then. A
checkout that cannot be read now gives `unread` with why (the plan of 2026-12-13, decision
11)."""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import listing
from lem.addons.proposals.listed import DroppedOne, PassedOne, RefutedOne
from lem.kernel.errors import Refusal
from lem.records.scan_runs import Verdict
from lem.store import places

if TYPE_CHECKING:
    from lem.addons.proposals.listed import Listed
    from lem.records.scan_runs import Run

type Lists = dict[str, Listed] | str

# The text of a pass by its state in the owner's review: open, closed by the judge as fixed, or
# dropped by his pick while its day record does not say so yet.
OPEN = "open, waiting for the owner's pick in the scan's review"
FIXED = "closed by the reviewer as fixed"
DROPPED = "dropped by the owner in the scan's review"


def lists_of(checkout: str) -> Lists:
    """Each proposal of the checkout by its name, or why the checkout does not read."""
    if not Path(checkout).is_dir():
        return "its folder is gone"
    try:
        read = listing.listed(Path(checkout) / places.STATE)
    except Refusal as refusal:
        return refusal.why
    decided = (*read.refuted, *read.passed, *read.dropped)
    return {one.name: one for one in (*read.undecided, *decided)}


def verdict_of(checkout: str, name: str, lists: Lists) -> Verdict:
    """The verdict on the proposal `name` of `checkout`."""
    if isinstance(lists, str):
        return Verdict(checkout=checkout, proposal=name, verdict="unread", text=lists)
    one = lists.get(name)
    if isinstance(one, RefutedOne):
        return Verdict(
            checkout=checkout, proposal=name, verdict="refuted", text=one.reason
        )
    if isinstance(one, PassedOne):
        return passed_of(checkout, one)
    if isinstance(one, DroppedOne):
        text = f"dropped by the owner: {one.said}"
        return Verdict(checkout=checkout, proposal=name, verdict="dropped", text=text)
    return Verdict(
        checkout=checkout, proposal=name, verdict="waiting", text="no verdict yet"
    )


def passed_of(checkout: str, one: PassedOne) -> Verdict:
    """The verdict on the pass `one` of `checkout`, by its state in the owner's review."""
    match one.review:
        case "open":
            text = OPEN
        case "fixed":
            text = FIXED
        case "dropped":
            return Verdict(
                checkout=checkout, proposal=one.name, verdict="dropped", text=DROPPED
            )
        case _:
            done = "" if one.there else ", which is done"
            text = f"item {one.item_path}{done}"
    return Verdict(checkout=checkout, proposal=one.name, verdict="passed", text=text)


def verdicts_of(run: Run) -> tuple[Verdict, ...]:
    """The verdict on each proposal the run filed, in the order of its findings."""
    filed = [
        (finding.checkout, finding.proposal)
        for finding in run.findings
        if finding.checkout is not None and finding.proposal is not None
    ]
    checkouts = dict.fromkeys(checkout for checkout, _ in filed)
    lists = {checkout: lists_of(checkout) for checkout in checkouts}
    return tuple(
        verdict_of(checkout, name, lists[checkout]) for checkout, name in filed
    )
