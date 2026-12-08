"""What `lem decisions breaker` prints when it blocks the task in the breaker's place: the block,
`blocked: true`, and its one line with the fix (`model/task/stop_pages.py`)."""

from typing import TypeIs

import msgspec

from lem.kernel.envelope import Envelope
from lem.model.task import stop_pages
from lem.records.holds import Blocked


class Held(msgspec.Struct, frozen=True, kw_only=True):
    """A stop whose page cannot be made: the task, and the block in its place."""

    slug: str
    blocked: bool
    hold: Blocked


def blocked(made: object) -> TypeIs[Blocked]:
    """Whether the command made the block in the stop's place."""
    return isinstance(made, Blocked)


def envelope(slug: str, hold: Blocked) -> Envelope:
    """The block `hold` of the task `slug`, printed with its one line."""
    held = Held(slug=slug, blocked=True, hold=hold)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(held)),
        say=stop_pages.said(slug, hold),
    )
