"""What the board's app serves with, beside the server's facts: Lem's home folder, the server's
environment, the address of the main listener, the door when it is open, the stop, and what lives
as long as the server, the counts of the workspaces."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.board.counts import Counts

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from starlette.applications import Starlette

    from lem.board.door import Door

# What the app's state holds of it, which the routes read.
type Bind = Callable[[Starlette], None]
SHARED = ("home", "environ", "stop", "counts")


@dataclass(kw_only=True)
class Serving:
    """What the app serves with; `stop` ends the server after the answer that calls it."""

    home: Path
    environ: Mapping[str, str]
    listen: str
    stop: Callable[[], None]
    door: Door | None = None
    counts: Counts = field(default_factory=Counts)
