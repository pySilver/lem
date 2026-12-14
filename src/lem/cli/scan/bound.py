"""What a verb of `lem scan` starts from, in any folder: Lem's home folder, the agterm session the
command runs in, and the ports of the terminal and of the owner's Inbox, bound with no
workspace. The Inbox files the scan's review, and reads its thread, under Lem's home folder, the
scan's own place: its project in the Inbox is that folder, never a repository of the list
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, criterion 1)."""

import os
from typing import TYPE_CHECKING, cast

import msgspec

from lem.app import wiring
from lem.app.sessions import terminal_only
from lem.cli import place
from lem.kernel import paths
from lem.kernel.envelope import Envelope
from lem.ports.place import Place

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Inbox
    from lem.ports.terminal import Terminal


def home() -> Path:
    """Lem's home folder."""
    return paths.home(os.environ)


def terminal() -> Terminal:
    """The terminal of the command's environment."""
    return terminal_only.terminal_of(place.folder())


def inbox() -> Inbox:
    """The owner's Inbox, its messages filed under Lem's home folder."""
    folder = home()
    where = Place(checkout=folder, home=folder, environ=os.environ)
    return cast("Inbox", wiring.adapter("lem.adapters.plannotator", where))


def enveloped(outcome: msgspec.Struct, say: str) -> Envelope:
    """The envelope of a verb: its outcome, and its line for the owner."""
    encoded = msgspec.json.encode(outcome)
    return Envelope(ok=True, outcome=msgspec.Raw(encoded), say=say)
