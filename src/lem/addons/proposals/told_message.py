"""The Inbox message of one told file (`told_files.py`), made from the file alone, so that a send
again of a file whose receipt was lost is the same message under the same key, and the Inbox
gives back the first one (`plannotator inbox --help`, `idempotency_key`).

Its key is the repository's and the send's, `lem-told-HASH-KIND-DAY-N`; its thread is the send's
own, so one thread holds one told file and the owner's notes on it. A retro's file that carries
its line of builder decisions (`told_files.counted_in`) puts that line in the message's text, and
one with that line only says that the retro holds no proposal to tell. A file whose first part
says that the reviewer refuted each proposal (`told_text.REFUTED`) gives a message that promises
no note, since Lem reads no note on it.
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


def body_of(text: str, proposals: str, title: str, name: str) -> str:
    """What the told file `text`, named `name`, holds: its proposals with their verdicts, and
    where the owner's note goes, or that Lem reads none when the reviewer refuted each."""
    if told_text.REFUTED in text.splitlines():
        return (
            f"{title}, {proposals}, each refuted by the reviewer with its reason, are in the "
            f"attached file {name}. A refuted proposal gets no Backlog item, and Lem does not "
            "read a note on this file."
        )
    return (
        f"{title}, {proposals}, each with the reviewer's verdict, are in the attached file "
        f"{name}: a passed proposal with the Backlog item it became, a refuted one with the "
        "reviewer's reason and no item. The owner's note on the lines of a proposal comes back "
        "to Lem: on a passed proposal it shows on its item on the board, and on a refuted one "
        "it is kept with the proposal; the next retro reads both. A note starts no task and "
        "drops no item."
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
    body = body_of(text, proposals, title, path.name)
    return Message(
        thread=thread_of(stem),
        body=body + counted_of(text),
        subject=f"{title}: {proposals} with the reviewer's verdicts",
        attachments=(str(path),),
        idempotency_key=key_of(checkout, stem),
    )
