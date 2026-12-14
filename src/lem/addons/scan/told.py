"""The one Inbox message of a run of the scan: its told file `scan/told/RUN.md` in Lem's home
folder, written once and never changed after, the message made from that file alone, and its
receipt `scan/told/RUN.json`, written after the Inbox took it (the plan of 2026-12-08, question
9, in the form of `lem proposals tell`).

`RUN` is the run's moment, `20261208T030000Z`, and so are the message's key and thread: a send
again of a file whose receipt was lost is the same message under the same key, and the Inbox
gives back the first one. The file names first each repository the run could not read, or not
whole, with why, also one where it filed no proposal (`not_read.py`); then each repository with
the proposals the run filed there, each with its texts quoted, the reviewer's verdict and, for a
pass, its state in the owner's review, and no finding the run did not file.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import (
    days,
    names,
    review_findings,
    told_plan,
    told_text,
)
from lem.addons.scan import not_read
from lem.kernel import clock, files
from lem.ports.plannotator_inbox import Message
from lem.records.scan_runs import Receipt
from lem.store import places

if TYPE_CHECKING:
    from lem.ports.plannotator_inbox import Sent
    from lem.records.base import Moment
    from lem.records.scan_runs import Run

FOLDER = "told"
# The told file's first part, under its title.
INTRO = (
    "Each repository the scan could not read, with why, and each proposal the scan filed, in "
    "the repository that owns its cause, with the reviewer's verdict and, for a pass, its harm "
    "and its state in the owner's review, or why its repository does not read. The owner keeps "
    "or drops a pass in the scan's one review in the Inbox project of Lem's home folder, not on "
    "this file, and this file goes with that review's message. A finding the scan did not file "
    "is in its report only."
)


def path_of(folder: Path, run: Run) -> Path:
    """The told file of `run` in the scan's folder."""
    return folder / FOLDER / f"{clock.compact(run.at)}.md"


def filed_of(run: Run) -> dict[str, list[str]]:
    """The proposals the run filed, by their checkout, in the order of its findings."""
    found: dict[str, list[str]] = {}
    for finding in run.findings:
        if finding.checkout is not None and finding.proposal is not None:
            found.setdefault(finding.checkout, []).append(finding.proposal)
    return found


def section_of(checkout: str, name: str, unread: str | None = None) -> str:
    """The part of one proposal: its heading, its repository, its texts quoted, and the
    reviewer's verdict, with a pass's harm and its state in the owner's review that the
    repository's `review/findings.json` holds, or its item when that file does not hold it (a
    pass an earlier release wrote); why its checkout does not read, when `unread` says."""
    if unread is not None:
        return f"## {name}\n\nRepository: `{checkout}`; not read: {unread}."
    state = Path(checkout) / places.STATE
    named = names.parsed(name)
    if named is None:
        return f"## {name}\n\nRepository: `{checkout}`"
    record = days.read(days.path_of(state, "scan", named.day), "scan")
    proposal = (
        next((one for one in record.proposals if one.number == named.number), None)
        if record
        else None
    )
    if record is None or proposal is None:
        return f"## {name}\n\nRepository: `{checkout}`; its record does not read."
    parts = (
        f"## {name}",
        f"Repository: `{checkout}`. Area: `{proposal.area}`",
        told_text.quoted(proposal.move),
        told_text.quoted(proposal.body),
        "Source:",
        told_text.quoted(proposal.source),
        "Where it would change:",
        told_text.quoted(proposal.where),
        told_text.verdict_of(
            record,
            named.number,
            told_plan.refuted_paths(state),
            review_findings.read(state),
        ),
    )
    return "\n\n".join(parts)


def text_of(run: Run) -> str:
    """The told file of `run`, each of whose proposals has a verdict or a checkout that does
    not read: first each repository the run could not read, then each proposal."""
    head = (
        f"# The scan's proposals of {clock.minute(run.at)}",
        INTRO,
        *not_read.part_of(run),
    )
    unread = {
        (one.checkout, one.proposal): one.text
        for one in run.verdicts
        if one.verdict == "unread"
    }
    sections = (
        section_of(checkout, name, unread.get((checkout, name)))
        for checkout, listed in filed_of(run).items()
        for name in listed
    )
    return "".join(("\n\n".join((*head, *sections)), "\n"))


def written(folder: Path, run: Run) -> Path:
    """The told file of `run`, written when it is not there; never written again."""
    path = path_of(folder, run)
    if not path.is_file():
        path.parent.mkdir(exist_ok=True)
        files.write_whole(path, text_of(run).encode())
    return path


def message_of(run: Run, path: Path) -> Message:
    """The message of the told file `path` of `run`: one line on what it holds, the file
    attached."""
    count = sum(map(len, filed_of(run).values()))
    proposals = "1 proposal" if count == 1 else f"{count} proposals"
    title = f"The scan of {clock.minute(run.at)}"
    moment = clock.compact(run.at)
    return Message(
        thread=f"proposals-scan-{moment}",
        body=(
            f"{title}, {proposals}, each with the reviewer's verdict and the Backlog item it "
            "became, or why its repository does not read, are in the attached file "
            f"{path.name}. Each is in the repository that owns its cause."
        ),
        subject=f"{title}: {proposals} with the reviewer's verdicts",
        attachments=(str(path),),
        idempotency_key=f"lem-told-scan-{moment}",
    )


def receipt_written(
    run: Run, path: Path, message: Message, sent: Sent, now: Moment
) -> None:
    """Write the receipt of the told file `path` beside it."""
    receipt = Receipt(
        run=run.at,
        path=path.name,
        proposals=tuple(
            f"{checkout}: {name}"
            for checkout, listed in filed_of(run).items()
            for name in listed
        ),
        thread=message.thread,
        idempotency_key=message.idempotency_key or "",
        message_id=sent.message_id,
        thread_id=sent.thread_id,
        url=sent.url,
        at=now,
    )
    formatted = msgspec.json.format(msgspec.json.encode(receipt), indent=2)
    files.write_whole(path.with_suffix(".json"), b"".join((formatted, b"\n")))
