"""Settings for local board views, with whether only the developer's own files make the merge the
owner's. The peer registry reads its own table and reports its refusal on each page that asks it
for peer rows."""

from typing import TYPE_CHECKING

from lem.settings.load import loaded
from lem.settings.reading import Where

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.git import GitFacts
    from lem.settings.load import Loaded


def for_views(
    checkout: Path,
    home: Path,
    environ: Mapping[str, str],
    git: GitFacts | None = None,
) -> Loaded:
    """The local views' settings, with the peer table left to its reader; `git` reads the base's
    committed file, the real git when none is named."""
    where = Where(
        checkout=checkout, home=home, environ=environ, git=git, read_peers=False
    )
    return loaded(where)
