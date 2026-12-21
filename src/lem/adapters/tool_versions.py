"""The version of a developer's tool that a worker's test runs, as the tool's manager names it.

A PATH that gives a manager's shims or proxies (mise, pyenv, rbenv, Volta, rustup) leaves the
version to the shim, which reads the manager's own folder and settings; the sandbox of the test
grants neither (`test_sandbox`). So the session asks the manager, outside the sandbox, with the
developer's environment and in the folder where the part runs (`part_folders`), which file it
runs for each command word, and puts that file's folder first on the test's PATH, whose versions
the sandbox grants. One rule then holds for every word: on that PATH it gets the file that the
developer's PATH gives it, or its manager's answer when that file is a shim; else the test is
refused before it waits. A lookup only reads: Volta's `which` may fetch a version and an older
rustup's may install one, so neither is asked. A lookup that fails, or a manager that is not on
the PATH, is named with its cause, and the fix offers an install only where the manager says the
version is not installed.
"""

import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from lem.adapters import part_folders
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

type Asked = part_folders.Asked
type Shim = tuple[Path, str]

# A folder of a manager's shims or proxies, and the manager that names their version. Cargo's
# bin holds rustup's proxies beside the commands `cargo install` put there.
SHIMS = (
    ("mise/shims", "mise"),
    (".pyenv/shims", "pyenv"),
    (".rbenv/shims", "rbenv"),
    (".volta/bin", "volta"),
    (".cargo/bin", "rustup"),
)
RUSTUP = "rustup"
CODE = "worker-tool"
PATH_KEY = "PATH"
# The managers whose lookup may write or fetch, which Lem never asks, each with its reason. An
# older rustup reads no `RUSTUP_AUTO_INSTALL`, makes its update folder and installs a missing
# toolchain in its `which` (rustup 1.27.1's sources, read 2026-12-21), and only a run of rustup,
# which may start a toolchain, tells its version.
FETCHES = (
    (
        "volta",
        "may fetch and install a version, and Volta has no lookup that only reads",
    ),
    (
        RUSTUP,
        "may install a toolchain, and only a run of rustup tells if this one does",
    ),
)
# A manager's answer in seconds, at most: a guess, since a `which` reads files only.
LIMIT = 30
MISE = "mise"
# What a lookup that names no file says. pyenv and rbenv print "version `X' is not installed"
# for the version they are set to that is not installed; then rbenv exits 1 and pyenv 127, the
# exit both give for a word that no version of theirs gives, with "command not found" alone
# (pyenv-which at b132edb3c, lines 96-98 and 131-151; rbenv 1.3.2's `rbenv-which`, lines 58-73,
# read on this Mac 2026-12-21). Under `set -e` a fault of theirs exits with the status of the
# command that failed, often 1. So their answer is that line on an exit of 1 or 127, and a plain
# 127, a fault that ends in 127 too, drops the manager out. mise exits 1 for its answer and for a
# fault alike (an untrusted `.mise.toml`, mise 2026.9.11, 2026-12-21), so its answer is read by
# its words, the same for a configured version that is not installed and for a word that no tool
# of it gives.
ABSENT = 127
MISSING = 1
NONE = "is not a mise bin"
NOT_INSTALLED = "is not installed"
ERROR = re.compile("error", re.IGNORECASE)


class Wanted(NamedTuple):
    """A command word, the folder its part runs in, the file the developer's shell would run
    for it there, and whether a manager named that file."""

    word: str
    folder: Path
    runs: Path
    named: bool


def search_path(
    command: Sequence[str], environ: Mapping[str, str], start: Path, root: Path
) -> str:
    """The test's PATH: the folder of each version a manager names for a word of `command`
    run from `start` in the tree `root`, then the PATH of `environ`; Refusal `worker-tool`
    when a lookup names no version or fails, when that PATH would give a word another file
    than the developer's shell, or for a `cd` or a change of the PATH it cannot place."""
    search = environ.get(PATH_KEY, "")
    shims = shims_of(search)
    if not shims:
        return search
    asked = part_folders.asked(command, start, root.resolve())
    wanted = wanted_in(asked, shims, environ)
    final = os.pathsep.join((*named_folders(wanted), search))
    same_files(wanted, final)
    return final


def wanted_in(
    asked: Iterable[Asked], shims: list[Shim], environ: Mapping[str, str]
) -> list[Wanted]:
    """The file that the developer's shell runs for each word of `asked` that it runs a file
    for, in order."""
    found = (wanted_of(word, folder, shims, environ) for word, folder in asked)
    return [each for each in found if each is not None]


def named_folders(wanted: list[Wanted]) -> list[str]:
    """The folder of each file of `wanted` that a manager named, once each, in order."""
    folders = (each.runs.parent for each in wanted if each.named)
    return list(dict.fromkeys(map(str, folders)))


def same_files(wanted: list[Wanted], final: str) -> None:
    """Refusal `worker-tool` when the PATH `final` gives a word of `wanted` another file than
    the one its shell would run: a folder named for another word comes first."""
    for each in wanted:
        taken = shutil.which(each.word, path=final)
        if taken is not None and Path(taken) == each.runs:
            continue
        shown = each.runs
        if shown.is_relative_to(each.folder):
            shown = shown.relative_to(each.folder)
        raise Refusal(
            CODE,
            f"{each.word} in {each.folder} would run {taken}, not {each.runs}, since the PATH "
            "of the test puts first the version folders that the line's other commands need",
            f"name {each.word} by its path, as {shown}, or run each command as its own test",
        )


def shims_of(search: str) -> list[Shim]:
    """Each folder of `search` that holds a manager's shims, with its manager, in order."""
    found: list[Shim] = []
    for folder in map(Path, search.split(os.pathsep)):
        name = manager_of(folder)
        if name:
            found.append((folder, name))
    return found


def manager_of(folder: Path) -> str | None:
    """The manager whose shims `folder` holds; Cargo's bin only when it holds rustup."""
    for pattern, name in SHIMS:
        proxies = name != RUSTUP or (folder / RUSTUP).is_file()
        if folder.is_absolute() and folder.match(pattern) and proxies:
            return name
    return None


def wanted_of(
    word: str, folder: Path, shims: list[Shim], environ: Mapping[str, str]
) -> Wanted | None:
    """The file the developer's shell runs for `word` in `folder`: the one its PATH gives, or
    a manager's answer for a shim, or for a word the PATH does not find while shims are on it;
    None for a path, the shell's own word, or a word the shell would not find either."""
    if "/" in word:
        return None
    found = shutil.which(word, path=environ.get(PATH_KEY, ""))
    if found is None:
        if shell_word(word, folder, environ):
            return None
        managers = list(dict.fromkeys(name for _, name in shims))
        return Wanted(word, folder, answer(word, folder, managers, environ), named=True)
    located = Path(found)
    managers = [name for shim, name in shims if proxied(located, shim, name)]
    if managers:
        return Wanted(word, folder, answer(word, folder, managers, environ), named=True)
    return Wanted(word, folder, located, named=False)


def proxied(located: Path, shim: Path, name: str) -> bool:
    """Whether the file `located` is a shim of `name` in the shim folder `shim`: not the
    manager itself, and in Cargo's bin one of rustup's proxies, which are rustup's own file."""
    if located.parent != shim or located.name == name:
        return False
    return name != RUSTUP or located.samefile(shim / RUSTUP)


def answer(
    word: str, folder: Path, managers: list[str], environ: Mapping[str, str]
) -> Path:
    """The file that the first of `managers` to name one runs for `word` in `folder`; Refusal
    `worker-tool` with the first lookup that failed, else with the install fix of the first
    manager whose version is not installed, else with no manager that gives the word. Lem asks
    only a manager on the PATH that only reads: one it cannot ask refuses only when no other is
    asked, since another's "not installed" names the step that helps."""
    said: list[Refusal | str] = []
    asked = [
        name
        for name in managers
        if name not in dict(FETCHES)
        and shutil.which(name, path=environ.get(PATH_KEY, ""))
    ]
    for name in asked or managers[:1]:
        looked = which(name, word, folder, environ)
        if isinstance(looked, Path):
            return looked
        if looked is not None:
            said.append(looked)
    if not said:
        raise Refusal(
            CODE,
            f"no manager that Lem asks names a version that gives {word} in {folder}",
            f"put the folder of the {word} the test needs first on the PATH of the call, "
            f"or name {word} by its path",
        )
    # A failed lookup comes first, whatever the PATH's order: it is the cause to set right.
    said.sort(key=lambda looked: isinstance(looked, str))
    first = said[0]
    if isinstance(first, Refusal):
        raise first
    raise Refusal(
        CODE,
        f"{first} names no installed version for {word} in {folder}",
        f"set the tool that gives {word} in the project's or your own {first} settings, "
        f"then run {first} install there",
    )


def shell_word(word: str, folder: Path, environ: Mapping[str, str]) -> bool:
    """Whether the shell names `word` as its own, a builtin such as `cd` or a keyword."""
    asked = ["/bin/sh", "-c", 'command -v "$1"', "sh", word]
    try:
        ran = subprocess.run(
            asked,
            cwd=folder,
            env=dict(environ),
            capture_output=True,
            check=False,
            timeout=LIMIT,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise failure(f"command -v {word}", folder, cause_of(error)) from error
    return ran.returncode == 0


def which(
    name: str, word: str, folder: Path, environ: Mapping[str, str]
) -> Path | Refusal | str | None:
    """The file that the manager `name` runs for `word` in `folder` (`mise which npm`), or its
    other answer (`answered`); the refusal that names the lookup and its cause when it fails,
    when the manager is not on the PATH, or when it may write or fetch."""
    said = f"{name} which {word}"
    fetches = dict(FETCHES).get(name)
    if fetches is not None:
        return Refusal(
            CODE,
            f"the lookup `{said}` in {folder} {fetches}, so Lem does not ask it",
            f"run `{said}` in {folder} yourself, then put the folder it prints first on the "
            "PATH of the call",
        )
    program = shutil.which(name, path=environ.get(PATH_KEY, ""))
    if program is None:
        return failure(said, folder, f"{name} is not on the PATH")
    try:
        ran = subprocess.run(
            [program, "which", word],
            cwd=folder,
            env=dict(environ),
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
            timeout=LIMIT,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return failure(said, folder, cause_of(error))
    return answered(ran, name, said, folder)


def answered(
    ran: subprocess.CompletedProcess[str], name: str, said: str, folder: Path
) -> Path | Refusal | str | None:
    """The file the lookup of the manager `name` names; its name when it says that the version
    it is set to is not installed (`NONE` for mise, `NOT_INSTALLED` for pyenv and rbenv); None
    for a plain exit 127 of pyenv or rbenv, since no version of theirs gives the word; else the
    refusal that names the lookup and the first error line it printed."""
    code = ran.returncode
    if name == MISE and code == MISSING and NONE in ran.stderr:
        return name
    if name != MISE and code in {MISSING, ABSENT} and NOT_INSTALLED in ran.stderr:
        return name
    if name != MISE and code == ABSENT:
        return None
    lines = ran.stdout.strip().splitlines()
    named = Path(lines[-1]) if lines else None
    if not ran.returncode and named and named.is_absolute() and named.is_file():
        return named
    said_back = ran.stderr.strip().splitlines() + lines
    said_back.append(f"exit {ran.returncode} with no file named")
    cause = next(filter(ERROR.search, said_back), said_back[0])
    return failure(said, folder, cause)


def cause_of(error: OSError | subprocess.TimeoutExpired) -> str:
    """What stopped a lookup: no answer in its time, or the system's error."""
    if isinstance(error, subprocess.TimeoutExpired):
        return f"no answer in {LIMIT} s"
    return str(error)


def failure(said: str, folder: Path, cause: str) -> Refusal:
    """The refusal of a lookup `said` in `folder` that failed for `cause`."""
    return Refusal(
        CODE,
        f"the lookup `{said}` in {folder} failed: {cause}",
        f"run `{said}` in {folder}, set right what it says, then hand the test over again",
    )
