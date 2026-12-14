"""The Markdown of one told send (`told_files.py`): a title, then, in a retro's file, the line of
builder decisions of its newest run when no told file carries it yet, then for each proposal its
Lem heading, its area, its move, body, source and place, the reviewer's verdict, and the Backlog
item a passed one became; a refuted proposal gets no item (`planning.py`), and its line says so.
A retro's file with no proposal left to tell holds that line only.

The first part says where the owner's note on a proposal goes when the file holds a passed
proposal, since the look at his notes reads a send whose proposal an undecided item names
(`notes_open.opened`). A file whose proposals were all refuted has no such item, and says that Lem
does not read a note on it.

Each text that a run or the reviewer wrote is quoted, `> ` before each of its lines and a blank
line after it, so that no heading, list or fence of its Markdown is one of the file, and no line
of Lem's runs on into the quote.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.addons.proposals import names, told_files

if TYPE_CHECKING:
    from lem.addons.proposals.record import DayRecord, Kind, Proposal, Refuted

WHOSE: MappingProxyType[Kind, str] = MappingProxyType(
    {"night": "The night's", "retro": "The retro's"}
)
# The first part of a file with proposals, under its title.
HEAD = (
    "Each proposal with the reviewer's verdict: a passed one with the Backlog item it became, a "
    "refuted one with the reviewer's reason and no item. The owner's note on the lines of a "
    "proposal comes back to Lem: on a passed proposal to its item, on a refuted one to the "
    "proposal itself. A note starts no task and drops no item."
)
# The first part of a file whose proposals were all refuted, under its title.
REFUTED = (
    "Each proposal with the reviewer's verdict. The reviewer refuted each one, a refuted "
    "proposal gets no Backlog item, and Lem does not read a note on this file."
)
# The first part of a retro's file with its line of builder decisions only, under its title.
ALONE = (
    "The retro holds no proposal to tell. The line below is its count of the decisions that "
    "the agents of the build took and the plan did not, from their reports."
)


def quoted(text: str) -> str:
    """`text` as a quote: `> ` before each line, `>` alone on an empty one."""
    lines = text.strip().splitlines() or [""]
    return "\n".join(f"> {line}".rstrip() for line in lines)


def title_of(stem: told_files.Stem, *, proposals: bool = True) -> str:
    """The title of the told file: whose proposals, or the retro's count of builder decisions
    for a file with no proposal, their day, and the send after the first."""
    whose = WHOSE[stem.kind]
    what = "proposals" if proposals else "count of builder decisions"
    title = f"{whose} {what} of {stem.day}"
    return title if stem.send == 1 else f"{title}, part {stem.send}"


def refuted_of(name: str, refuted: Refuted, refuted_items: dict[str, str]) -> str:
    """The verdict of the refuted proposal `name`, its reason quoted, and that it has no item;
    the `worth: no` item a release before wrote for it, when one is still there."""
    kept = refuted_items.get(name)
    where = (
        f"`{kept}`, decided against"
        if kept
        else "none, since a refuted proposal gets no Backlog item"
    )
    reason = quoted(refuted.reason)
    return f"Verdict: refuted on {refuted.day}, because:\n\n{reason}\n\nItem: {where}."


def verdict_of(record: DayRecord, number: int, refuted_items: dict[str, str]) -> str:
    """The reviewer's verdict on proposal `number` of `record`, and the item it became, with
    the owner's drop of that item when he dropped it; for a refuted one, that it has no item."""
    refuted = next((one for one in record.refuted if one.number == number), None)
    if refuted is not None:
        name = names.name_of(record.kind, record.date, number)
        return refuted_of(name, refuted, refuted_items)
    passed = next(one for one in record.passed if one.number == number)
    dropped = next((one for one in record.dropped if one.number == number), None)
    drop = f" The owner dropped it on {dropped.day}." if dropped else ""
    return (
        f"Verdict: filed on {passed.day} as an item of `{passed.area}`.\n\n"
        f"Item: `{passed.item_path}`.{drop}"
    )


def section_of(
    record: DayRecord, proposal: Proposal, refuted_items: dict[str, str]
) -> str:
    """The part of one proposal: its heading, its texts quoted, its verdict and its item."""
    name = names.name_of(record.kind, record.date, proposal.number)
    parts = (
        told_files.heading_of(name),
        f"Area: `{proposal.area}`",
        quoted(proposal.move),
        quoted(proposal.body),
        "Source:",
        quoted(proposal.source),
        "Where it would change:",
        quoted(proposal.where),
        verdict_of(record, proposal.number, refuted_items),
    )
    return "\n\n".join(parts)


def intro_of(record: DayRecord, numbers: tuple[int, ...]) -> str:
    """The first part of the told file of the proposals `numbers` of `record`: that it holds
    none, that the reviewer refuted each, or where the owner's note goes."""
    if not numbers:
        return ALONE
    refuted = {one.number for one in record.refuted}
    return REFUTED if refuted.issuperset(numbers) else HEAD


def text_of(
    stem: told_files.Stem,
    record: DayRecord,
    numbers: tuple[int, ...],
    refuted_items: dict[str, str],
    counted: str | None,
) -> str:
    """The told file of the proposals `numbers` of `record`, each of which has a verdict, with
    the line `counted` of builder decisions above them when there is one; `refuted_items` gives
    the path of each refuted proposal's item that a release before wrote, by its name."""
    title = title_of(stem, proposals=bool(numbers))
    intro = intro_of(record, numbers)
    parts = [f"# {title}\n\n{intro}"]
    if counted is not None:
        parts.append(counted)
    shown = (one for one in record.proposals if one.number in numbers)
    parts.extend(section_of(record, one, refuted_items) for one in shown)
    return "".join(("\n\n".join(parts), "\n"))
