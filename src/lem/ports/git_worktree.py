"""What the `Git` port says of a worktree that git still registers for a task
(`GitBranches.registered`)."""

from lem.records.base import Frozen


class Registered(Frozen, frozen=True, kw_only=True):
    """A worktree git still registers for a task, beside the main checkout: its path as git
    names it, and whether its folder is missing there (deleted by hand, or on a volume that is
    not mounted)."""

    path: str
    missing: bool
