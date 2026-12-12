"""Move `BEFORE` to the release just published, and take the three files of `records/` again with
the code of its tag: `.venv/bin/python -I -B tests/unit/store/move_before.py RELEASE`, where
RELEASE is the number of the release before (`0.4.30`), the tag `vRELEASE` without its `v`.

A release runs it after its version change and `uv sync --locked`, before the release level
(AGENTS.md, "A release"). It needs no network: the tag must be in the checkout already, and when
it is not, the command stops before it writes a file and names `git fetch --tags`.

The tag's code makes the files, never this checkout's: the command extracts the tag's `src` with
`git archive` (no checkout, no worktree, no branch) into a temporary folder that it removes at
its end, and runs a child Python of the same `.venv` with that `src` and this folder first on
`sys.path`. A child, and never an import here: a caller in pytest has already imported this
checkout's `lem` (`tests/conftest.py`), so an import of the tag's `Record` there would give this
release's, and C084, X024 and C085 of `test_release_pair.py` would compare a release with itself.
In that child the two records are decoded with the tag's `records/record.py:Record`, take
`release` and `went_on` RELEASE, and are written with the tag's `store/tasks.py:encode`; the
snapshot is `release_shape.py:shape` of the tag's `Record`. The records keep the key paths they
held and get no value for a key a later tag added: a decode and an encode carry them, and add
nothing.

The four files change only when the child ended with no failure: the three records first, then
`BEFORE` in `before.py`, whose other lines stay as they are. Pytest does not collect this file,
whose name does not start with `test_`.
"""

import argparse
import importlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from io import BytesIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECORDS = HERE / "records"
BEFORE_FILE = HERE / "before.py"
# The two records the tag's code decodes and writes again, and the snapshot of its types.
WRITTEN = ("before-rich.json", "before-leaving.json")
SNAPSHOT = "before-shape.json"
# The line of `before.py` the command rewrites, and the form of a release's number.
LINE = re.compile(r'^BEFORE = "[^"\n]*"$', re.MULTILINE)
NUMBER = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
# The first argument of the child, which runs the tag's code.
CHILD = "--in-tag"
# What would aim a git call at another repository than the checkout, as in the app's own
# `adapters/git_cli_shell.py:AIMED`; this file imports no `lem`, since its child must read the
# tag's `lem` first.
AIMED = frozenset(("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"))


class StopError(Exception):
    """The command stops, with what went wrong and what to do; it changed no file."""


def main(argv: list[str] | None = None) -> int:
    """Move `BEFORE` to the release named, or, as the child, write the files with the tag's code;
    0 when the files are written, 1 with a message on standard error when they are not."""
    called = sys.argv[1:] if argv is None else argv
    try:
        if called[:1] == [CHILD]:
            in_tag(*called[1:4])
            return 0
        release = parsed(called)
        move(release)
    except StopError as error:
        print(f"move_before: {error}", file=sys.stderr)
        return 1
    names = ", ".join((*WRITTEN, SNAPSHOT))
    print(
        f"BEFORE is {release}; {names} of records/ are made with the code of v{release}"
    )
    return 0


def parsed(argv: list[str]) -> str:
    """The release the command is given."""
    parser = argparse.ArgumentParser(
        prog=".venv/bin/python -I -B tests/unit/store/move_before.py",
        description="Move BEFORE to the release before, and take the files of "
        "tests/unit/store/records/ again with the code of its tag.",
    )
    parser.add_argument(
        "release",
        help="the number of the release before, as 0.4.30 for the tag v0.4.30",
    )
    return parser.parse_args(argv).release


def move(release: str) -> None:
    """Write the three files of `records/` with the code of the tag `vRELEASE`, then `BEFORE`;
    stop before any write when the release, `before.py`, the tag or the tag's code fails."""
    if not NUMBER.fullmatch(release):
        raise StopError(f"{release} is not a release's number: give one as 0.4.30")
    text = BEFORE_FILE.read_text(encoding="utf-8")
    if len(LINE.findall(text)) != 1:
        raise StopError(
            f'{BEFORE_FILE} holds no single line BEFORE = "...": put it back'
        )
    tag = f"v{release}"
    if not tagged(tag):
        raise StopError(
            f"no tag {tag} in the checkout {ROOT}: run git fetch --tags there, "
            "then run this command again"
        )
    with tempfile.TemporaryDirectory(prefix="lem-move-before-") as folder:
        src = extract(tag, Path(folder))
        out = Path(folder) / "out"
        out.mkdir()
        child = [
            sys.executable,
            "-I",
            "-B",
            __file__,
            CHILD,
            release,
            str(src),
            str(out),
        ]
        ran = subprocess.run(child, check=False)
        if ran.returncode:
            raise StopError(
                f"the code of {tag} failed with exit {ran.returncode}, above; no file changed"
            )
        for name in (*WRITTEN, SNAPSHOT):
            (RECORDS / name).write_bytes((out / name).read_bytes())
    BEFORE_FILE.write_text(
        LINE.sub(f'BEFORE = "{release}"', text, count=1), encoding="utf-8"
    )


def git(*args: str) -> subprocess.CompletedProcess[bytes]:
    """`git -C ROOT ARGS`, without the variables that would aim it at another repository."""
    return subprocess.run(
        ["git", "-C", str(ROOT), *args],
        capture_output=True,
        check=False,
        env={name: word for name, word in os.environ.items() if name not in AIMED},
    )


def tagged(tag: str) -> bool:
    """Whether the checkout has the tag `tag`."""
    return not git(
        "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}"
    ).returncode


def extract(tag: str, folder: Path) -> Path:
    """The folder `src` of the tag, extracted into `folder` by `git archive`."""
    ran = git("archive", "--format=tar", tag, "src")
    if ran.returncode:
        said = ran.stderr.decode(errors="replace").strip()
        raise StopError(f"git archive {tag} src failed: {said}; no file changed")
    with tarfile.open(fileobj=BytesIO(ran.stdout)) as archive:
        archive.extractall(folder, filter="data")
    return folder / "src"


def in_tag(release: str, src: str, out: str) -> None:
    """The child: write the two records and the snapshot into `out` with the code of the tag
    whose `src` is `src`, and stop when the `lem` it imports is not that code."""
    sys.path[0:0] = [src, str(HERE)]
    record_type = importlib.import_module("lem.records.record").Record
    encode = importlib.import_module("lem.store.tasks").encode
    shape = importlib.import_module("release_shape").shape
    msgspec = importlib.import_module("msgspec")
    tag_code = Path(src).resolve()
    elsewhere = sorted(
        f"{name} from {module.__file__}"
        for name, module in tuple(sys.modules.items())
        if name.split(".")[0] == "lem"
        and not Path(module.__file__ or "/").resolve().is_relative_to(tag_code)
    )
    if elsewhere:
        raise StopError(f"the child read lem not from the tag's {src}: {elsewhere}")
    for name in WRITTEN:
        record = msgspec.json.decode((RECORDS / name).read_bytes(), type=record_type)
        moved = msgspec.structs.replace(record, release=release, went_on=release)
        (Path(out) / name).write_bytes(encode(moved))
    (Path(out) / SNAPSHOT).write_text(
        snapshot(release, shape(record_type)), encoding="utf-8"
    )


def snapshot(release: str, found: dict[str, dict[str, object]]) -> str:
    """The text of `before-shape.json`: the release, and the shape one key path on a line."""
    lines = ",\n".join(
        f"    {json.dumps(path)}: {json.dumps(entry, separators=(',', ':'))}"
        for path, entry in found.items()
    )
    return (
        f'{{\n  "release": {json.dumps(release)},\n  "shape": {{\n{lines}\n  }}\n}}\n'
    )


if __name__ == "__main__":
    sys.exit(main())
