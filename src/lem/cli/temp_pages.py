"""Lem's folder of temporary pages under `$TMPDIR`: where `lem board --page` puts the copy of a
page agterm refuses to open where it is, and what `lem uninstall` removes last.

The folder keeps its name, `lem-ask`, from the question pages that once lived there, so a copy
made by the release before is still in the folder that `lem uninstall` removes.
"""

import tempfile
from pathlib import Path

# The folder is the owner's alone: no other account reads a page in it.
PRIVATE_MODE = 0o700


def folder() -> Path:
    """Where Lem's temporary pages live."""
    return Path(tempfile.gettempdir()).resolve() / "lem-ask"
