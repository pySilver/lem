"""The report of a day's scans for the owner, `scan/DAY.md` in Lem's home folder, written again
whole from the day's record (`scan/DAY.json`) at each write of it, each run under its own time.

Its first lines say what a proposal is, which files a run writes on this Mac, what the scan's
one review in the Inbox project of Lem's home folder carries to the owner, and what an issue link
sends to GitHub (the plan of 2026-12-08, question 12; the plan of 2026-12-14, the scan's review in
Lem's home folder). Each run says what it read, each checkout it did not read,
and each finding with its repositories, its sessions, and whether it was filed and as which
proposal, or why not; after `lem scan tell`, the reviewer's verdicts.
"""

from typing import TYPE_CHECKING

from lem.addons.scan import history
from lem.kernel import clock

if TYPE_CHECKING:
    import datetime as dt

    from lem.records.scan_runs import Finding, Read, Run, ScanDay

HEAD = (
    "A proposal is one entry of `.lem/state/scans/DAY.json` in the repository that owns its "
    "cause, a folder that git ignores, on this Mac only. A run of the scan writes this report "
    "and the record beside it in Lem's home folder, its told files in `told/` there, and one "
    "such entry for each proposal it files. The scan's open findings are asked in one review "
    "in the Inbox project of Lem's home folder, the thread `proposals-scan-review`, with at "
    "most 5 questions, each a Keep or a Drop of one finding; a run's told file, with its filed "
    "proposals, their verdicts and the path of each repository the scan could not read with "
    "why, goes with that review's message, and no run has a message of its own. No other "
    "finding leaves this Mac. An issue link sends its finding's text to GitHub in its address "
    "when the owner opens it."
)


def read_line(part: Read) -> str:
    """What the run read of one checkout."""
    since = clock.minute(part.since) if part.since else "the oldest session kept"
    until = clock.minute(part.until)
    whole = "whole" if part.whole else f"not whole: {part.why}"
    return f"- {part.name} (`{part.path}`), from {since} to {until}, {whole}"


def outcome_of(finding: Finding) -> str:
    """Whether the finding was filed, and as which proposal, or why not."""
    if finding.proposal is not None:
        return f"Filed as {finding.proposal} in `{finding.checkout}`."
    if finding.why is None:
        return f"To be filed in `{finding.checkout}`."
    link = f" Issue link: {finding.link}" if finding.link else ""
    return f"Not filed: {finding.why}.{link}"


def finding_part(day: dt.date, finding: Finding) -> str:
    """The part of one finding: its name and cause, its repositories and sessions, and what
    became of it."""
    sessions = (
        f"- `{spot.checkout}`, task {spot.task}: `{spot.transcript}`"
        for spot in finding.sessions
    )
    named = ", ".join(finding.same_as)
    same = f" The same cause as {named}." if named else ""
    name = history.name_of(day, finding.number)
    counted = f"{finding.counted} sessions in {finding.repositories} repositories."
    return "\n\n".join(
        (
            f"### {name}: {finding.cause}",
            f"{counted}{same}",
            "\n".join(sessions),
            outcome_of(finding),
        )
    )


def head_of(run: Run) -> str:
    """The first line of a run: its session, its end, the scan it took over, what it read."""
    ended = clock.minute(run.ended) if run.ended else "not yet"
    took = run.took_over
    taken = ""
    if took is not None:
        since = clock.minute(took.at)
        taken = f" It took over the scan of {since} of the session {took.session}."
    return f"In the session {run.session}; ended: {ended}.{taken} It read: {run.read}"


def run_part(day: dt.date, run: Run) -> str:
    """The part of one run, under its time."""
    reads = "\n".join(map(read_line, run.checkouts)) or "No checkout read."
    unread = (f"Not read: `{one.path}`, {one.why}." for one in run.not_read)
    found = [finding_part(day, finding) for finding in run.findings] or ["No finding."]
    return "\n\n".join(
        (
            f"## The run of {clock.minute(run.at)}",
            head_of(run),
            reads,
            *unread,
            *found,
            *verdicts_of(run),
        )
    )


def verdicts_of(run: Run) -> tuple[str, ...]:
    """The reviewer's verdicts of a run, none before `lem scan tell` read them."""
    lines = (
        f"- {one.proposal} in `{one.checkout}`: {one.verdict}, {one.text}"
        for one in run.verdicts
    )
    return ("\n".join(("Verdicts:", *lines)),) if run.verdicts else ()


def text_of(record: ScanDay) -> str:
    """The report of the day's record."""
    runs = (run_part(record.date, run) for run in record.runs)
    day = record.date.isoformat()
    title = f"# The scans of {day}"
    return "".join(("\n\n".join((title, HEAD, *runs)), "\n"))
