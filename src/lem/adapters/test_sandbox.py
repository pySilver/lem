"""A test that a worker hands back to its session. The session owns the queue. The child
gets a private home and the task's worktree, without the session's login, network or git
writes. On macOS use the system sandbox directly so the test needs no agent installation.
"""

import itertools
import os
import re
import shutil
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping

ROOT = "LEM_WORKER_TREE"
COMMON = "LEM_WORKER_GIT"
MAC = "/usr/bin/sandbox-exec"
# The folder of one installed version of a tool, which a folder on PATH is or is inside: with
# its `bin`, or with its commands at its top, as some mise tools have them. The tool manager's
# configuration, caches and other installed versions stay outside the grant. fnm's folder is
# under `~/Library/Application Support` on macOS and `~/.local/share` elsewhere.
INSTALLS = (
    ".nvm/versions/node/*",
    ".pyenv/versions/*",
    ".rbenv/versions/*",
    ".rustup/toolchains/*",
    "mise/installs/*/*",
    "uv/python/*",
    "fnm/node-versions/*/installation",
    ".volta/tools/image/*/*",
)
# The interpreter can live outside the worktree, e.g. in uv's managed Python folder.
PROFILE = r"""
(version 1)
(deny default)
(import "dyld-support.sb")
(allow process-exec process-fork file-map-executable)
(allow signal (target self) (target same-sandbox))
(allow sysctl-read file-read-metadata)
(allow mach-lookup (global-name "com.apple.system.logger"))
(allow file-read*
    (subpath "/System") (subpath "/usr") (subpath "/bin") (subpath "/sbin")
    (subpath "/Library/Developer") (subpath "/opt/homebrew")
    (subpath "/private/etc") (subpath "/private/var/db/timezone")
    (subpath "/dev") (subpath (param "PYTHON"))
    (literal (param "INTERPRETER")) (subpath (param "LIB"))
    (subpath (param "COMMON"))
    (subpath (param "ROOT")) (subpath (param "TEMP")))
(allow file-write*
    (literal "/dev/null") (literal "/dev/fd/2")
    (subpath (param "ROOT")) (subpath (param "TEMP")))
"""
DENIALS = r"""
(deny file-write*
    (subpath (param "COMMON"))
    (subpath (string-append (param "ROOT") "/.git")))
(deny file-read* file-write*
    (subpath (string-append (param "ROOT") "/.lem/state"))
    (regex #"/\.env($|\.)"))
"""


def runtime(root: Path) -> tuple[Path, Path]:
    """A virtual environment can link to a different Python than Lem's. Only
    grant the executable and its runtime library, never the prefix named in
    a project's configuration file."""
    binary = (root / ".venv/bin/python").resolve()
    library = binary.parent.parent / "lib"
    if (
        binary.parent.name == "bin"
        and re.fullmatch(r"python\d+\.\d+t?", binary.name)
        and (library / binary.name / "encodings/__init__.py").is_file()
    ):
        return binary, library
    # Lem's interpreter already has access. No extra path outside the tree.
    return root, root


def installations(search: str) -> set[Path]:
    """Grant the version folder that each folder of PATH is or is in, after its links (fnm's
    multishell link names its version), or just the bin folder for Cargo's commands."""
    found: set[Path] = set()
    for folder in map(Path, search.split(os.pathsep)):
        if not folder.is_absolute():
            continue
        path = folder.resolve()
        if path.match(".cargo/bin"):
            found.add(path)
            continue
        versions = (each for each in (path, *path.parents) if version(each))
        found.update(itertools.islice(versions, 1))
    return found


def version(folder: Path) -> bool:
    """Whether `folder` is the folder of one installed version of a tool."""
    return any(map(folder.match, INSTALLS))


def definitions(paths: Mapping[str, str | Path]) -> list[str]:
    """Give sandbox-exec one named parameter for each path."""
    words: list[str] = []
    for name, path in paths.items():
        words.extend(("-D", f"{name}={path}"))
    return words


def paths_of(environ: Mapping[str, str]) -> dict[str, str | Path]:
    """The directories the test needs and the runtime of the project's interpreter."""
    root = Path(environ[ROOT])
    binary, library = runtime(root)
    return {
        "ROOT": root,
        "TEMP": Path(environ["TMPDIR"]).resolve(),
        "PYTHON": Path(sys.base_prefix).resolve(),
        "INTERPRETER": binary,
        "LIB": library,
        "COMMON": environ[COMMON],
    }


def command(environ: Mapping[str, str], argv: list[str]) -> list[str]:
    """Only parameter names enter the profile. Pass paths and the command as data."""
    tools = sorted(installations(environ.get("PATH", "")))
    paths = paths_of(environ)
    grants = [PROFILE]
    for index, tool in enumerate(tools):
        paths[f"TOOL{index}"] = tool
        grants.append(f'(allow file-read* (subpath (param "TOOL{index}")))')
    grants.append(DENIALS)
    return [MAC, *definitions(paths), "-p", "\n".join(grants), *argv]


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
