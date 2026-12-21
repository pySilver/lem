"""The version of a developer's tool that a worker's test runs, as the tool's manager names it.

A PATH that gives a manager's shims or proxies (mise, pyenv, rbenv, Volta, rustup) leaves the
version to the shim, which reads the manager's own folder and settings; the sandbox of the test
grants neither (`test_sandbox`). So the session asks the manager, outside the sandbox, with the
developer's environment and in the folder where the part runs, which file it runs for each
command word of the test, and puts that file's folder first on the test's PATH, whose versions
the sandbox grants. The words are those of each part of the line and of a literal shell
wrapper's text (`test_runs.runs`); a part after a literal `cd DIR` inside the tree is asked in
DIR. A word that only a shim folder could give and that no manager names refuses the test
before it waits, so nothing runs; so does a line whose one PATH gives a word the file of
another version than its folder's manager named (`cd a && npm test && cd ../b && npm test`
with two Node versions), since the shell runs that file in every part.
"""

import os
import shlex
import shutil
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from lem.hooks import shell_parts, test_runs
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

type Asked = tuple[str, Path]
type Shim = tuple[Path, str]
# The commands of one part of a line, each from its program on (`test_runs.runs`).
type Runs = list[list[str]]
# Where the test starts and the tree under test, which a `cd` may not leave.
type Tree = tuple[Path, Path]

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
# A manager's answer in seconds, at most: a guess, since a `which` reads files only.
LIMIT = 30
# What makes the folder of a `cd` unknown before the shell runs it.
UNKNOWN = frozenset("$`")


def search_path(
    command: Sequence[str], environ: Mapping[str, str], start: Path, root: Path
) -> str:
    """The test's PATH: the folder of each version a manager names for a word of `command`
    run from `start` in the tree `root`, then the PATH of `environ`; Refusal `worker-tool`
    when a word reaches only shims whose managers name no installed version, or when the
    PATH would give a part of `command` another version than the one named for it."""
    search = environ.get("PATH", "")
    shims = shims_of(search)
    if not shims:
        return search
    words = asked(command, start, root.resolve())
    return os.pathsep.join((*named(words, shims, environ), search))


def named(
    words: Iterator[Asked], shims: list[Shim], environ: Mapping[str, str]
) -> dict[str, None]:
    """The folder of each version that a manager names for `words`, once each, in order;
    Refusal `worker-tool` when one PATH cannot give each word the version named for it."""
    found = [(*each, version_of(*each, shims, environ)) for each in words]
    first: dict[str, Asked] = {}
    for word, folder, version in found:
        if version:
            first.setdefault(version, (word, folder))
    for word, folder, version in found:
        if version:
            one_version((word, folder), version, first)
    return dict.fromkeys(first)


def one_version(asked_for: Asked, version: str, first: dict[str, Asked]) -> None:
    """Refusal `worker-tool` when the folder that the PATH of `first` gives the word of
    `asked_for` first is not `version`, the one its manager named: the shell runs one file for
    a word in the whole line, so a part that needs another version would run the wrong one."""
    word, folder = asked_for
    taken = shutil.which(word, path=os.pathsep.join(first))
    if taken is None or str(Path(taken).parent) == version:
        return
    other, there = first[str(Path(taken).parent)]
    raise Refusal(
        "worker-tool",
        f"{word} in {folder} needs {version}, and the one PATH of the command gives "
        f"{taken} first, which was named for {other} in {there}",
        f"run the part in {there} and the part in {folder} each as its own command",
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


def asked(command: Sequence[str], start: Path, root: Path) -> Iterator[Asked]:
    """Each command word of `command`, with the folder its part runs in; a `cd` inside a
    shell wrapper's text moves only the parts of that text."""
    here = start
    for outer, *inner in runs_of(command):
        here, words = walked([outer], here, (start, root))
        yield from words
        yield from walked(inner, here, (start, root))[1]


def runs_of(command: Sequence[str]) -> list[Runs]:
    """The commands of each part of `command` (`test_runs.runs`). One word is a line for the
    shell, as the run gives it to `/bin/sh -c`; more are the program's own words."""
    single = len(command) == 1
    line = command[0] if single else shlex.join(command)
    try:
        return [test_runs.runs(line, part) for part in shell_parts.parts(line)]
    except ValueError:
        return []


def walked(runs: Runs, here: Path, tree: Tree) -> tuple[Path, list[Asked]]:
    """The command word of each of `runs` with its folder, and the folder after them: a
    literal `cd` inside the tree moves it, any other `cd` puts it back at the start."""
    words: list[Asked] = []
    for run in runs:
        if run[:1] == ["cd"]:
            here = moved(run[1:], here, tree)
        elif run:
            words.append((run[0], here))
    return here, words


def moved(args: list[str], here: Path, tree: Tree) -> Path:
    """The folder `cd ARGS` moves to from `here`; the start when the shell alone can tell it,
    or when it is outside the tree."""
    start, root = tree
    if len(args) != 1 or UNKNOWN.intersection(args[0]):
        return start
    target = (here / args[0]).resolve()
    return target if target.is_dir() and target.is_relative_to(root) else start


def version_of(
    word: str, folder: Path, shims: list[Shim], environ: Mapping[str, str]
) -> str | None:
    """The folder of the file that a manager names for `word` in `folder`; None when the
    word reaches no shim: a path, the shell's own word, or a file outside a shim folder."""
    if "/" in word:
        return None
    managers = managers_of(word, folder, shims, environ)
    for name in managers:
        answer = which(name, word, folder, environ)
        if answer:
            return str(answer.parent)
    if not managers:
        return None
    first = managers[0]
    raise Refusal(
        "worker-tool",
        f"{first} names no installed version for {word} in {folder}",
        f"set the tool that gives {word} in the project's or your own {first} settings, "
        f"then run {first} install there",
    )


def managers_of(
    word: str, folder: Path, shims: list[Shim], environ: Mapping[str, str]
) -> list[str]:
    """The managers to ask for `word`: the one of the shim folder where the PATH finds it,
    or, when the PATH finds no file and the shell has no word of its own by that name, the
    manager of each shim folder, in the PATH's order."""
    found = shutil.which(word, path=environ.get("PATH", ""))
    if found is None:
        if shell_word(word, folder, environ):
            return []
        return list(dict.fromkeys(name for _, name in shims))
    located = Path(found)
    return [
        name
        for shim, name in shims
        if shim == located.parent and proxied(located, shim, name)
    ]


def proxied(located: Path, shim: Path, name: str) -> bool:
    """Whether the file `located` in the shim folder `shim` is a shim of `name`: not the
    manager itself, and in Cargo's bin one of rustup's proxies, which are rustup's own file."""
    if located.name == name:
        return False
    return name != RUSTUP or located.samefile(shim / RUSTUP)


def shell_word(word: str, folder: Path, environ: Mapping[str, str]) -> bool:
    """Whether the shell names `word` as its own, a builtin such as `cd` or a keyword."""
    ran = subprocess.run(
        ["/bin/sh", "-c", 'command -v "$1"', "sh", word],
        cwd=folder,
        env=dict(environ),
        capture_output=True,
        check=False,
        timeout=LIMIT,
    )
    return ran.returncode == 0


def which(
    name: str, word: str, folder: Path, environ: Mapping[str, str]
) -> Path | None:
    """The file that the manager `name` runs for `word` in `folder` (`mise which npm`), which
    installs nothing and writes no file; None when it names none or is not on the PATH."""
    program = shutil.which(name, path=environ.get("PATH", ""))
    if program is None:
        return None
    try:
        ran = subprocess.run(
            [program, "which", word],
            cwd=folder,
            env=dict(environ),
            capture_output=True,
            text=True,
            check=False,
            timeout=LIMIT,
        )
    except subprocess.TimeoutExpired:
        return None
    lines = ran.stdout.strip().splitlines()
    if ran.returncode or not lines:
        return None
    answer = Path(lines[-1])
    return answer if answer.is_absolute() and answer.is_file() else None
