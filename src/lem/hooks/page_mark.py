"""The small file of a page that waits for the owner at the Mac, under the agterm id of the
session it is shown over (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The waiting
mark"): `lem ask page` writes it when the page opens and removes it when the page ends, and the
Stop hook reads it with the standard library alone.

It holds the process id of the page's program: Plannotator's for an annotate page, and for a
talk's page, which is the task's Inbox thread and has no program of its own, the `lem ask page`
that shows it. While that process runs, the session waits for the owner; a file whose process is
gone (a `lem ask page` that was killed) marks nothing.
"""

import json
import os
import re
from pathlib import Path

# The folder of the files in the system's temporary folder, which `lem ask page` and the hooks of
# one user share.
FOLDER = "lem-page"
# An agterm session's id, as one name of a file: agterm prints a UUID in capitals.
SESSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}")


def path(temporary: str, session: str) -> Path | None:
    """The file of the page shown over the session `session`; None for an id that is no
    name of a file."""
    if not SESSION.fullmatch(session):
        return None
    return Path(temporary).resolve() / FOLDER / f"{session.upper()}.json"


def write(marker: Path, pid: int, page: str) -> None:
    """Write the file `marker` of the page `page` (`ASK/N`), whose program is the process
    `pid`."""
    marker.parent.mkdir(parents=True, exist_ok=True)
    said = json.dumps({"pid": pid, "page": page})
    written = marker.with_suffix(".tmp")
    written.write_text(said, encoding="utf-8")
    written.replace(marker)


def remove(marker: Path) -> None:
    """Remove the file `marker`, when it is there, and its folder once it holds no other
    page's file, so no folder of Lem's stays behind in the temporary folder."""
    marker.unlink(missing_ok=True)
    try:
        marker.parent.rmdir()
    except OSError:
        return


def pid_of(marker: Path) -> int | None:
    """The process id the file `marker` holds, or None when it holds none."""
    try:
        said = json.loads(marker.read_text(encoding="utf-8"))
    except OSError, ValueError:
        return None
    pid = said.get("pid") if isinstance(said, dict) else None
    return pid if isinstance(pid, int) and pid > 0 else None


def running(marker: Path) -> bool:
    """Whether the file `marker` is there and the page's process still runs."""
    pid = pid_of(marker)
    return pid is not None and alive(pid)


def alive(pid: int) -> bool:
    """Whether the process `pid` still runs."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True
