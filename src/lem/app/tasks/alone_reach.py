"""What the owner's word reaches in one workspace: its ports, the session the command runs in,
and the owner's Inbox (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1)."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.asks import inbox as inboxes
from lem.app.sessions import here as heres

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.ports.plannotator import Plannotator


@dataclass(frozen=True, kw_only=True, slots=True)
class Reach:
    """What a word reaches in one workspace: its ports and the session it runs in, and the
    owner's Inbox."""

    here: Here
    inbox: Plannotator


def bound(folder: Path, environ: Mapping[str, str]) -> Reach:
    """What a word reaches in the workspace `folder` is in, each port bound to its adapter."""
    return Reach(here=heres.bound(folder), inbox=inboxes.bound(folder, environ))
