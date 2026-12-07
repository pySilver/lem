"""The row of Google Chrome, at the path the picture of a page takes it from
(`skills/lem/harness/claude-code/take-screenshot.md`): the picture of each pull request's
explainer page is taken with it, so without it every proposal stops at the picture, and this row
says why before that.

The row reads the app's program in the Mac's folder of apps and the version it prints; it starts
no window.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor.row import REQUIRED, Row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

NAME = "Google Chrome"
PROGRAM = Path("Google Chrome.app") / "Contents" / "MacOS" / "Google Chrome"
CHROME = Row(
    name=NAME,
    need=REQUIRED,
    found=False,
    detail=None,
    used_for="the picture of each pull request's explainer",
    without_it=(
        "Lem cannot take the picture of a pull request's explainer page, so no proposal "
        "goes: the owner installs Google Chrome into /Applications from its install page"
    ),
    guide="https://www.google.com/chrome/",
    cask="google-chrome",
)


def chrome_row(look: Look) -> Row:
    """Whether Google Chrome's program is in the Mac's folder of apps, and its version."""
    program = look.apps / PROGRAM
    if not program.is_file():
        return msgspec.structs.replace(CHROME, detail=f"no program at {program}")
    said = look.first_line((str(program), "--version"))
    return msgspec.structs.replace(CHROME, found=True, detail=said or str(program))
