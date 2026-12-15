"""`tests/unit/store/move_before.py`, on real git in a throwaway repository: it writes the three
files of `records/` with the code of the tag it is given and never with this checkout's, moves
`BEFORE`, and changes no other file (criterion 2 of
`docs/plans/2026-12-12-release-level-after-the-new-suite.md`); given a release with no tag, it
stops, names the tag and the fetch, and changes no file (criterion 3).

The repository holds this checkout's `tests/unit/store`. The successful case tags the packages
that decode and write a record with two marks: a `Record` with one key more, `MARK`, and an
`encode` that ends its record with one blank line more. A commit after the tag takes the marks
out again, so HEAD and the working tree hold the unmarked packages. A command that took the
shape or the records from the `lem` its pytest caller imported, the repository's own `src`, or
HEAD would make C084, X024 and C085 of `test_release_pair.py` compare a release with itself.
Here it would write neither mark."""

import json
import re
import shutil
import subprocess
import sys
import tarfile
from io import BytesIO
from pathlib import Path

from fakes.repo import git_env, run_git
from lem.records.record import Record
from unit.store.release_shape import shape

ROOT = Path(__file__).resolve().parents[2]
STORE = Path("tests/unit/store")
COMMAND = STORE / "move_before.py"
# The four files the command writes, and the two records among them.
RECORDS = (STORE / "records/before-rich.json", STORE / "records/before-leaving.json")
SNAPSHOT = STORE / "records/before-shape.json"
BEFORE_FILE = STORE / "before.py"
WRITTEN = (BEFORE_FILE, *RECORDS, SNAPSHOT)
# The release the throwaway repository tags, which no release of Lem has.
RELEASE = "9.9.9"
MARK = "taken_at_the_tag"
# What the tag's `src` adds to this checkout's: its `Record` has the key `MARK`, which this
# checkout's has not, and its `encode` writes one blank line after the record.
TAG_RECORD = f'''

class Record(Record, frozen=True, kw_only=True):
    """The tag's record: this checkout's, with one key more."""

    {MARK}: str = ""
'''
TAG_ENCODE = '''

encode_of_this_checkout = encode


def encode(record: Record) -> bytes:
    """The tag's encode: this checkout's, with one blank line more."""
    return encode_of_this_checkout(record) + b"\\n"
'''
# What `lost` reads for a key path that a record does not have.
MISSING = object()
BEFORE_LINE = re.compile(r'^BEFORE = "[^"]*"$', re.MULTILINE)


def repository(folder: Path) -> Path:
    """The command and its inputs. A missing tag stops the command before it needs src."""
    repo = folder / "repo"
    repo.mkdir()
    run_git(repo, "init", "--quiet", "--initial-branch", "main")
    shutil.copytree(
        ROOT / STORE, repo / STORE, ignore=shutil.ignore_patterns("__pycache__")
    )
    return repo


def commit_release(repo: Path) -> None:
    """Keep a real release tag even when the command asks for a different one."""
    run_git(repo, "add", "--all")
    run_git(repo, "commit", "--quiet", "--message", "the release inputs")
    run_git(repo, "tag", f"v{RELEASE}")


def tagged(folder: Path) -> Path:
    """The packages that Record and encode import, with both marks at the tag alone."""
    repo = repository(folder)
    archived = subprocess.run(
        [
            "git",
            "-C",
            str(ROOT),
            "archive",
            "--format=tar",
            "HEAD",
            "src/lem/__init__.py",
            "src/lem/kernel",
            "src/lem/records",
            "src/lem/store",
        ],
        capture_output=True,
        check=True,
        env=git_env(),
        timeout=120,
    ).stdout
    with tarfile.open(fileobj=BytesIO(archived)) as archive:
        archive.extractall(repo, filter="data")
    marked = (
        (repo / "src/lem/records/record.py", TAG_RECORD),
        (repo / "src/lem/store/tasks.py", TAG_ENCODE),
    )
    unmarked = {module: module.read_bytes() for module, _ in marked}
    for module, mark in marked:
        with module.open("a", encoding="utf-8") as text:
            text.write(mark)
    commit_release(repo)
    for module, body in unmarked.items():
        module.write_bytes(body)
    run_git(repo, "commit", "--quiet", "--all", "--message", "the code after the tag")
    return repo


def moved(repo: Path, release: str, scratch: Path) -> subprocess.CompletedProcess[str]:
    """The command as a release runs it, from the repository's root, with `scratch` as its
    temporary folder."""
    scratch.mkdir()
    return subprocess.run(
        [sys.executable, "-I", "-B", str(repo / COMMAND), release],
        cwd=repo,
        capture_output=True,
        text=True,
        env={**git_env(), "TMPDIR": str(scratch)},
        check=False,
        timeout=300,
    )


def lost(was: object, now: object, path: str = "") -> list[str]:
    """Each key path of `was` whose value `now` does not keep."""
    if isinstance(was, dict) and isinstance(now, dict):
        return [
            one
            for key, inner in was.items()
            for one in lost(inner, now.get(key, MISSING), f"{path}.{key}")
        ]
    if isinstance(was, list) and isinstance(now, list) and len(was) == len(now):
        return [
            one
            for index, inner in enumerate(was)
            for one in lost(inner, now[index], f"{path}[{index}]")
        ]
    return [] if was == now else [path]


def test_the_command_writes_the_files_with_the_code_of_the_tag_and_moves_before(
    tmp_path: Path,
) -> None:
    repo = tagged(tmp_path)
    head = run_git(repo, "rev-parse", "HEAD")
    before = {path: (repo / path).read_bytes() for path in WRITTEN}
    ran = moved(repo, RELEASE, tmp_path / "scratch")
    assert ran.returncode == 0, ran.stderr
    changed = run_git(repo, "status", "--porcelain").splitlines()
    assert sorted(changed) == sorted(f" M {path}" for path in WRITTEN)
    old_text = before[BEFORE_FILE].decode()
    assert (repo / BEFORE_FILE).read_text(encoding="utf-8") == BEFORE_LINE.sub(
        f'BEFORE = "{RELEASE}"', old_text, count=1
    )
    for path in RECORDS:
        body = (repo / path).read_bytes()
        record = json.loads(body)
        assert (record["release"], record["went_on"], record.get(MARK)) == (
            RELEASE,
            RELEASE,
            "",
        ), path
        assert body.endswith(b"}\n\n"), path
        was = json.loads(before[path])
        assert lost({**was, "release": RELEASE, "went_on": RELEASE}, record) == []
    snapshot = json.loads((repo / SNAPSHOT).read_bytes())
    assert snapshot["release"] == RELEASE
    assert set(snapshot["shape"]) == {*shape(Record), MARK}
    assert run_git(repo, "rev-parse", "HEAD") == head
    assert run_git(repo, "branch", "--format=%(refname)") == "refs/heads/main"
    assert len(run_git(repo, "worktree", "list", "--porcelain").split("\n\n")) == 1
    assert list((tmp_path / "scratch").iterdir()) == []


def test_a_release_with_no_tag_stops_with_the_fetch_and_changes_no_file(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path)
    commit_release(repo)
    before = {path: (repo / path).read_bytes() for path in WRITTEN}
    ran = moved(repo, "0.4.99", tmp_path / "scratch")
    assert ("v0.4.99" in ran.stderr, "git fetch --tags" in ran.stderr) == (True, True)
    assert ran.returncode != 0
    assert {path: (repo / path).read_bytes() for path in WRITTEN} == before
    assert run_git(repo, "status", "--porcelain") == ""
