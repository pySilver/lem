"""The edit hook and a tester's seat can use the same detached probe. Check the
registration both ways without starting git in a hook. A folder with the right name
alone could be a link to another task or the checkout of a branch."""

import os
import re

from lem.hooks import raw, where


def number(slug: str, name: str) -> int | None:
    """The number in SLUG.probe-N, from 1, for this task alone."""
    found = re.fullmatch(rf"{re.escape(slug)}\.probe-([1-9][0-9]*)", name)
    return None if found is None else int(found[1])


def detached(worktree: str, name: str) -> str | None:
    """The registered probe beside the task's worktree, or None on a bad name or read."""
    parent, _, slug = worktree.rpartition("/")
    if number(slug, name) is None:
        return None
    folder = f"{parent}/{name}"
    if os.path.realpath(folder) != folder:
        return None
    main = where.parent(where.parent(parent))
    try:
        return folder if registered(folder, f"{main}/.git") else None
    except OSError, ValueError:
        return None


def registered(folder: str, common: str) -> bool:
    """The main checkout registers this folder as a worktree with a detached HEAD."""
    entry = f"{folder}/.git"
    git_dir = raw.read_bytes(entry).decode().strip()
    if not git_dir.startswith("gitdir: "):
        return False
    own = where.resolved(folder, git_dir.removeprefix("gitdir: "))
    if where.parent(own) != f"{common}/worktrees":
        return False
    if where.common_dir(entry) != common:
        return False
    back = raw.read_bytes(f"{own}/gitdir").decode().strip()
    head = raw.read_bytes(f"{own}/HEAD").strip()
    return where.resolved(own, back) == entry and bool(
        re.fullmatch(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?", head)
    )
