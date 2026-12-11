"""The request on the Artifacts page: the owner's words (`ask` of the task's record) whenever
the record has them, then the `## Outcome` part of `task.md` as the Overview takes it
(`panel/told.py`, `outcome`), rendered with the board's renderer, whatever the other headings of
`task.md` are.

A folder with no `task.md` shows the ask and the line `No task.md yet` in the outcome's place (the
landed `suite-task-record` has its ask and no `task.md`, 2026-12-11); a `task.md` with no
`## Outcome`, or one the board has no text of, shows whole (`whole.py`, criterion 5).
"""

import hashlib
from typing import TYPE_CHECKING

from lem.board.inputs.task.artifacts import Request
from lem.board.views.artifacts import addresses, documents, whole
from lem.board.views.artifacts.reads import TASK_DOC
from lem.board.views.panel import told

if TYPE_CHECKING:
    from lem.board.inputs.parts import Document
    from lem.board.views.world import Seen, World

NO_TASK = "No task.md yet"
KEY_LENGTH = 8


def request_of(world: World, seen: Seen) -> Request:
    """The request of the task: its ask, and the outcome of `task.md` or what stands in its
    place."""
    ask = seen.record.task.ask.strip() or None
    if TASK_DOC not in seen.files:
        return Request(ask=ask, missing=NO_TASK)
    text = seen.text(TASK_DOC)
    outcome = "" if text is None else told.outcome(text)
    if not outcome:
        return Request(ask=ask, whole=whole.whole_of(world, seen, TASK_DOC))
    return Request(ask=ask, outcome=rendered(world, seen, outcome))


def rendered(world: World, seen: Seen, outcome: str) -> Document:
    """The outcome rendered, with the task's pictures and its links from the folder's top."""
    slug = seen.record.task.slug
    key = hashlib.sha256(slug.encode()).hexdigest()[:KEY_LENGTH]
    media = addresses.media_href(world, slug)
    forge = documents.forge_of(seen.record)
    return documents.document(f"outcome-{key}", outcome, forge, media=media)
