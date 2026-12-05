"""A pending send that the owner's Inbox refused for one attachment.

A pending send is retried with its first payload and key (`rules.pending`): the Inbox may have
taken a send whose reply was lost, and only the same body under the same key comes back as that
message instead of a second question. An Inbox that answers with a refusal of one attachment (a
`validation_error` on `attachments[N]`, for a file it cannot read or one that changed while it
read it, Plannotator 0.29.18, `recordInboxAttachments`) took nothing: the message goes again
without that file, with its `Missing:` line and the Inbox's words, under a new key (`without`), so
the question still reaches the owner.
"""

import re
from pathlib import Path
from secrets import token_hex
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import framed

if TYPE_CHECKING:
    from lem.addons.inbox.messages import Payload
    from lem.addons.inbox.records import Entry, Wait

# The Inbox's refusal of one attachment, as its tool words it (`<code>: <field>: <words>`).
REFUSED = re.compile(
    r"^validation_error: attachments\[(?P<index>\d+)\]: (?P<words>.+)$", re.MULTILINE
)
# The file an `Attached:` line names, in backticks at its end (`framed.named`).
NAMED = re.compile(r", `(?P<name>[^`]+)`\.$")


def fresh(wait: Wait) -> str:
    """A new idempotency key of a message of `wait`."""
    return f"lem-{wait.key}-{token_hex(6)}"


def without(entry: Entry, why: str) -> Entry | None:
    """The pending `entry` again without the attachment that the Inbox's refusal `why` names,
    with its `Missing:` line in place of its `Attached:` line, under a new key; None for any
    other refusal, and for a lost reply, whose first payload and key are retried."""
    sent = entry.payload
    found = REFUSED.search(why)
    if sent is None or found is None:
        return None
    index = int(found["index"])
    if index >= len(sent.attachments):
        return None
    key = fresh(entry.wait)
    lighter = msgspec.structs.replace(
        sent,
        body=unattached(sent, index, found["words"]),
        idempotency_key=key,
        attachments=sent.attachments[:index] + sent.attachments[index + 1 :],
    )
    return msgspec.structs.replace(entry, key=key, payload=lighter)


def unattached(sent: Payload, index: int, words: str) -> str:
    """The text of `sent` with the line that names its attachment `index` as missing, with the
    Inbox's `words` of its refusal, or with that line first when no line names it."""
    refused = f"the owner's Inbox refused it: {words}"
    lines = sent.body.split("\n")
    number = named_at(lines, sent.attachments[index])
    if number is None:
        name = Path(sent.attachments[index]).name
        return "\n\n".join((framed.missing(f"`{name}`", refused), sent.body))
    what = lines[number].removeprefix("Attached: ").removesuffix(".")
    lines[number] = framed.missing(what, refused)
    return "\n".join(lines)


def named_at(lines: list[str], attached: str) -> int | None:
    """The number of the line of `lines` that names the file attached at `attached`, if any:
    the line names it by its path in the task's folder (`explainer/TIP/explainer.html`), which
    ends `attached`."""
    found = (
        number
        for number, line in enumerate(lines)
        if line.startswith("Attached: ") and names(line, attached)
    )
    return next(found, None)


def names(line: str, attached: str) -> bool:
    """Whether the `Attached:` line `line` names the file at `attached`."""
    quoted = NAMED.search(line)
    if quoted is None:
        return False
    name = quoted["name"]
    return attached == name or attached.endswith(f"/{name}")
