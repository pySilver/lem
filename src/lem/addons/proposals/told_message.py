"""The Inbox message of one told file (`told_files.py`), made from the file alone, so that a send
again of a file whose receipt was lost is the same message under the same key, and the Inbox
gives back the first one (`plannotator inbox --help`, `idempotency_key`).

Its key is the repository's and the send's, `lem-told-HASH-KIND-DAY-N`; its thread is the send's
own, so one thread holds one told file and the owner's notes on it. A retro's file that carries
its line of builder decisions (`told_files.counted_in`) puts that line in the message's text, and
one with that line only says that the retro holds no proposal to tell.
"""

from hashlib import sha256
from typing import TYPE_CHECKING

from lem.addons.proposals import told_files, told_text
from lem.ports.plannotator_inbox import Message

if TYPE_CHECKING:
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
    """The part of the message that carries the line of builder decisions of the told file's
    `text`; empty for a file with no such line."""
    found = told_files.counted_in(text)
    if not found:
        return ""
    line = found[-1][1]
    return f"\n\n{COUNTED}\n\n{line}"


def alone_of(checkout: Path, path: Path, stem: told_files.Stem) -> Message:
    """The message of the retro's told file `path`, the send `stem`, that holds its line of
    builder decisions only; its subject gives the line's numbers."""
    text = path.read_text(encoding="utf-8")
    line = told_files.counted_in(text)[-1][1]
    numbers = line.removeprefix(told_files.WORDS).partition(" (")[0].strip()
    title = told_text.title_of(stem, proposals=False)
    body = (
        f"The retro of {stem.day} holds no proposal to tell; the attached file {path.name} "
        f"holds only its count.{counted_of(text)}"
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
    and the retro's line of builder decisions when the file carries it, the file attached."""
    text = path.read_text(encoding="utf-8")
    count = len(told_files.names_in(text))
    if not count and told_files.counted_in(text):
        return alone_of(checkout, path, stem)
    proposals = "1 proposal" if count == 1 else f"{count} proposals"
    title = told_text.title_of(stem)
    body = (
        f"{title}, {proposals}, each with the reviewer's verdict and the Backlog item it "
        f"became, are in the attached file {path.name}. The owner's note on the lines of a "
        "proposal comes back to Lem and shows on that proposal's item on the board; the "
        f"next retro reads it. A note starts no task and drops no item.{counted_of(text)}"
    )
    return Message(
        thread=thread_of(stem),
        body=body,
        subject=f"{title}: {proposals} with the reviewer's verdicts",
        attachments=(str(path),),
        idempotency_key=key_of(checkout, stem),
    )
