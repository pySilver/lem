"""Retry a pending message without an attachment the Inbox refused. Plannotator 0.29.18 refuses the
whole send on `validation_error: attachments[N]`. Read both that form and the adapter's separate
code and reason (`plannotator_run.refused`). A lost file would otherwise hold every later
review.

Replace links with the file's name, open with the refusal's `Missing:` line and drop its told
file so it gets no receipt. Keep a fresh key for the changed message. For any other failure keep
the original message and key: only the reply may be lost.
"""

import re
from pathlib import Path
from secrets import token_hex
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import framed
from lem.addons.proposals.review_carried import link_of

if TYPE_CHECKING:
    from lem.addons.proposals.review_sent import Entry
    from lem.kernel.errors import Refusal

# The Inbox's code of the refusal, and its words on one attachment, after its code or after the
# adapter's words (`<code>: <field>: <words>`).
CODE = "validation_error"
ATTACHED = re.compile(
    r"(?:^|: )attachments\[(?P<index>\d+)\]: (?P<words>.+)$", re.MULTILINE
)


def without(entry: Entry, refusal: Refusal) -> Entry | None:
    """The `pending` entry `entry` again without the attachment that the Inbox's refusal
    `refusal` names, its text with a `Missing:` line, under a new key; None for any other
    refusal."""
    found = ATTACHED.search(refusal.why)
    if CODE not in f"{refusal.code} {refusal.why}":
        return None
    if found is None or entry.body is None:
        return None
    index = int(found["index"])
    if index >= len(entry.attachments):
        return None
    attached = entry.attachments[index]
    return msgspec.structs.replace(
        entry,
        key=f"{entry.key}-{token_hex(6)}",
        body=unlinked(entry.body, attached, found["words"]),
        attachments=entry.attachments[:index] + entry.attachments[index + 1 :],
        told=tuple(one for one in entry.told if one != attached),
    )


def unlinked(body: str, attached: str, words: str) -> str:
    """The text `body` with the file at `attached` named in place of each link to it, after a
    first line that names it as missing, with the Inbox's `words` of its refusal."""
    name = f"`{Path(attached).name}`"
    refused = f"the owner's Inbox refused it: {words}"
    rest = body.replace(link_of(attached), name)
    return "\n\n".join((framed.missing(name, refused), rest))
