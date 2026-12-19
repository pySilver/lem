"""The picture of a page's file, 1440 by 900 at a scale of 2, as the headless browser that
`browser_programs.found` names takes it (`skills/lem/harness/claude-code/take-screenshot.md`).

The browser gets `--use-mock-keychain`, and a profile and a home of macOS (`CFFIXED_USER_HOME`)
in a throwaway folder, so the developer sees no keychain prompt and his own browser's profile and
crash settings, which Chrome keeps under the home, do not change. It starts as the leader of
a process group of its own (`procs.start_group`), and in every end (an exit, a time limit, a
term, an interrupt or a hangup of Lem) the whole group is stopped and waited for before the
folder is removed, so a helper that outlives the leader holds no profile. A signal then ends Lem
as it says (`kernel/stops.py`).
"""

import signal
import tempfile
from pathlib import Path
from typing import IO, TYPE_CHECKING

from lem.adapters import browser_programs
from lem.kernel import procs, stops

if TYPE_CHECKING:
    import subprocess
    from collections.abc import Mapping

# The window and the scale of a picture, as on the pull request: a PNG of 2880 by 1800.
WINDOW = "1440,900"
SCALE = "2"
# The longest the browser takes, in seconds: a guess well above the 1.5 s of one page's file
# on 2026-12-08 and the 3.9 s of the board's page on 2026-11-22 (take-screenshot.md).
LIMIT = 30.0
# The lines of the browser's own words that a failure keeps.
LAST_WORDS = 5
PREFIX = "lem-picture-"
PROFILE = "profile"
# The home that macOS gives the browser, inside the throwaway folder: Google Chrome keeps its
# crash settings under the home, not the profile, and writes them from each profile it starts.
HOME = "home"
HOME_NAMED = "CFFIXED_USER_HOME"
PICTURE = "picture.png"
LOG = "browser.log"


class NoPictureError(Exception):
    """A picture the browser did not make, and why, in words for the owner."""


def argv_of(program: Path, page: Path, folder: Path) -> list[str]:
    """The browser's call for the picture of `page`, its profile and its picture in `folder`."""
    profile = folder / PROFILE
    picture = folder / PICTURE
    return [
        str(program),
        "--headless=new",
        "--use-mock-keychain",
        f"--user-data-dir={profile}",
        "--hide-scrollbars",
        f"--window-size={WINDOW}",
        f"--force-device-scale-factor={SCALE}",
        f"--screenshot={picture}",
        page.resolve().as_uri(),
    ]


def environ_of(environ: Mapping[str, str], folder: Path) -> dict[str, str]:
    """`environ` with the home of macOS's own folders in `folder`, so that no file the browser
    keeps under the home, its crash settings too, is the developer's."""
    home = folder / HOME
    home.mkdir()
    return {**environ, HOME_NAMED: str(home)}


def picture_of(page: Path, environ: Mapping[str, str], limit: float = LIMIT) -> bytes:
    """The bytes of the browser's picture of `page`; `NoPictureError` when no browser is found
    or it makes none. A signal of `stops.STOPS` ends Lem as it says, after the group and the
    folder are gone."""
    program = browser_programs.found(environ)
    if program is None:
        raise NoPictureError(
            "Lem found no browser: no Google Chrome or Chromium in the folder of apps, and "
            "no Chromium in Playwright's cache"
        )
    try:
        return throwaway(program, page, environ, limit)
    except InterruptedError as stop:
        signal.raise_signal(stop.args[0])
        raise


def throwaway(
    program: Path, page: Path, environ: Mapping[str, str], limit: float
) -> bytes:
    """The picture of `page` that `program` takes in a folder of its own, which goes after."""
    with tempfile.TemporaryDirectory(
        prefix=PREFIX, ignore_cleanup_errors=True
    ) as folder:
        return taken(program, page, Path(folder), environ, limit)


def taken(
    program: Path, page: Path, folder: Path, environ: Mapping[str, str], limit: float
) -> bytes:
    """The picture of `page` that `program` writes in `folder`, once no process of its group is
    left; `NoPictureError` for none, with the browser's last words."""
    with stops.trapped() as stop, (folder / LOG).open("wb") as out:
        proc = started(
            argv_of(program, page, folder),
            folder,
            environ_of(environ, folder),
            out,
            stop,
        )
        code = stops.ended(proc, limit, stop)
    why = fault(proc, code, folder, limit)
    if why is not None:
        raise NoPictureError(f"the browser {program} {why}{last_words(folder / LOG)}")
    return (folder / PICTURE).read_bytes()


def fault(
    proc: subprocess.Popen[bytes], code: int | None, folder: Path, limit: float
) -> str | None:
    """Why the browser `proc` that ended with `code` (None at `limit` seconds) left a process of
    its group, or made no picture in `folder`; None when it made one."""
    if procs.group_present(proc):
        return "left a process group that Lem could not stop"
    if code is None:
        return f"did not end within {limit:g} s"
    if code or not (folder / PICTURE).is_file():
        return f"ended with exit {code} and no picture"
    return None


def started(
    argv: list[str],
    folder: Path,
    environ: Mapping[str, str],
    out: IO[bytes],
    stop: stops.Stop,
) -> subprocess.Popen[bytes]:
    """`argv` started in `folder` as the leader of a group of its own, its words to `out`;
    `NoPictureError` when it does not start, or a signal `stop` kept while it tried."""
    try:
        return procs.start_group(argv, folder, environ, out)
    except OSError as error:
        stop.arm()
        raise NoPictureError(f"the browser {argv[0]} did not start: {error}") from error


def last_words(log: Path) -> str:
    """The browser's last lines in `log`, as the end of a sentence; none when it wrote none."""
    lines = [line.strip() for line in log.read_text(errors="replace").splitlines()]
    kept = " | ".join([line for line in lines if line][-LAST_WORDS:])
    return f"; its last words: {kept}" if kept else ""
