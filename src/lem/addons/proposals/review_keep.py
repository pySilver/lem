"""The writes of the owner's pick on one question of a repository's review: his Keep writes one
item for that finding alone into the backlog folder of the checkout, `docs/backlog`, and starts no
task, and his Drop writes his no in the day's record, which every judge reads
(`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, task 2; decisions 2, 3 and 14 of
`docs/plans/2026-12-13-periodic-review-one-message.md`). The item is an ordinary item of the
backlog, which the board counts and a task takes by its path, untracked until a commit or a task
takes it (decision 4 of `docs/plans/2026-12-14-backlog-counts-only-its-folder.md`). For one release
the Keep also writes the same bytes into the reviewer's folder, `.lem/state/backlog/NAME`, so that
the release before, which reads a kept item there by its name, still reads the kept cause as there;
this release reads that copy nowhere (decision 5 of that plan, `noted_items.py`).

A pick takes effect only on a finding that is open, and is bound by its `MESSAGE/KEY`. Each write
goes in this order: the finding's state in `review/findings.json`, with the pick that decided it;
then the item of a Keep, by the name of the path its pass names (`item_files.kept_path`), and its
copy, or the drop of a Drop; and last, the caller saves the pick in `review/sent.json`. So a pick
cut off between two writes leaves a finding that is no longer open but names this same pick, and
the next call with that pick writes what is missing (decision 3 of the part). Any other finding
that is not open takes no pick, and the function says why, which the caller saves as the pick not
taken. A Keep never writes over a file that is not its own item, at the item's path or at its
copy's: it says why, with the path, and writes neither.

The caller holds the records' lock, `reviewer_items.held`, and these functions read the records
inside it.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import (
    days,
    drop_records,
    heads,
    item_files,
    item_text,
    names,
)
from lem.addons.proposals import review_findings as findings
from lem.addons.proposals.record import DayRecord, Passed
from lem.addons.proposals.review_findings import Finding
from lem.kernel import files
from lem.records.base import Day, Frozen

if TYPE_CHECKING:
    import datetime as dt

    from lem.addons.proposals.record import Proposal
    from lem.addons.proposals.review_findings import State


class Answer(Frozen, frozen=True, kw_only=True):
    """The owner's answer to one question: the `MESSAGE/KEY` of the question he answered, the
    day of its review, and his note, None when he wrote none."""

    pick: str
    review: Day
    note: str | None = None


class Held(Frozen, frozen=True, kw_only=True):
    """A finding with its pass: the day record's file, the record, its `passed` entry, and the
    finding as `findings.json` holds it."""

    path: Path
    record: DayRecord
    entry: Passed
    finding: Finding

    @property
    def dropped_on(self) -> Day | None:
        """The day the record holds his drop of the pass, None when it holds none."""
        number = self.entry.number
        return next(
            (one.day for one in self.record.dropped if one.number == number), None
        )


def kept(state: Path, name: str, answer: Answer, today: dt.date) -> str | None:
    """The owner's Keep of the finding `name`: its state `kept`, then its item; None when the
    pick took effect, else why it is no write."""
    held = held_of(state, name)
    if isinstance(held, str):
        return held
    why = refused(held, answer.pick, "kept")
    path = item_files.kept_path(held.entry.item_path)
    if why is None:
        why = other_file(state, path, held)
    if why is not None:
        return why
    if held.finding.state == findings.OPEN:
        title = item_text.title_of(proposal_of(held))
        written = findings.kept(
            findings.read(state), name, answer.pick, (path, title), today
        )
        findings.write(state, written)
    if held.dropped_on is None:
        items_written(state, path, kept_text(held, answer, today))
    return None


def items_written(state: Path, path: str, text: str) -> None:
    """Write the item of the finding the owner kept at `path` of the backlog folder, then its
    copy in the reviewer's folder of `state` with the item's bytes, each with its folder; a
    file there already stays as it is."""
    target = item_files.item_file(state, path)
    target.parent.mkdir(parents=True, exist_ok=True)
    files.write_new(target, text.encode())
    copy = item_files.file_of(state, path)
    copy.parent.mkdir(parents=True, exist_ok=True)
    files.write_new(copy, target.read_bytes())


def dropped(state: Path, name: str, answer: Answer, today: dt.date) -> str | None:
    """The owner's Drop of the finding `name`: its state `dropped`, then his no in its day
    record, with his note or the review's day; None when the pick took effect, else why it is
    no write."""
    held = held_of(state, name)
    if isinstance(held, str):
        return held
    why = refused(held, answer.pick, "dropped")
    if why is not None:
        return why
    if held.finding.state == findings.OPEN:
        written = findings.dropped(findings.read(state), name, answer.pick, today)
        findings.write(state, written)
    drop_written(held, answer, today)
    return None


def drop_written(held: Held, answer: Answer, today: dt.date) -> None:
    """Write the drop of the finding's pass in its day record, once, saying his note, or the
    review he dropped it in when he wrote none."""
    said = answer.note or f"the owner dropped it in the review of {answer.review}"
    told = (held.entry.item_path, held.finding.name)
    record = drop_records.with_drop(
        held.record, held.entry.number, told, today, said=said
    )
    if record is not held.record:
        days.write(held.path, record)


def held_of(state: Path, name: str) -> Held | str:
    """The finding `name` with its pass, read now; why not when the review holds no such
    finding, or its day record holds no pass of it."""
    one = findings.read(state).of(name)
    passed = pass_of(state, name)
    if one is None or passed is None:
        return f"the review holds no finding {name}"
    path, record, entry = passed
    return Held(path=path, record=record, entry=entry, finding=one)


def pass_of(state: Path, name: str) -> tuple[Path, DayRecord, Passed] | None:
    """The day record of the proposal `name`, its file, and its `passed` entry; None when the
    name reads as no proposal, or its record holds no pass of it."""
    named = names.parsed(name)
    if named is None:
        return None
    path = days.path_of(state, named.kind, named.day)
    record = days.read(path, named.kind)
    entries = () if record is None else record.passed
    entry = next((one for one in entries if one.number == named.number), None)
    if record is None or entry is None:
        return None
    return path, record, entry


def refused(held: Held, pick: str, word: State) -> str | None:
    """None when the pick `pick` takes effect as `word` on the finding: it is open, or it is
    `word` by this same pick, which was cut off after its first write; else why not."""
    one = held.finding
    dropped_on = held.dropped_on
    if one.state == findings.OPEN and dropped_on is None:
        return None
    if one.state == word and one.pick == pick:
        return None
    if one.pick is not None:
        return f"the finding {one.name} was {one.state} by the pick of {one.pick}"
    if dropped_on is not None:
        return f"the owner dropped the finding {one.name} on {dropped_on}"
    return f"the judge closed the finding {one.name} as {one.state}: {one.reason}"


def other_file(state: Path, path: str, held: Held) -> str | None:
    """Why a Keep writes no item: a file that is not the item of this one finding is at its
    path `path` from the checkout of `state`, or at its copy's; None when no file is at either,
    or the item of this finding is."""
    name = held.finding.name
    others = (
        named for named, target in places_of(state, path) if not own(target, name)
    )
    other = next(others, None)
    if other is None:
        return None
    return f"the file {other} is there and is not the item of {name}"


def places_of(state: Path, path: str) -> tuple[tuple[str, Path], ...]:
    """The item a Keep writes at `path` of the backlog folder, and its copy in the reviewer's
    folder of `state`, each by its path from the checkout and its file."""
    copy = item_files.recorded(Path(path).name)
    return (
        (path, item_files.item_file(state, path)),
        (copy, item_files.file_of(state, path)),
    )


def own(target: Path, name: str) -> bool:
    """Whether no file is at `target`, or the item of the one finding `name` is."""
    there = target.exists() or target.is_symlink()
    return not there or heads.read(target).proposals == (name,)


def proposal_of(held: Held) -> Proposal:
    """The proposal of the finding's pass, as its day record holds it."""
    return held.record.proposals[held.entry.number - 1]


def kept_text(held: Held, answer: Answer, today: dt.date) -> str:
    """The text of the item of the finding the owner kept."""
    one = held.finding
    return item_text.kept_text(
        (one.name, proposal_of(held)),
        (one.harm, one.why),
        (answer.review, answer.note),
        today,
    )
