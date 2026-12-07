"""The developer's two files: `.lem/settings.local.toml`, his for one repository on this
machine, and `settings.toml` of Lem's home folder, his for every repository.

The local file may say no to the naps and nothing else about them: a nap spends this person's
tokens, and only the team's file, which everybody reads in git, turns them on. It may set its own
days for the state folder, lower or higher than the team's: one developer's disk is not
another's (the owner, 2026-11-21).

Both files may say that the developer merges, `branch.land = "owner"`: the owner's words of
2026-12-01, "My colleagues might want to avoid bad merges more than me - and so they might want to
merge themselves by default". The value joins the team's by its own rule (`land.owner_said`).
Both may still say `branch.explainer = false`: every approval and every pull request gets its
explainer page, so the line loads for one release, nothing reads it, and `lem doctor` says that
it is ignored and can be removed (`cli/doctor/old_settings.py`). Nothing else of `[branch]`
stands in them. The team's file does not take `explainer`.
"""

from typing import Annotated, Literal

import msgspec

from lem.settings.places import TEAM
from lem.settings.shared import Ask, Days, Seats
from lem.settings.table import Table

# A count of whole minutes, one at least.
type Minutes = Annotated[int, msgspec.Meta(ge=1)]
# What the developer's own `[branch]` takes, and why: the fix of each refusal of it.
OWN_LAND = (
    'only branch.land = "owner" and branch.explainer = false here: the owner\'s own file can '
    "make the merge his, and cannot give the project's merge to the agent; "
    f"{TEAM.as_posix()} holds the rest of [branch]"
)
OWN_EXPLAINER = (
    "branch.explainer: only false here, and Lem ignores it: every approval and every pull "
    "request gets its explainer page, and the owner can remove the line"
)


class OwnBranch(Table, frozen=True, kw_only=True):
    """`[branch]` of the developer's local or home file: only `land = "owner"` and
    `explainer = false`, which loads for one release and does nothing."""

    land: Annotated[Literal["owner"] | None, msgspec.Meta(description=OWN_LAND)] = None
    explainer: Annotated[
        Literal[False] | None, msgspec.Meta(description=OWN_EXPLAINER)
    ] = None


class LocalNaps(Table, frozen=True, kw_only=True):
    """`[naps]` of the local file: only `on = false`."""

    on: Annotated[
        Literal[False] | None,
        msgspec.Meta(
            description="naps.on: only false here; .lem/settings.toml turns the naps on"
        ),
    ] = None


class LocalState(Table, frozen=True, kw_only=True):
    """`[state]` of the local file: this machine's own days."""

    keep_days: Annotated[
        Days | None,
        msgspec.Meta(description="state.keep_days: a whole number of days, 1 or more"),
    ] = None


class Local(Table, frozen=True, kw_only=True):
    """`.lem/settings.local.toml` whole."""

    seats: Seats = Seats()
    naps: LocalNaps = LocalNaps()
    state: LocalState = LocalState()
    # Its description is the fix of a key `[branch]` does not hold here (`files.keyed`).
    branch: Annotated[OwnBranch, msgspec.Meta(description=OWN_LAND)] = OwnBranch()


class AutoPick(Table, frozen=True, kw_only=True):
    """`[auto_pick]` of the home file: the rule of the pick by time of Lem 0.4.19, which took
    the recommended option of a card that waited for the owner. Its code is gone: a home file
    that holds the table still loads, Lem does not change it, nothing reads it, and `lem doctor`
    names it as a note (`cli/doctor/old_settings.py`). Release 0.4.28 or later may drop the
    class and the table."""

    on: Annotated[bool, msgspec.Meta(description="auto_pick.on: true or false")] = False
    minutes: Annotated[
        Minutes | None,
        msgspec.Meta(
            description="auto_pick.minutes: a whole number of minutes, 1 or more"
        ),
    ] = None
    while_active: Annotated[
        bool, msgspec.Meta(description="auto_pick.while_active: true or false")
    ] = False


class Home(Table, frozen=True, kw_only=True):
    """`settings.toml` of Lem's home folder whole."""

    seats: Seats = Seats()
    # Read by nothing, so that a home file that holds them loads; 0.4.28 or later may drop them.
    ask: Ask = Ask()
    auto_pick: AutoPick = AutoPick()
    # Its description is the fix of a key `[branch]` does not hold here (`files.keyed`).
    branch: Annotated[OwnBranch, msgspec.Meta(description=OWN_LAND)] = OwnBranch()
