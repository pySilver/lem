"""The rows of settings an older Lem left: the repository's file that only onboarding imports,
the tables `[ask]` and `[auto_pick]` of the home file
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 3), `[handoff]` of the
machine's file (`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, task 2) and `start`
under `[load]` of the machine's file (`docs/plans/2026-12-12-fewer-test-runs-at-once.md`,
task 3), which load and do nothing, and `branch.explainer = false`. Each such table or key, read
in its own file, is one optional row, a note and never a failure: it has no effect now, the owner
can remove it, and no other setting takes its place. With none of them in its file, no row.
While his local or home file still says `branch.explainer = false`, a row says that Lem ignores
it, since every approval and every pull request gets its explainer page, and names the line that
removes it; with no such line, no row.
"""

from typing import TYPE_CHECKING

from lem.adapters.claude_checkouts import main_checkout
from lem.cli.doctor.row import OPTIONAL, PROJECT, Row
from lem.kernel import paths
from lem.settings import files, places
from lem.settings.load import onboarded, settings_of

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

NAME = "settings of Lem 0.3"
PARKED = "old settings tables"
# The tables that load and do nothing, each with the file of Lem's home folder that holds it;
# release 0.4.29 or later may drop them with their classes (`settings/shared.py:Ask`,
# `settings/personal.py:AutoPick`, `settings/machine.py:Handoff`).
TABLES = (
    ("ask", places.HOME),
    ("auto_pick", places.HOME),
    ("handoff", places.MACHINE),
)
IGNORED = "branch.explainer"
# The key of the machine's file that loads and does nothing, which the next release may drop with
# its field (`settings/machine.py:Load.start`).
START = "settings key load.start"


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
    """One row for each of `TABLES` that its file holds, with the file; none for a table its
    file does not hold, or no file."""
    found = (parked_in(look, table, name) for table, name in TABLES)
    return tuple(row for row in found if row is not None)


def parked_in(look: Look, table: str, name: str) -> Row | None:
    """The note of the table `table` when the file `name` of Lem's home folder holds it."""
    path = paths.home(look.environ) / name
    shown = places.shown(path, look.environ)
    return parked_row(table, shown) if table in files.read(path, shown) else None


def parked_row(table: str, shown: str) -> Row:
    """The note of the table `table` in the file `shown`, as a person writes it."""
    return Row(
        name=f"settings table [{table}]",
        need=OPTIONAL,
        found=False,
        detail=(
            f"[{table}] in {shown} has no effect now. The owner can remove it, and no other "
            "setting takes its place."
        ),
        used_for="nothing: Lem loads the table and reads none of its keys",
        without_it=None,
    )


def start_rows(look: Look) -> tuple[Row, ...]:
    """The note of `start` under `[load]` when the machine's file holds it; none without it."""
    path = paths.home(look.environ) / places.MACHINE
    shown = places.shown(path, look.environ)
    load = files.read(path, shown).get("load")
    if not isinstance(load, dict) or "start" not in load:
        return ()
    return (
        Row(
            name=START,
            need=OPTIONAL,
            found=False,
            detail=(
                f"start under [load] in {shown} has no effect now: a test run waits for a "
                "place and its turn, never for the load. The owner can remove the line, and "
                "no other setting takes its place."
            ),
            used_for="nothing: Lem loads the key and reads it nowhere",
            without_it=None,
        ),
    )


def explainer_rows(look: Look) -> tuple[Row, ...]:
    """The row of a local or home file that still says `branch.explainer = false`; none
    without it."""
    checkout = main_checkout(look.folder)
    if checkout is not None and not onboarded(checkout):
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
