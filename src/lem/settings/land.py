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
    """The nearest file that says `branch.land = "owner"`, or None. Any such file wins so a
    colleague can keep his own merges and nobody can loosen the team's rule. The developer's two
    files may say only "owner" (`personal.OwnBranch`).
    """
    return next((name for tables, name in files if says_owner(tables)), None)


def own_only(files: Sequence[Named], mine: Collection[str]) -> bool:
    """Whether `branch.land = "owner"` comes from the developer's own files alone, whose names
    are `mine`: one of them says it, and no file of the project does."""
    said = {name for tables, name in files if says_owner(tables)}
    return bool(said) and said <= set(mine)
