"""The browser that takes the picture of each pull request's explainer page
(`browser_picture.py`), as the row `browser` of `lem doctor` names it.

No browser is required by name, so a developer who has one installs nothing more for Lem: the
first found in this order is taken: Google Chrome, then Chromium, in the Mac's folder of apps
(`/Applications`, or the absolute folder `LEM_APPS` names, as a test's machine of its own does);
then the newest Chromium that Playwright keeps in its cache, `~/Library/Caches/ms-playwright` on
macOS or the folder that `PLAYWRIGHT_BROWSERS_PATH` names (playwright.dev/docs/browsers, read
2026-12-08), as `playwright install chromium` leaves it for the browser level of Lem's own tests.
"""

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

CHROME = Path("Google Chrome.app") / "Contents" / "MacOS" / "Google Chrome"
CHROMIUM = Path("Chromium.app") / "Contents" / "MacOS" / "Chromium"
# The Mac's folder of apps, and the variable that names another, an absolute path.
APPS = Path("/Applications")
APPS_NAMED = "LEM_APPS"
# Playwright's cache on macOS, under the home, and the variable that names another.
CACHE = Path("Library") / "Caches" / "ms-playwright"
CACHE_NAMED = "PLAYWRIGHT_BROWSERS_PATH"
# A Chromium of the cache: `chromium-1255/chrome-mac-arm64/Google Chrome for Testing.app/...`
# (Playwright 1.5x, seen on 2026-12-08), `chrome-mac/Chromium.app/...` in older releases.
KEPT = "chromium-"
PROGRAMS = "chrome-mac*/*.app/Contents/MacOS/*"


def apps_of(environ: Mapping[str, str]) -> Path:
    """The Mac's folder of apps: the absolute folder `LEM_APPS` names, else `/Applications`."""
    named = Path(environ.get(APPS_NAMED, ""))
    return named if named.is_absolute() else APPS


def home_of(environ: Mapping[str, str]) -> Path:
    """The user's home: `HOME`, else the one Python finds."""
    return Path(environ.get("HOME") or str(Path.home()))


def cache_of(home: Path, environ: Mapping[str, str]) -> Path:
    """Playwright's cache of browsers: the absolute folder `PLAYWRIGHT_BROWSERS_PATH` names,
    else its place under `home`."""
    named = Path(environ.get(CACHE_NAMED, ""))
    return named if named.is_absolute() else home / CACHE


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


def programs(apps: Path, home: Path, environ: Mapping[str, str]) -> Iterator[Path]:
    """Each program the picture may take, in the order the row prefers them."""
    for app in (CHROME, CHROMIUM):
        program = apps / app
        if program.is_file():
            yield program
    yield from kept(cache_of(home, environ))


def found(environ: Mapping[str, str]) -> Path | None:
    """The program the picture takes under `environ`, the first of `programs`; None for
    none."""
    return next(programs(apps_of(environ), home_of(environ), environ), None)
