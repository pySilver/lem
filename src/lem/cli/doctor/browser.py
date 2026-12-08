"""The row of a browser for the picture of each pull request's explainer page
(`skills/lem/harness/claude-code/take-screenshot.md`): without one, every proposal stops at the
picture, and this row says why before that.

No browser is required by name, so a developer who has one installs nothing more for Lem: the
row passes with the first it finds, in this order, and names its program, which the picture takes:
Google Chrome, then Chromium, in the Mac's folder of apps; then the newest Chromium that
Playwright keeps in its cache, `~/Library/Caches/ms-playwright` on macOS or the folder that
`PLAYWRIGHT_BROWSERS_PATH` names (playwright.dev/docs/browsers, read 2026-12-08), as
`playwright install chromium` leaves it for the browser level of Lem's own tests. Only with
none does it give the install line, Google Chrome's.

The row reads the programs and the version the one it found prints; it starts no window.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor.row import REQUIRED, Row

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.cli.doctor.look import Look

NAME = "browser"
CHROME = Path("Google Chrome.app") / "Contents" / "MacOS" / "Google Chrome"
CHROMIUM = Path("Chromium.app") / "Contents" / "MacOS" / "Chromium"
# Playwright's cache on macOS, under the home, and the variable that names another.
CACHE = Path("Library") / "Caches" / "ms-playwright"
CACHE_NAMED = "PLAYWRIGHT_BROWSERS_PATH"
# A Chromium of the cache: `chromium-1255/chrome-mac-arm64/Google Chrome for Testing.app/...`
# (Playwright 1.5x, seen on 2026-12-08), `chrome-mac/Chromium.app/...` in older releases.
KEPT = "chromium-"
PROGRAMS = "chrome-mac*/*.app/Contents/MacOS/*"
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


def cache_of(look: Look) -> Path:
    """Playwright's cache of browsers: the absolute folder `PLAYWRIGHT_BROWSERS_PATH` names,
    else its place under the home."""
    named = Path(look.environ.get(CACHE_NAMED, ""))
    return named if named.is_absolute() else look.home / CACHE


def release(folder: Path) -> int:
    """The number of Playwright's Chromium in `folder` (`chromium-1255`), 0 when it has none."""
    number = folder.name.removeprefix(KEPT)
    return int(number) if number.isdigit() else 0


def kept(cache: Path) -> Iterator[Path]:
    """The programs of the Chromiums of the cache `cache`, the newest first."""
    folders = sorted(cache.glob(f"{KEPT}*"), key=release, reverse=True)
    for folder in folders:
        if release(folder):
            yield from sorted(path for path in folder.glob(PROGRAMS) if path.is_file())


def programs(look: Look) -> Iterator[Path]:
    """Each program the picture may take, in the order the row prefers them."""
    for app in (CHROME, CHROMIUM):
        program = look.apps / app
        if program.is_file():
            yield program
    yield from kept(cache_of(look))


def nowhere(look: Look) -> str:
    """Where the row looked and found no browser."""
    chrome, chromium = (look.apps / app for app in (CHROME, CHROMIUM))
    cache = cache_of(look)
    return f"no browser at {chrome}, {chromium} or {cache}"


def browser_row(look: Look) -> Row:
    """The first browser found, by its version and its program, or where none was."""
    program = next(programs(look), None)
    if program is None:
        return msgspec.structs.replace(BROWSER, detail=nowhere(look))
    said = look.first_line((str(program), "--version"))
    detail = f"{said} at {program}" if said else str(program)
    return msgspec.structs.replace(
        BROWSER, found=True, detail=detail, guide=None, cask=None
    )
