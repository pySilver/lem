"""The rows of settings an older Lem left: the repository's file that only onboarding imports,
the tables `[ask]` and `[auto_pick]` of the home file, which load and do nothing
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 3), and
`branch.explainer = false`. Each such table in the file is one optional row, a note and never a
failure: it has no effect now, the owner can remove it, and no other setting takes its place.
With neither table in the file, no row. While his local or home file still says
`branch.explainer = false`, a row says that Lem ignores it, since every approval and every pull
request gets its explainer page, and names the line that removes it; with no such line, no row.
"""

from typing import TYPE_CHECKING

from lem.adapters.claude_checkouts import main_checkout
from lem.cli.doctor.row import OPTIONAL, PROJECT, Row
from lem.kernel import paths
from lem.settings import files, places
from lem.settings.load import settings_of

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

NAME = "settings of Lem 0.3"
PARKED = "old settings tables"
# The tables of the home file that load and do nothing; release 0.4.29 or later may drop them
# with their classes (`settings/shared.py:Ask`, `settings/personal.py:AutoPick`).
TABLES = ("ask", "auto_pick")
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
    """One row for each of `TABLES` that the home file holds, with the file; none for a file
    that holds neither, or no file."""
    path = paths.home(look.environ) / places.HOME
    home = places.shown(path, look.environ)
    held = files.read(path, home)
    return tuple(parked_row(table, home) for table in TABLES if table in held)


def parked_row(table: str, home: str) -> Row:
    """The note of the table `table` in the home file `home`."""
    return Row(
        name=f"settings table [{table}]",
        need=OPTIONAL,
        found=False,
        detail=(
            f"[{table}] in {home} has no effect now. The owner can remove it, and no other "
            "setting takes its place."
        ),
        used_for="nothing: Lem loads the table and reads none of its keys",
        without_it=None,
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
