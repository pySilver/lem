"""`lem proposals tell`: the night's and the retro's proposals, with the reviewer's verdicts, to
the owner's Inbox, one message for each told file with the file attached (the plan of
2026-12-05, task 5; criterion 7), and the retro's line of builder decisions, also from a retro
with no proposal (the plan of 2026-12-11, task 2). A scan's proposals go in the scan's own
message.

The retro's session runs it after its reviewer (`stages/learn.md`, "retro"). It takes no day:
`told_plan.py` says which files go. Each send's receipt is `told/KIND-DAY-N.json` beside its
file, written after the send (`told_record.py`). A send the Inbox refused writes no receipt, and
the next run sends the same file again under the same key; the others of the run go all the
same, and the run is refused at its end with each one that did not go. With no Inbox that runs,
it is refused before it writes anything.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import told_files, told_message, told_plan, told_record
from lem.app.asks import inbox as inboxes
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.told_sends import Send
    from lem.ports.plannotator import Inbox
    from lem.ports.plannotator_messages import Messages
    from lem.records.base import Moment


class SentOne(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One told file the Inbox took: the file, its proposals, the thread's link, and whether
    the Inbox gave back a message it took before."""

    path: str = msgspec.field(name="file")
    proposals: tuple[str, ...]
    url: str
    replayed: bool


class Telling(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What a run told: each file sent, and each record that sent nothing with why."""

    sent: tuple[SentOne, ...]
    held: tuple[told_plan.Held, ...]


def sent_one(inbox: Messages, checkout: Path, send: Send, now: Moment) -> SentOne:
    """Send the told file of `send`, then write its receipt beside it."""
    stem, path = send
    message = told_message.message_of(checkout, path, stem)
    sent = inbox.send(message)
    told_record.write(send, message, sent, now)
    return SentOne(
        path=str(path),
        proposals=told_files.names_in(path.read_text(encoding="utf-8")),
        url=sent.url,
        replayed=sent.replayed,
    )


def sent_all(
    inbox: Messages, checkout: Path, sends: tuple[Send, ...], now: Moment
) -> tuple[list[SentOne], list[str]]:
    """Send each told file of `sends`: those the Inbox took, and each one it did not, with
    why."""
    done: list[SentOne] = []
    failed: list[str] = []
    for send in sends:
        try:
            done.append(sent_one(inbox, checkout, send, now))
        except Refusal as refusal:
            failed.append(f"{send[1].name} ({refusal.why})")
    return done, failed


def unsent(telling: Telling, failed: list[str]) -> Refusal:
    """The refusal of a run with a send the Inbox did not take, with what did go."""
    went = ", ".join(one.url for one in telling.sent) or "none"
    missed = "; ".join(failed)
    return Refusal(
        "told-unsent",
        f"the owner's Inbox did not take {missed}; sent: {went}",
        "each told file that did not go stays with no receipt, and the next lem proposals "
        "tell sends it again as it is, under the same key; run lem doctor for the Inbox",
    )


def told(inbox: Inbox, checkout: Path, state: Path, now: Moment) -> Telling:
    """Send each told file that `told_plan` gives, and say each record that sends nothing;
    refused before any write when the Inbox does not run, and at the end when a send did not
    go."""
    inboxes.running(inbox)
    sends, held = told_plan.planned(state)
    done, failed = sent_all(inbox, checkout, sends, now)
    telling = Telling(sent=tuple(done), held=held)
    if failed:
        raise unsent(telling, failed)
    return telling
