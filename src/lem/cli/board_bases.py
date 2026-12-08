"""The board's base addresses for the address of a task's page
(`model/task/explainer_address.py`): its local address and its tailnet address while the door is
open, from `serve.json`, the machine's name, and the workspace's name on the machine's list.

It starts no server and connects to none: with no server that runs, or a workspace the list
lacks, there is no address, and the command says the page's path alone. `lem ask put` and `lem
decisions criterion` name their explainer page with these addresses (`named_of`).
"""

import os
from typing import TYPE_CHECKING

from lem.app.asks import explained
from lem.board import serve_file, thread_address
from lem.kernel import paths
from lem.model.task.explainer_address import Bases
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path


def bases_of(space: places.Workspace) -> Bases | None:
    """The base addresses of the board that shows `space`, or None."""
    home = paths.home(os.environ)
    facts = serve_file.read(home)
    if facts is None:
        return None
    name = thread_address.name_of(home, facts.host, space.checkout)
    if name is None:
        return None
    return Bases(
        local=facts.url, tailnet=facts.tailnet, host=facts.host, workspace=name
    )


def named_of(folder: Path, name: str | None) -> explained.Named:
    """The explainer page `name` that a command names, with the base addresses of its link on
    the board that shows the workspace of `folder`."""
    if name is None:
        return explained.NONE
    return explained.Named(name=name, bases=bases_of(places.workspace(folder)))
