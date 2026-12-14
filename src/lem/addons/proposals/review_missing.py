"""A `pending` entry of a review thread that the owner's Inbox refused for one attachment, in either
place (`docs/plans/2026-12-14-scan-review-in-lem-home.md`, decision 9).

A `pending` entry goes again as it was written, under its key, before anything else of its place
(`review_due.due_by`), since the Inbox may have taken a send whose reply was lost. But the Inbox
refuses a send whole when it cannot read one of its attachments (`validation_error:
attachments[N]: ...`, Plannotator 0.29.18, as `addons/inbox/refused.py` reads it; the adapter
keeps the code in the refusal's code, `plannotator-validation_error`, and the words after it in its
why, `plannotator_run.refused`, so both forms are read here), for one the
owner's reset of the scan's folder removed (`rm -r ~/.config/lem/scan`, `docs/scan.md`) or one
that changed while it read it: such an entry would go again refused at every tell and hold every
later review of its place. So it goes again without that file, as `refused.without` does for a
pending ask: its body gives the file's name in place of each link to it and opens with a
`Missing:` line that names it with the Inbox's words, and it takes a new key, which the entry
keeps, since the Inbox refuses another message under a key it gave one. The file leaves the
entry's told files too, so no receipt names a message that did not carry it. Any other refusal
leaves the entry as it was.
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
