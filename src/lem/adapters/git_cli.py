"""The `Git` port's first adapter: real `git`, one process for each call (the design's part 4).

The port's parts are classes of seven methods or fewer (`git_cli_facts.py`,
`git_cli_changes.py`, `git_cli_removed.py`, `git_cli_refs.py`, `git_cli_acts.py`,
`git_cli_resolve.py`), joined here as the port joins them; how git runs, a stopped rebase and
the names of files are modules of their own. The step `land-base` built it; its acts on real
git (a push, a delete, a fast-forward, a reset) are checked in `tests/contract/test_git_acts.py`.
"""

from typing import TYPE_CHECKING

from lem.adapters.git_cli_acts import Branches, Rewrite
from lem.adapters.git_cli_changes import Changes
from lem.adapters.git_cli_facts import History, Places
from lem.adapters.git_cli_refs import Refs
from lem.adapters.git_cli_removed import Removals
from lem.adapters.git_cli_resolve import Resolve

if TYPE_CHECKING:
    from lem.ports.place import Place


class Checkouts(Places, Refs):
    """The facts of the checkouts, and of their refs."""


class Ranges(Changes, Removals):
    """The facts of paths and of a range's commits, and the lines a range removes."""


class Facts(History, Checkouts, Ranges):
    """Every fact."""


class Acts(Rewrite, Branches, Resolve):
    """Every act, and the fact of a stopped rebase that its go-on reads."""


class GitCli(Facts, Acts):
    """The whole port."""


def bind(place: Place) -> GitCli:
    """The adapter for `place`: git with the environment the command started with."""
    return GitCli(environ=place.environ)
