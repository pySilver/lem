"""`lem version`: the folder of Lem's files, its version and its commit, as JSON.

`root` is the package's `data` folder in an installed app, else the checkout the package is
part of; `version` is the manifest's; `commit` is the file `build-commit` a build wrote, else
git's HEAD when `root` is a checkout, else null. `root` is `lem.kernel.paths.root()`, named
through Homebrew's `opt` link when that link holds it (`paths.lasting`), the same name a task
session's standing texts give it, which an upgrade leaves naming the new release. `runs` says
which Lem this is: `main` for Lem's own build of `main` in Lem's home folder (`hooks.switch`),
`release` for an installed app, and null for any other checkout, as a worktree's `.venv`.
`moved` is how the last move of that build ended, from `main/moved` of Lem's home folder
(`app/main_build/ended.py`), else null.
"""

import os
import subprocess
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.main_build import ended
from lem.hooks import switch
from lem.kernel import paths

if TYPE_CHECKING:
    from pathlib import Path


class Manifest(msgspec.Struct, kw_only=True):
    """The one key of `.claude-plugin/plugin.json` that `lem version` reads."""

    version: str | None = None


class Version(msgspec.Struct, frozen=True, kw_only=True):
    """What `lem version` prints."""

    root: str
    version: str | None
    commit: str | None
    runs: str | None
    moved: ended.Ended | None


def commit(folder: Path) -> str | None:
    """The commit a build wrote, else the checkout's HEAD, else None."""
    stamp = paths.PACKAGE / "build-commit"
    if stamp.is_file():
        return stamp.read_text(encoding="utf-8").strip() or None
    if not (folder / ".git").exists():
        return None
    ran = subprocess.run(
        ["git", "-C", str(folder), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return ran.stdout.strip() or None if ran.returncode == 0 else None


def runs(folder: Path) -> str | None:
    """`main` when `folder` is a build of `main` in Lem's home folder, `release` when this
    package is an installed app's, else None."""
    if switch.build_of(str(folder), os.environ) is not None:
        return switch.MAIN
    if (paths.PACKAGE / "data").is_dir():
        return switch.RELEASE
    return None


def moved() -> ended.Ended | None:
    """How the last move of Lem's own build of `main` ended, from Lem's home folder; None when
    no move wrote it, or when the home folder is not known."""
    home = switch.home(os.environ)
    return None if home is None else ended.read(home)


def shown() -> None:
    """Print the version as JSON, and end the call with no envelope."""
    folder = paths.root()
    found = Version(
        root=str(paths.lasting(folder)),
        version=manifest(folder).version,
        commit=commit(folder),
        runs=runs(folder),
        moved=moved(),
    )
    encoded = msgspec.json.encode(found)
    click.echo(msgspec.json.format(encoded, indent=2))
    raise click.exceptions.Exit(0)


def manifest(folder: Path) -> Manifest:
    """The plugin's manifest in `folder`; one that does not read gives no version."""
    path = folder / ".claude-plugin" / "plugin.json"
    try:
        return msgspec.json.decode(path.read_bytes(), type=Manifest)
    except OSError, msgspec.DecodeError:
        return Manifest()


COMMAND = click.Command(
    "version",
    callback=shown,
    help=(
        "Lem's version, the folder of its files, its commit, and whether it is the release "
        "or Lem's own build of main, as JSON."
    ),
)
