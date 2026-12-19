"""The row of a browser for the picture of each pull request's explainer page, which Lem takes
itself at `lem land explainer --made` (`adapters/browser_picture.py`): without one, every proposal
stops at the picture, and this row says why before that.

The row passes with the browser that the picture takes, the first that
`adapters/browser_programs.py` finds, and names its program; only with none does it give the
install line, Google Chrome's. The row reads the programs and the version the one it found
prints; it starts no window.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters.browser_programs import CHROME, CHROMIUM, cache_of, programs
from lem.cli.doctor.row import REQUIRED, Row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

NAME = "browser"
BROWSER = Row(
    name=NAME,
    need=REQUIRED,
    found=False,
    detail=None,
    used_for="the picture of each pull request's explainer",
    without_it=(
        "Lem cannot take the picture of a pull request's explainer page, so no proposal "
        "goes: the owner installs Google Chrome into /Applications from its install page, "
        "or Chromium"
    ),
    guide="https://www.google.com/chrome/",
    cask="google-chrome",
)


def nowhere(look: Look) -> str:
    """Where the row looked and found no browser."""
    chrome, chromium = (look.apps / app for app in (CHROME, CHROMIUM))
    cache = cache_of(look.home, look.environ)
    return f"no browser at {chrome}, {chromium} or {cache}"


def browser_row(look: Look) -> Row:
    """The first browser found, by its version and its program, or where none was."""
    program = next(programs(look.apps, look.home, look.environ), None)
    if program is None:
        return msgspec.structs.replace(BROWSER, detail=nowhere(look))
    said = look.first_line((str(program), "--version"))
    detail = f"{said} at {program}" if said else str(program)
    return msgspec.structs.replace(
        BROWSER, found=True, detail=detail, guide=None, cask=None
    )
