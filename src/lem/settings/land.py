"""`branch.land` as the files join it: the one key that does not come from the nearest file that
holds it (`effective.py`), but from any of the three files that says "owner" (`owner_said`).
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Collection, Sequence

    from lem.settings.team import Land

type Tables = dict[str, object]
type Named = tuple[Tables, str]

OWNER: Land = "owner"


def says_owner(tables: Tables) -> bool:
    """Whether one file's tables say `branch.land = "owner"`."""
    branch = tables.get("branch")
    return isinstance(branch, dict) and branch.get("land") == OWNER


def owner_said(files: Sequence[Named]) -> str | None:
    """The name of the nearest file of `files` that says `branch.land = "owner"`, or None: the
    value's `from`, and the value is "owner" whatever a nearer or farther file says.

    This is the one place where the files do not join as "the nearest file wins": the merge is
    the owner's when any of the three files that may hold `branch.land` says so. A colleague's
    wish to merge himself must not lose against the project's "agent", and nobody's own file
    can loosen the project's "owner": the developer's two files may say only "owner"
    (`personal.OwnBranch`)."""
    return next((name for tables, name in files if says_owner(tables)), None)


def own_only(files: Sequence[Named], mine: Collection[str]) -> bool:
    """Whether `branch.land = "owner"` comes from the developer's own files alone, whose names
    are `mine`: one of them says it, and no file of the project does."""
    said = {name for tables, name in files if says_owner(tables)}
    return bool(said) and said <= set(mine)
