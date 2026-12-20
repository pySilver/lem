"""A test that a worker hands back to its session. The session owns the queue. The child
gets a private home and the task's worktree, without the session's login, network or git
writes. On macOS use the system sandbox directly so the test needs no agent installation.
"""

import shutil
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping

ROOT = "LEM_TEST_ROOT"
MAC = "/usr/bin/sandbox-exec"
# The interpreter can live outside the worktree, e.g. in uv's managed Python folder.
PROFILE = r"""
(version 1)
(deny default)
(import "dyld-support.sb")
(allow process-exec process-fork file-map-executable)
(allow signal (target self))
(allow sysctl-read file-read-metadata)
(allow mach-lookup (global-name "com.apple.system.logger"))
(allow file-read*
    (subpath "/System") (subpath "/usr") (subpath "/bin") (subpath "/sbin")
    (subpath "/Library/Developer") (subpath "/opt/homebrew")
    (subpath "/private/etc") (subpath "/private/var/db/timezone")
    (subpath "/dev") (subpath (param "PYTHON"))
    (subpath (param "ROOT")) (subpath (param "TEMP")))
(allow file-write*
    (literal "/dev/null") (subpath (param "ROOT")) (subpath (param "TEMP")))
(deny file-read* file-write*
    (subpath (string-append (param "ROOT") "/.git"))
    (subpath (string-append (param "ROOT") "/.lem/state"))
    (regex #"/\.env($|\.)"))
"""


def command(root: str, scratch: str, argv: list[str]) -> list[str]:
    """Pass the paths as data. The command and its arguments never enter the profile."""
    folder = Path(scratch).resolve()
    python = Path(sys.base_prefix).resolve()
    return [
        MAC,
        "-D",
        f"ROOT={root}",
        "-D",
        f"TEMP={folder}",
        "-D",
        f"PYTHON={python}",
        "-p",
        PROFILE,
        *argv,
    ]


def clean(environ: Mapping[str, str]) -> dict[str, str]:
    """Keep the test tools and locale. Give tools a private home for caches."""
    keep = ("PATH", "LANG", "LC_ALL", "TERM", "TMPDIR", "LEM_TASK", "VIRTUAL_ENV")
    child = {key: entry for key, entry in environ.items() if key in keep}
    scratch = child.get("TMPDIR")
    if scratch:
        child["HOME"] = scratch
    return {**child, "GIT_ALLOW_PROTOCOL": ""}


def require(*, nested: bool) -> None:
    """Refuse a test that cannot get a fresh sandbox."""
    native = sys.platform == "darwin"
    tool = MAC if native else "codex"
    if nested or not shutil.which(tool):
        raise Refusal(
            "worker-sandbox",
            f"the session cannot start {tool} for the worker's test",
            "report the blocked test to the task's session with its command and folder. "
            "If the session has no sandbox, leave the test blocked",
        )
