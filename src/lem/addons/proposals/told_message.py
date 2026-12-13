"""The Inbox message of one told file (`told_files.py`), made from the file alone, so that a send
again of a file whose receipt was lost is the same message under the same key, and the Inbox
gives back the first one (`plannotator inbox --help`, `idempotency_key`).

Its key is the repository's and the send's, `lem-told-HASH-KIND-DAY-N`; its thread is the send's
own, so one thread holds one told file and the owner's notes on it. A retro's file that carries
lines of builder decisions (`told_files.counted_in`) puts those lines in the message's text, and a
file that names no proposal, only the lines of its runs, says that the record holds no proposal to
tell.
"""

from hashlib import sha256
from typing import TYPE_CHECKING

from lem.addons.proposals import told_files, told_text
from lem.ports.plannotator_inbox import Message

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

# The characters of the checkout's hash in the key: one repository's apart from another's.
NAMED = 12
# The words before the retro's line of builder decisions in a message.
COUNTED = (
    "The retro's count of the decisions that the agents of the build took and the plan did "
    "not, from their reports:"
)


def key_of(checkout: Path, stem: told_files.Stem) -> str:
    """The idempotency key of the send `stem` of the repository `checkout`."""
    named = sha256(str(checkout).encode()).hexdigest()[:NAMED]
    return f"lem-told-{named}-{stem.text}"


def thread_of(stem: told_files.Stem) -> str:
    """The name of the send's thread in the Inbox."""
    return f"proposals-{stem.text}"


def counted_of(text: str) -> str:
    """The part of the message that carries the lines of builder decisions of the told file's
    `text`, each with its run's moment when there are several; empty for a file with none."""
    found = told_files.counted_in(text)
    if not found:
        return ""
    if len(found) == 1:
        lines = found[0][1]
    else:
        lines = "\n\n".join(
            f"The run at {at.isoformat()}: {line}" for at, line in found
        )
    return f"\n\n{COUNTED}\n\n{lines}"


def subject_of(
    stem: told_files.Stem, found: tuple[tuple[dt.datetime, str], ...]
) -> tuple[str, str]:
    """The title of a told file that names no proposal, and the newest of its lines `found` of
    builder decisions by its numbers, or that it holds no proposal when it carries none."""
    if not found:
        return told_text.title_of(stem, told_text.RUNS), "no proposal"
    newest = found[-1][1].removeprefix(told_files.WORDS)
    numbers = newest.partition(" (")[0].strip()
    return told_text.title_of(stem, told_text.COUNTED), numbers


def alone_of(checkout: Path, path: Path, stem: told_files.Stem) -> Message:
    """The message of the told file `path`, the send `stem`, that names no proposal and holds
    the lines of its runs only; its subject gives the newest line's numbers of builder decisions
    when it carries one."""
    text = path.read_text(encoding="utf-8")
    title, numbers = subject_of(stem, told_files.counted_in(text))
    body = (
        f"The {stem.kind} of {stem.day} holds no proposal to tell; the attached file "
        f"{path.name} holds only the lines of its runs.{counted_of(text)}"
    )
    return Message(
        thread=thread_of(stem),
        body=body,
        subject=f"{title}: {numbers}",
        attachments=(str(path),),
        idempotency_key=key_of(checkout, stem),
    )


def message_of(checkout: Path, path: Path, stem: told_files.Stem) -> Message:
    """The message of the told file `path`, the send `stem`: one line on what the file holds,
    and the retro's lines of builder decisions when the file carries them, the file attached."""
    text = path.read_text(encoding="utf-8")
    count = len(told_files.names_in(text))
    if not count:
        return alone_of(checkout, path, stem)
    proposals = "1 proposal" if count == 1 else f"{count} proposals"
    title = told_text.title_of(stem)
    body = (
        f"{title}, {proposals}, each with the judge's verdict and, for a pass, its harm and "
        f"its state in the owner's review, are in the attached file {path.name}. The owner's "
        "note on the lines of a proposal comes back to Lem and shows on that proposal's item on "
        "the board; the next retro reads it. A note starts no task and drops no item."
        f"{counted_of(text)}"
    )
    return Message(
        thread=thread_of(stem),
        body=body,
        subject=f"{title}: {proposals} with the reviewer's verdicts",
        attachments=(str(path),),
        idempotency_key=key_of(checkout, stem),
    )
