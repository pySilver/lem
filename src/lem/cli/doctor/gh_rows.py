"""The row of the GitHub CLI: found or not, signed in or not, and not older than the first release
with `gh pr comment --attach`, which puts the picture of each pull request's explainer page on it
(`adapters/forge_gh_comments.py`): an older gh fails here, not at each proposal, and so does a gh
that is not signed in, not at the first push.
"""

import re
from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor import tool_words
from lem.cli.doctor.tools import tool_row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Row

# The release in what `gh --version` prints first: `gh version 2.101.0 (2026-09-15)`.
GH_VERSION = re.compile(r"\bversion (\d+)\.(\d+)\.(\d+)\b")


def gh_release(said: str | None) -> tuple[int, int, int] | None:
    """The release `gh --version` names in `said`, or None when it names none."""
    found = GH_VERSION.search(said or "")
    if found is None:
        return None
    major, minor, patch = found.groups()
    return int(major), int(minor), int(patch)


def gh_dated(row: Row) -> Row:
    """`row` of a gh found, failed when its release is older than the first with
    `gh pr comment --attach`, or names none."""
    release = gh_release(row.detail)
    if release is not None and release >= tool_words.GH_OLDEST:
        return row
    oldest = tool_words.GH_OLDEST_TEXT
    if release is None:
        said = f"names no release Lem reads; it needs {oldest} or newer"
    else:
        said = f"older than {oldest}"
    detail = f"{row.detail}: {said}, the first gh with `gh pr comment --attach`"
    return msgspec.structs.replace(
        row, found=False, detail=detail, without_it=tool_words.GH_TOO_OLD
    )


def gh_signed_out(row: Row) -> Row:
    """`row` of a gh that holds no login, failed with `gh auth login` as its fix and no
    Homebrew line, since that gh is installed; a gh too old keeps its own fix."""
    detail = f"{row.detail}; not signed in: `{tool_words.GH_LOGIN}` signs it in"
    if not row.found:
        return msgspec.structs.replace(row, signed_in=False, detail=detail)
    return msgspec.structs.replace(
        row,
        found=False,
        signed_in=False,
        detail=detail,
        without_it=tool_words.GH_SIGNED_OUT,
        line=tool_words.GH_LOGIN,
        formula=None,
    )


def gh_row(look: Look) -> Row:
    """The GitHub CLI, whether it is signed in, and whether its release has
    `gh pr comment --attach`. Required, since every task lands through a GitHub pull request
    with the picture of its explainer page. A gh that holds no token, which `gh auth token`
    reads with no network, or a release too old, fails the row."""
    row = tool_row(look, tool_words.GH)
    path = look.which(tool_words.GH.program)
    if path is None:
        return msgspec.structs.replace(row, signed_in=False)
    row = gh_dated(row)
    if look.succeeds((str(path), "auth", "status")):
        return msgspec.structs.replace(row, signed_in=True)
    if look.succeeds((str(path), "auth", "token")):
        detail = f"{row.detail}; {tool_words.GH_UNCONFIRMED}"
        return msgspec.structs.replace(row, signed_in=False, detail=detail)
    return gh_signed_out(row)
