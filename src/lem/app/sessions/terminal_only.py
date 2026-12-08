"""The terminal port alone, bound with no workspace: for a command that runs in any folder, one in
no repository too, as the scan's verbs and the close of a scheduled job's session do."""

import os
from typing import TYPE_CHECKING, cast

from lem.app import wiring
from lem.kernel import paths
from lem.ports.place import Place

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.terminal import Terminal

ADAPTER = "lem.adapters.terminal_agterm"


def terminal_of(folder: Path) -> Terminal:
    """The terminal of the command's environment, for a command that runs in `folder`."""
    home = paths.home(os.environ)
    place = Place(checkout=folder, home=home, environ=os.environ)
    return cast("Terminal", wiring.adapter(ADAPTER, place))
