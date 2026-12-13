"""Which told files a tell carries, in three steps that the caller runs inside its send: the plan,
which writes nothing; the write of the plan's new files; then, after the send, the receipt of
each (`told_record.py`). So a told file is written only in the call that sends the message that
carries it (the plan of 2026-12-13, `docs/plans/2026-12-13-periodic-review-one-message.md`,
decision 5). The plan and the write are under one hold of the records' lock
(`reviewer_items.held`), which the caller takes, so no other tell takes a file's name between them.

First each told file with no receipt (`told_sends.waiting_of`), which goes again as it is under
its key. Then each record of `night/` and `retros/`, of any day, whose proposals all have a
verdict and which has a run no told file tells yet (`told_sends.waiting_runs`), an empty run too:
one new file `KIND-DAY-N.md`, `N` after the sends of that record already there, with the
proposals no told file names yet, a line for each such run that proposed nothing, and in a
retro's file the line of builder decisions of each such run (`told_files.line_of`), each under
its own moment (the plan of 2026-12-11, task 2). So two runs of a day before one tell give one
file with the proposals and the lines of both, and a second plan of that day gives no new file.
A record with a proposal that has no verdict yet gives nothing and says which ones wait, so a
night judged a day later is told by the first retro after its verdicts. A record of `scans/` is
not told here: the scan that filed its proposals tells them in its own message, so none reaches
the owner twice.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import (
    days,
    heads,
    item_files,
    names,
    review_findings,
    told_files,
    told_sends,
    told_text,
)
from lem.kernel import files
from lem.records.base import Frozen
from lem.store import reviewer_items

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.addons.proposals.record import DayRecord, Kind, Run


class Held(Frozen, frozen=True, kw_only=True):
    """A record that sends nothing in this run: its name (`night of DAY`), and why."""

    record: str
    why: str


class Made(Frozen, frozen=True, kw_only=True):
    """A new told file of the plan, not written yet: its send, its path and its text."""

    stem: told_files.Stem
    path: Path
    text: str

    @property
    def send(self) -> told_sends.Send:
        """The told send of this file, as `told_sends.sends_of` gives one."""
        return self.stem, self.path


class Plan(Frozen, frozen=True, kw_only=True):
    """What a tell carries: each told file that waits for its receipt, each new one to write,
    and each record that gives nothing with why."""

    waiting: tuple[told_sends.Send, ...]
    made: tuple[Made, ...]
    held: tuple[Held, ...]


type Planned = tuple[tuple[told_sends.Send, ...], tuple[Held, ...]]

# The kinds whose records `lem proposals tell` sends; the scan sends its own.
TOLD: tuple[Kind, ...] = ("night", "retro")


def refuted_paths(state: Path) -> dict[str, str]:
    """The item of each refuted proposal, as a record names an item, by the proposal's name."""
    folder = state / reviewer_items.BACKLOG
    found = heads.refuted_items(item_files.backlog_heads(folder))
    recorded: dict[str, str] = {}
    for name, paths in found.items():
        recorded[name] = item_files.recorded(paths[0].name)
    return recorded


def held_of(record: DayRecord, told: set[int]) -> Held | None:
    """Why the record sends nothing now, a proposal with no verdict yet, or None when it may
    tell its proposals."""
    judged = told.union(one.number for one in record.refuted)
    judged.update(one.number for one in record.passed)
    untold = [one for one in record.proposals if one.number not in judged]
    waiting = [names.name_of(record.kind, record.date, one.number) for one in untold]
    if not waiting:
        return None
    listed = ", ".join(waiting)
    return Held(
        record=f"{record.kind} of {record.date}", why=f"no verdict yet on {listed}"
    )


def run_lines(kind: Kind, run: Run) -> Iterator[str]:
    """The told file's lines of one run not told yet: that it proposed nothing, and a retro
    run's line of builder decisions when its read carries one."""
    if not run.proposals:
        yield told_files.nothing_of(kind, run.at)
    line = told_files.line_of(run.read) if kind == "retro" else None
    if line is not None:
        yield told_files.counted_of(run.at, line)


def lines_of(record: DayRecord, sends: list[told_sends.Send]) -> tuple[str, ...]:
    """The lines of each run of the record that no told file `sends` of it tells yet, in the
    order of the runs."""
    runs = told_sends.waiting_runs(record, sends)
    return tuple(line for run in runs for line in run_lines(record.kind, run))


def counted_of(record: DayRecord, sends: list[told_sends.Send]) -> str | None:
    """The told file's lines of builder decisions of each run of the retro record that no told
    file `sends` of it tells yet, one paragraph each; None for a night, or when no such run
    carries one. `review_due.counts_of` reads it for the count that waits."""
    if record.kind != "retro":
        return None
    runs = told_sends.waiting_runs(record, sends)
    found = ((run.at, told_files.line_of(run.read)) for run in runs)
    counted = [
        told_files.counted_of(at, line) for at, line in found if line is not None
    ]
    return "\n\n".join(counted) or None


class Reads(Frozen, frozen=True, kw_only=True):
    """What the plan of each record reads once for the whole state folder: its told sends, and
    what the verdicts read beside the records."""

    state: Path
    sends: told_sends.Sends
    known: told_text.Known


def made_of(reads: Reads, record: DayRecord) -> Made | Held | None:
    """The new told file of one record, or why it gives nothing yet, or None when all of it
    is told."""
    mine = reads.sends[record.kind, record.date]
    told = told_sends.told_numbers(mine)
    held = held_of(record, told)
    if held is not None:
        return held
    numbers = tuple(one.number for one in record.proposals if one.number not in told)
    lines = lines_of(record, mine)
    if not numbers and not lines:
        return None
    return file_of(reads, record, numbers, lines)


def file_of(
    reads: Reads,
    record: DayRecord,
    numbers: tuple[int, ...],
    lines: tuple[str, ...],
) -> Made:
    """The new told file of the record's proposals `numbers` and run lines `lines`, after the
    sends of the record already there."""
    mine = reads.sends[record.kind, record.date]
    stem = told_sends.next_of(record, mine)
    path = reads.state / told_files.FOLDER / f"{stem.text}.md"
    text = told_text.text_of(stem, record, numbers, lines, reads.known)
    return Made(stem=stem, path=path, text=text)


def plan_of(state: Path, found: review_findings.Findings | None = None) -> Plan:
    """The told files a tell carries, oldest day first, with nothing written: the caller holds
    the records' lock, and `found` is the review's findings as it read them already, else they
    are read here."""
    reads = reads_of(state, found)
    records = days.every(state, TOLD)
    outcomes = [made_of(reads, record) for _, _, record in records]
    return Plan(
        waiting=told_sends.waiting_of(reads.sends),
        made=tuple(one for one in outcomes if isinstance(one, Made)),
        held=tuple(one for one in outcomes if isinstance(one, Held)),
    )


def reads_of(state: Path, found: review_findings.Findings | None) -> Reads:
    """What the plan reads once for the state folder, with the review's findings `found` as
    the caller read them already, else read here."""
    if found is None:
        found = review_findings.read(state)
    known = told_text.Known(refuted=refuted_paths(state), found=found)
    return Reads(state=state, sends=told_sends.sends_of(state), known=known)


def written(plan: Plan) -> tuple[told_sends.Send, ...]:
    """Write each new told file of `plan`, under the hold of the records' lock in which it was
    planned, and give every send it carries: those that wait for their receipt first."""
    for each in plan.made:
        files.write_whole(each.path, each.text.encode())
    return (*plan.waiting, *(made.send for made in plan.made))


def planned(state: Path) -> Planned:
    """The told files to send, those that wait for their receipt first, and each record that
    sends nothing with why; the new files planned and written under one hold of the lock."""
    with reviewer_items.held(state):
        plan = plan_of(state)
        sends = written(plan)
    return sends, plan.held
