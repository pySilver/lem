"""The facts of each install of Lem on this Mac that the update takes (`model/update/news.py`,
`Installs`), read for the board's look and notice and for `lem update`.

Today it reads the app alone, the release that runs (`kernel.release.running`). The plan's task 2
(`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`) adds each install of
the plugin: Claude Code's in each scope, from the list of the profile's folder, and Codex's, from
what Codex lists, with its half-done update as an install behind with no release.
"""

from typing import TYPE_CHECKING

from lem.kernel import release
from lem.model.update.news import Installs

if TYPE_CHECKING:
    from collections.abc import Mapping


def read(environ: Mapping[str, str]) -> Installs:
    """The installs of Lem of the Mac of `environ` that the update takes."""
    return Installs(app=release.running())
