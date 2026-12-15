"""`review/findings.json` of the state folder: the review's own state of each finding, a proposal
of the night, the retro or the scan that the judge passed (the plan of 2026-12-13,
`docs/plans/2026-12-13-periodic-review-one-message.md`, decisions 1, 4 and 6).

A finding is known by its proposal's name, `KIND of DAY #N` (`names.name_of`). The day record is
the one authority of a pass: this file holds only what the record has no key for, the judge's harm
from 1 to 5, its line of why, the review's state (`open`, `fixed`, `kept` or `dropped`), the day
of each change, the judge's reason for `fixed`, and for `kept` or `dropped` the `MESSAGE/KEY` of the
owner's pick that decided it and, for `kept`, the path and the title of the item his Keep wrote,
which a later line names after the item went; and `again`, the name of the kept finding a pass
came back after once that finding's work landed
(`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, decisions 3 and 5, and task 5). So a
finding is open only when its day record holds its `passed` entry and no `dropped` one, and this
file gives it `open` (`recorded`). A verdict writes this file before the day records, so an entry
with no pass in its record is one whose verdict was cut off: it is read past here, and the next
verdict writes it again. A pass that the release before wrote has no entry, and no review asks
it.

The release before reads this file with the same keys, and finds a kept item by its file name in
`.lem/state/backlog`, where the Keep writes its copy (`review_keep.py`). The structs are not
strict: a key a later release adds is read past (`lem.records.base`). Each write is under the
records' lock, `reviewer_items.held`, which the caller holds.
"""

from typing import TYPE_CHECKING, Annotated, Final, Literal

import msgspec

from lem.addons.proposals import days, names
from lem.kernel import files
from lem.kernel.errors import Fault
from lem.records.base import Day, Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.judgment import PassMade
    from lem.addons.proposals.record import DayRecord, Kind

FOLDER = "review"
RECORD = "findings.json"
# The state of a finding the judge passed, until the owner's pick or the judge's read closes it.
OPEN: Final = "open"
# The state of a finding the owner dropped, by his pick in the review or by `lem proposals drop`.
DROPPED: Final = "dropped"

type State = Literal["open", "fixed", "kept", "dropped"]
# The judge's harm: 5 when a decision of the owner or a record goes wrong, 1 when only a reader of
# the text meets it (`prompts/proposals.md`).
type Harm = Annotated[int, msgspec.Meta(ge=1, le=5)]
# The path of a kept item from the checkout, and its title.
type Written = tuple[str, str]


class Finding(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One finding: its proposal's name, its review state, the judge's harm and line of why,
    the day of each change of its state (`open` the day of its pass), the judge's reason when
    it is `fixed`, the `MESSAGE/KEY` of the owner's pick when it is `kept` or `dropped`, the
    path and the title of the item his Keep wrote, and the kept finding it came back after."""

    name: str
    state: State
    harm: Harm
    why: str
    days: dict[State, Day]
    reason: str | None = None
    pick: str | None = None
    item_path: str | None = msgspec.field(default=None, name="item")
    title: str | None = None
    again: str | None = None

    @property
    def kind(self) -> Kind | None:
        """The kind of the run that proposed it, None for a name that does not read."""
        named = names.parsed(self.name)
        return None if named is None else named.kind

    @property
    def passed_on(self) -> Day:
        """The day the judge passed it."""
        return self.days[OPEN]


class Findings(Frozen, frozen=True, kw_only=True):
    """Every finding of the state folder, in the order the verdicts wrote them."""

    findings: tuple[Finding, ...] = ()

    def of(self, name: str) -> Finding | None:
        """The finding of the proposal `name`, None when it has none."""
        return next((one for one in self.findings if one.name == name), None)


def path_of(state: Path) -> Path:
    """The file of the findings of the state folder `state`."""
    return state / FOLDER / RECORD


def read(state: Path) -> Findings:
    """Every entry of the file as written, none when there is no file; an entry with no pass
    in its record is among them (`recorded` leaves it out)."""
    path = path_of(state)
    try:
        return msgspec.json.decode(path.read_bytes(), type=Findings)
    except FileNotFoundError:
        return Findings()
    except msgspec.DecodeError as error:
        raise Fault(
            f"the record of the review's findings {path} does not read"
        ) from error


def write(state: Path, found: Findings) -> None:
    """Write the file whole, its folder made when it is not there."""
    path = path_of(state)
    path.parent.mkdir(parents=True, exist_ok=True)
    formatted = msgspec.json.format(msgspec.json.encode(found), indent=2)
    files.write_whole(path, b"".join((formatted, b"\n")))


def changed(found: Findings, one: Finding) -> Findings:
    """`found` with `one` in the place of the entry of its name, or added after the others."""
    kept = tuple(entry for entry in found.findings if entry.name != one.name)
    if len(kept) == len(found.findings):
        return Findings(findings=(*kept, one))
    every = (one if entry.name == one.name else entry for entry in found.findings)
    return Findings(findings=tuple(every))


def passed(found: Findings, made: PassMade, day: Day) -> Findings:
    """`found` with the finding of the pass `made` the judge passed on `day`, with its harm,
    its why and the kept finding it came back after, `open`; an entry of that name a cut-off
    verdict left is written again."""
    opened: dict[State, Day] = {OPEN: day}
    one = Finding(
        name=made.proposal,
        state=OPEN,
        harm=made.harm,
        why=made.why,
        days=opened,
        again=made.again,
    )
    return changed(found, one)


def fixed(found: Findings, name: str, reason: str, day: Day) -> Findings:
    """`found` with the open finding `name` closed as `fixed` on `day`, with the judge's
    reason; its harm stays."""
    return closed(found, name, "fixed", day, reason=reason)


def kept(found: Findings, name: str, pick: str, written: Written, day: Day) -> Findings:
    """`found` with the open finding `name` kept on `day` by the owner's pick `pick`, its
    `MESSAGE/KEY`, with the path and the title of the item his Keep writes."""
    path, title = written
    return closed(found, name, "kept", day, pick=pick, item_path=path, title=title)


def dropped(found: Findings, name: str, pick: str, day: Day) -> Findings:
    """`found` with the open finding `name` dropped on `day` by the owner's pick `pick`, its
    `MESSAGE/KEY`."""
    return closed(found, name, DROPPED, day, pick=pick)


def closed(found: Findings, name: str, state: State, day: Day, **keys: str) -> Findings:
    """`found` with the finding `name` in the state `state` from `day`, with the `keys` that
    say why; its harm stays."""
    one = found.of(name)
    if one is None:
        raise Fault(f"the review's findings hold no finding {name} to close")
    shut = msgspec.structs.replace(
        one, state=state, days={**one.days, state: day}, **keys
    )
    return changed(found, shut)


def recorded(state: Path, found: Findings | None = None) -> tuple[Finding, ...]:
    """Each finding of the state folder whose day record holds its `passed` entry, oldest day
    first, as the record makes it: `dropped`, with the day of the drop, when the record holds
    its `dropped` entry. `found` is the file as read already, else it is read here."""
    entries = read(state) if found is None else found
    every = (
        one
        for kind, _, record in days.every(state)
        for one in of_record(kind, record, entries)
    )
    return tuple(every)


def of_record(kind: Kind, record: DayRecord, found: Findings) -> tuple[Finding, ...]:
    """The findings of one day record's passes, each as the record makes it."""
    drops = {entry.number: entry.day for entry in record.dropped}
    listed: list[Finding] = []
    for entry in record.passed:
        one = found.of(names.name_of(kind, record.date, entry.number))
        dropped_on = drops.get(entry.number)
        if one is not None and dropped_on is not None:
            one = msgspec.structs.replace(
                one, state=DROPPED, days={**one.days, DROPPED: dropped_on}
            )
        if one is not None:
            listed.append(one)
    return tuple(listed)


def open_of(state: Path, found: Findings | None = None) -> tuple[Finding, ...]:
    """Each open finding of the state folder: its day record holds its `passed` entry and no
    `dropped` one, and the file gives it `open`."""
    return tuple(one for one in recorded(state, found) if one.state == OPEN)
