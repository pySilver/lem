"""The day's record of the scan across repositories, `scan/DAY.json` in Lem's home folder, and the
receipt of a run's one Inbox message, `scan/told/RUN.json`.

A day's record holds each run of that day by its moment (UTC): what it read in each checkout,
from its `since` up to its `until`, the run's moment, and whether it read it whole; each
checkout it could not read; each finding, numbered from 1 in the day (`scan DAY #N`), with its
sessions, the checkout it files in or why it files nothing, and its proposal's name once filed;
the moment the run ended, and the reviewer's verdicts that `lem scan tell` read. A new file in a
new folder: no release before reads it.
"""

from typing import Literal

from lem.records.base import Day, Frozen, Moment
from lem.records.scan_claim import Taken
from lem.records.scan_reads import Refuted, Spot, Unread

type Judged = Literal["waiting", "refuted", "passed", "dropped", "unread"]


class Finding(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One finding of a run: its number in the day, its cause, the proposal's area, move,
    body and place, the repository that owns the cause (a checkout's path, or `lem`), its
    sessions, the held findings and the filed or refuted cause it is the same cause as, and
    whether that cause kept it in the report (a filed cause whose item waits, or a refuted one
    with no new fact), the sessions and repositories the code counted, the checkout it files
    in, its proposal's name once filed, why it files nothing, the link of an issue on Lem's
    project, and the refuted cause it named with a new fact."""

    number: int
    cause: str
    area: str
    move: str
    body: str
    where: str
    owner: str
    sessions: tuple[Spot, ...]
    same_as: tuple[str, ...]
    named: str | None
    cause_kept: bool
    counted: int
    repositories: int
    checkout: str | None
    proposal: str | None
    why: str | None
    link: str | None
    refuted: Refuted | None = None


class Read(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What a run read of one checkout: its name and path, from `since` (null: all that its
    state folder keeps) up to `until`, and whether whole, else why not."""

    name: str
    path: str
    since: Moment | None
    until: Moment
    whole: bool
    why: str | None


class Verdict(Frozen, frozen=True, kw_only=True):
    """The reviewer's verdict on one proposal a run filed, as `lem scan tell` read it: the
    checkout, the proposal, and its reason or its item."""

    checkout: str
    proposal: str
    verdict: Judged
    text: str


class Run(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One run: its moment, its session, the dead claim it took over, what it read, each
    checkout, each checkout it did not read, its findings, when it ended, and the verdicts."""

    at: Moment
    session: str
    took_over: Taken | None
    read: str
    checkouts: tuple[Read, ...]
    not_read: tuple[Unread, ...]
    findings: tuple[Finding, ...]
    ended: Moment | None
    verdicts: tuple[Verdict, ...]


class ScanDay(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The record of one day: its runs, in their order."""

    date: Day
    runs: tuple[Run, ...]


class Receipt(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The receipt of a run's one Inbox message, beside its told file: the run, the file, the
    proposals it holds by checkout and name, the thread and the key, and the Inbox's message,
    thread and link, and when it went."""

    run: Moment
    path: str
    proposals: tuple[str, ...]
    thread: str
    idempotency_key: str
    message_id: str
    thread_id: str
    url: str
    at: Moment
