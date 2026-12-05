"""The Inbox message of one told file (`told_files.py`), made from the file alone, so that a send
again of a file whose receipt was lost is the same message under the same key, and the Inbox
gives back the first one (`plannotator inbox --help`, `idempotency_key`).

Its key is the repository's and the send's, `lem-told-HASH-KIND-DAY-N`; its thread is the send's
own, so one thread holds one told file and the owner's notes on it.
"""

from hashlib import sha256
from typing import TYPE_CHECKING

from lem.addons.proposals import told_files, told_text
from lem.ports.plannotator_inbox import Message

if TYPE_CHECKING:
    from pathlib import Path

# The characters of the checkout's hash in the key: one repository's apart from another's.
NAMED = 12


def key_of(checkout: Path, stem: told_files.Stem) -> str:
    """The idempotency key of the send `stem` of the repository `checkout`."""
    named = sha256(str(checkout).encode()).hexdigest()[:NAMED]
    return f"lem-told-{named}-{stem.text}"


def thread_of(stem: told_files.Stem) -> str:
    """The name of the send's thread in the Inbox."""
    return f"proposals-{stem.text}"


def message_of(checkout: Path, path: Path, stem: told_files.Stem) -> Message:
    """The message of the told file `path`, the send `stem`: one line on what the file holds,
    the file attached."""
    count = len(told_files.names_in(path.read_text(encoding="utf-8")))
    proposals = "1 proposal" if count == 1 else f"{count} proposals"
    title = told_text.title_of(stem)
    body = (
        f"{title}, {proposals}, each with the reviewer's verdict and the Backlog item it "
        f"became, are in the attached file {path.name}. The owner's note on the lines of a "
        "proposal comes back to Lem and shows on that proposal's item on the board; the "
        "next retro reads it. A note starts no task and drops no item."
    )
    return Message(
        thread=thread_of(stem),
        body=body,
        subject=f"{title}: {proposals} with the reviewer's verdicts",
        attachments=(str(path),),
        idempotency_key=key_of(checkout, stem),
    )
