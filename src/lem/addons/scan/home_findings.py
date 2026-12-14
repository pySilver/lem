"""The open findings of the scan's review in Lem's home folder: each finding of the kind `scan`
that is open in a checkout of the machine's list, with the list's name of its repository and its
checkout's path, and each checkout of the list that does not read, with why
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 2; decisions 2 and 4).

The findings stay in each repository (`review/findings.json` of its state folder,
`review_findings.open_of`); only their review lives in Lem's home folder. A finding is known by the
pair of its checkout and its proposal's name, since a proposal's name counts from 1 in each
repository (`scan/filing.filed_in`): shop's and blog's "scan of 2026-12-14 #1" are two findings.
Its label, `NAME in REPOSITORY`, names it to the owner, the repository's name being the list's
(`workspaces.named`, unique on the Mac, with no machine's name taken, as the scan's claim names
them).

A checkout reads when its folder and its state folder are there, the test the read of his picks
makes too (`review_writes.reads`), and its day records read, as the scan's own read of the list
refuses them (`reading.outcome_of`): a checkout that does not read gives no finding, so no
question asks a finding whose Keep could not be written now. A `review/findings.json` that does not
read is a fault, as it is for the read of his picks and for `lem scan begin`. It reads and writes
nothing in a checkout.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import review_due, review_findings
from lem.addons.scan import reading
from lem.board import workspaces
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.records.scan_reads import Unread
from lem.store import places

if TYPE_CHECKING:
    from lem.addons.proposals.review_sent import Pair

# Why a checkout of the list gives no finding when its state folder is not there.
NO_STATE = "its state folder is not there"


class Open(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One open finding of the scan: the list's name of its repository, the path of its checkout
    as the list gives it, and the finding as its repository's `review/findings.json` holds it."""

    repository: str
    checkout: str
    finding: review_findings.Finding

    @property
    def label(self) -> str:
        """The finding's name for the owner, `NAME in REPOSITORY`."""
        return label_of(self.finding.name, self.repository)

    @property
    def pair(self) -> Pair:
        """The finding by its checkout and its proposal's name, as the review's questions
        compare it (`review_sent.Asking.pair`)."""
        return self.checkout, self.finding.name

    @property
    def state(self) -> Path:
        """The state folder of its checkout."""
        return Path(self.checkout) / places.STATE


class Found(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The open findings of the scan in the checkouts of the list, in the list's order, and each
    checkout that does not read, with why."""

    findings: tuple[Open, ...]
    unread: tuple[Unread, ...]


def label_of(name: str, repository: str) -> str:
    """The label of the finding of the proposal `name` in the repository named `repository`."""
    return f"{name} in {repository}"


def text_of(one: Open) -> review_due.Text:
    """The open finding `one` with the text of its proposal, from its repository's day record
    of the scan."""
    return review_due.texts_of(one.state, (one.finding,), (reading.KIND,))[0]


def open_in(named: tuple[str, str]) -> tuple[Open, ...] | Unread:
    """The open findings of the scan in the checkout of `named`, its name and path, or why it
    does not read."""
    repository, path = named
    if not Path(path).is_dir():
        return Unread(path=path, why=reading.GONE)
    state = Path(path) / places.STATE
    if not state.is_dir():
        return Unread(path=path, why=NO_STATE)
    try:
        opened = review_findings.open_of(state)
    except Refusal as refusal:
        return Unread(path=path, why=refusal.why)
    return tuple(
        Open(repository=repository, checkout=path, finding=one)
        for one in opened
        if one.kind == reading.KIND
    )


def found_of(home: Path) -> Found:
    """The open findings of the scan in each checkout of the machine's list of Lem's home
    folder `home`, and each checkout that does not read."""
    outcomes = [
        open_in(named) for named in workspaces.named(workspaces.listed(home), "")
    ]
    return Found(
        findings=tuple(
            one for got in outcomes if not isinstance(got, Unread) for one in got
        ),
        unread=tuple(one for one in outcomes if isinstance(one, Unread)),
    )
