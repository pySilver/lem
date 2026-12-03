"""The developer's two files: `.lem/settings.local.toml`, his for one repository on this
machine, and `settings.toml` of Lem's home folder, his for every repository.

The local file may say no to the naps and nothing else about them: a nap spends this person's
tokens, and only the team's file, which everybody reads in git, turns them on. It may set its own
days for the state folder, lower or higher than the team's: one developer's disk is not
another's (the owner, 2026-11-21).

Both files may say that the developer merges, `branch.land = "owner"`, and nothing else of
`[branch]`: the owner's words of 2026-12-01, "My colleagues might want to avoid bad merges more
than me - and so they might want to merge themselves by default". The value joins the team's by
its own rule (`land.owner_said`).
"""

from typing import Annotated, Literal

import msgspec

from lem.settings.checked import wrong
from lem.settings.places import TEAM
from lem.settings.shared import Ask, Days, Seats
from lem.settings.table import Table

# A count of whole minutes, one at least.
type Minutes = Annotated[int, msgspec.Meta(ge=1)]
# What the developer's own `[branch]` takes, and why: the fix of each refusal of it.
OWN_LAND = (
    'only branch.land = "owner" here: the owner\'s own file can make the merge his, and '
    f"cannot give the project's merge to the agent; {TEAM.as_posix()} holds the rest of "
    "[branch]"
)


class OwnBranch(Table, frozen=True, kw_only=True):
    """`[branch]` of the developer's local or home file: only `land = "owner"`."""

    land: Annotated[Literal["owner"] | None, msgspec.Meta(description=OWN_LAND)] = None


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
    """`[auto_pick]` of the home file: whether a task takes the recommended option of a card
    that waits for the owner, after how many minutes with no answer and no message of his, and
    the test switch that lets it take one while he writes elsewhere (his words of 2026-12-01:
    "This also should be settings based as I want to test it"). Off at the start; `on` with no
    `minutes` is refused (`check`): the minutes are his choice."""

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

    def check(self, name: str) -> None:
        """Refuse `on` with no `minutes` in the file `name`: how long a card waits is the
        owner's choice, and Lem has no default for it."""
        if self.on and self.minutes is None:
            raise wrong(
                f"{name}: auto_pick.on = true",
                "names no auto_pick.minutes, and how long a card waits is the owner's choice",
                "write auto_pick.minutes: lem settings set auto_pick.minutes N --home, or "
                "auto_pick.on = false",
            )


class Home(Table, frozen=True, kw_only=True):
    """`settings.toml` of Lem's home folder whole."""

    seats: Seats = Seats()
    ask: Ask = Ask()
    auto_pick: AutoPick = AutoPick()
    # Its description is the fix of a key `[branch]` does not hold here (`files.keyed`).
    branch: Annotated[OwnBranch, msgspec.Meta(description=OWN_LAND)] = OwnBranch()
