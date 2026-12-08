"""The rows of settings an older Lem left: the repository's file that only onboarding imports,
the pick by time, which the owner parked on 2026-12-03, and `branch.explainer = false`. While his
home file still sets `on = true` under `[auto_pick]`, a row says that the pick by time is parked
and that a question waits for his answer; with the table off, or not there, no row. While his
local or home file still says `branch.explainer = false`, a row says that Lem ignores it, since
every approval and every pull request gets its explainer page, and names the line that removes
it; with no such line, no row.
"""

from typing import TYPE_CHECKING

from lem.adapters.claude_checkouts import main_checkout
from lem.cli.doctor.row import OPTIONAL, PROJECT, Row
from lem.kernel import paths
from lem.settings import places
from lem.settings.load import settings_of

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

NAME = "settings of Lem 0.3"
PARKED = "pick by time"
PARKED_LINE = "lem settings set auto_pick.on false --home"
IGNORED = "branch.explainer"


def settings_rows(look: Look) -> tuple[Row, ...]:
    """Name the old file in the checkout that `lem init` writes, without opening it."""
    checkout = main_checkout(look.folder)
    if checkout is None:
        return ()
    old = checkout / places.LEGACY_TEAM
    if not (old.exists() or old.is_symlink()):
        return ()
    return (
        Row(
            name=NAME,
            need=PROJECT,
            found=False,
            detail=f"{old} is here. Lem does not read it as settings.",
            used_for=f"{places.TEAM} holds the team's settings.",
            without_it=(
                f"The owner can run `/lem init` to take its values as defaults in {places.TEAM}. "
                "A value already in that file stays."
            ),
        ),
    )


def parked_rows(look: Look) -> tuple[Row, ...]:
    """The row of a home file that still turns the pick by time on; none for one that does
    not."""
    if not settings_of(None, look.environ).settings.auto_pick.on:
        return ()
    path = paths.home(look.environ) / places.HOME
    home = places.shown(path, look.environ)
    return (
        Row(
            name=PARKED,
            need=OPTIONAL,
            found=False,
            detail=(
                f"auto_pick.on = true in {home}, and the pick by time is parked: Lem takes "
                "no option for the owner, whatever the table says"
            ),
            used_for=(
                "nothing: a question that waits for the owner waits for his answer, and "
                "the table loads for one more release only"
            ),
            without_it=None,
            line=PARKED_LINE,
        ),
    )


def explainer_rows(look: Look) -> tuple[Row, ...]:
    """The row of a local or home file that still says `branch.explainer = false`; none
    without it."""
    checkout = main_checkout(look.folder)
    if checkout is not None and not (checkout / places.TEAM).is_file():
        checkout = None
    loaded = settings_of(checkout, look.environ)
    if loaded.settings.branch.explainer:
        return ()
    source = loaded.sources.get(IGNORED, places.DEFAULT)
    scope = "--local" if source == places.LOCAL.as_posix() else "--home"
    return (
        Row(
            name=IGNORED,
            need=OPTIONAL,
            found=False,
            detail=(
                f"branch.explainer = false in {source}, and Lem ignores it: every approval "
                "and every pull request gets its explainer page"
            ),
            used_for=(
                "nothing: the key loads for one more release only, and the owner can "
                "remove the line"
            ),
            without_it=None,
            line=f"lem settings set {IGNORED} default {scope}",
        ),
    )
