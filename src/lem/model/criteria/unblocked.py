"""The criteria's own Markdown as the Inbox and a page draw it, with no line of it read as a block
of the Inbox: only a line whose text after any spaces starts with `:::` changes, by a backslash
before its first colon, since the Inbox opens a block on such a line at any indent, for any name,
and the block would swallow Lem's question when it stands above it, or add a question of its own
when it stands under it; every other line stays as it is, a `- [ ]` line too, which is a choice
only inside a block.

Lem's check of open fences (`model/criteria/inbox_fences.py`) keeps a fence of the criteria from
covering what follows them. The criteria's ask (`lem ask put --criteria`) takes the criteria
through this change, as the copy of the criteria that a message of the release before attached
did.
"""

import re

# A line whose text after any spaces starts with `:::`, which opens a block of the Inbox at any
# indent (Plannotator 0.29.17, `DIRECTIVE_OPEN_RE` of `packages/core/question-block.ts`); its
# trim takes a byte order mark as a space too.
OPENS = re.compile(r"^((?:[^\S\n]|\ufeff)*):::", re.MULTILINE)
# The same line with a backslash before its first colon: Markdown draws `\:::` as `:::`.
UNBLOCKED = r"\1\\:::"


def unblocked(text: str) -> str:
    """`text` with a backslash before the first colon of each line that would open a block of
    the Inbox, at the line's own indent, and every other line as it is, in the same order."""
    return OPENS.sub(UNBLOCKED, text)
