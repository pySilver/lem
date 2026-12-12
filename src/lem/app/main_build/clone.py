"""Lem's own clone of its repository in Lem's home folder, and the `uv` the move runs.

`lem use main` makes the clone when it is not there, from the HTTPS address that `repository`
of the app's own `.claude-plugin/plugin.json` gives, with `.git` after it: the one manifest an
installed app carries (`pyproject.toml`, the wheel's `force-include`), so no SSH key is needed.
The clone is made whole in a folder of its own and then renamed into place, so a clone that a
stop cut is made again, never used. It is never a developer's checkout.

`lem use main` also finds `uv` on the owner's `PATH` and keeps its absolute path in the file
`main/uv`: the move runs again after each merge in the board server, whose `PATH` may not name
it.
"""

import os
import shutil
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.app.main_build import calls
from lem.hooks import switch
from lem.kernel import files, paths
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping

UV = "uv"
PARTIAL = "clone.partial"
HTTPS = "https://"
SUFFIX = ".git"


class Manifest(msgspec.Struct, kw_only=True):
    """The one key of `.claude-plugin/plugin.json` the clone reads."""

    repository: str | None = None


def url(root: Path) -> str:
    """The HTTPS address of Lem's repository from the manifest of the app's files `root`, with
    `.git` after it; refused when the manifest names none."""
    path = root / ".claude-plugin" / "plugin.json"
    try:
        named = msgspec.json.decode(path.read_bytes(), type=Manifest).repository
    except OSError, msgspec.DecodeError:
        named = None
    if not named or not named.startswith(HTTPS):
        raise Refusal(
            "clone-url",
            f"{path} names no HTTPS address of Lem's repository in `repository`, so Lem "
            "cannot clone it",
            "the owner installs Lem again, which brings the manifest back",
        )
    return named if named.endswith(SUFFIX) else f"{named}{SUFFIX}"


def cloned(home: Path, environ: Mapping[str, str]) -> Path:
    """Lem's own clone in the home folder `home`, made when it is not there."""
    main = home / switch.MAIN
    clone = main / switch.CLONE
    if (clone / ".git").is_dir():
        return clone
    main.mkdir(parents=True, exist_ok=True)
    partial = main / PARTIAL
    for leftover in (partial, clone):
        if leftover.exists():
            shutil.rmtree(leftover)
    words = (
        "git",
        "clone",
        "--no-checkout",
        "--quiet",
        url(paths.root()),
        str(partial),
    )
    calls.ran(words, main, environ, calls.NETWORK)
    partial.rename(clone)
    return clone


def kept_uv(home: Path, environ: Mapping[str, str]) -> str:
    """The absolute path of `uv` on the `PATH` of `environ`, kept in `main/uv` of `home`;
    refused when the `PATH` names none."""
    found = shutil.which(UV, path=environ.get("PATH"))
    if found is None:
        raise Refusal(
            "no-uv",
            "no `uv` is on the PATH, and Lem's build of main is made with `uv sync --locked`",
            "the owner installs uv (brew install uv) and runs `lem use main` again",
        )
    absolute = str(Path(found).absolute())
    main = home / switch.MAIN
    main.mkdir(parents=True, exist_ok=True)
    files.write_whole(main / UV, f"{absolute}\n".encode())
    return absolute


def uv_of(home: Path) -> str:
    """The `uv` that `lem use main` kept in `main/uv` of `home`; refused when it kept none, or
    when that file is no longer a command."""
    kept = home / switch.MAIN / UV
    try:
        found = kept.read_text(encoding="utf-8").strip()
    except OSError:
        found = ""
    if not found or not os.access(found, os.X_OK):
        named = found or "no file"
        raise Refusal(
            "no-uv",
            f"{kept} names no `uv` that runs ({named}), and Lem's build of main is made with "
            "`uv sync --locked`",
            "the owner runs `lem use main` with uv on the PATH, which keeps its path again",
        )
    return found
