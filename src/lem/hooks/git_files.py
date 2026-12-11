"""The facts of git that `team_file` reads: the branches and their tips, which copy of a branch is
the newer, and the team's file in a commit.

A hook starts no git on its common path: the load fence reads the team's file only on a machine
that counts its test runs or at a high load, for a Bash call of a task's agent. Then one read
runs, in this order:

- one `git for-each-ref` gives the checked-out branch, origin's default branch and every tip,
  local and origin's, while the first `git cat-file --batch` starts beside it and waits for its
  names;
- a `git merge-base` only for a branch whose local tip and origin's differ, since the newer of
  the two is read (the one that contains the other, the local one when they diverge);
- one `git cat-file --batch` for the file in each tip asked, the one started beside
  `for-each-ref` for the first; its answers tell a blob, an object of another type at the
  file's path (a tree) and a name git answers "missing" apart;
- a `git ls-tree` only for an answer of "missing", and in `shown` for an object of another type
  too, which tells a path that is not there (exit 0, no line) from an object that does not read;
- one `git hash-object` only when the checkout is on the base and holds a file whose bytes are
  not the text that would count without it.

A run of git costs about 10 ms from Python at a load of 42, and more at a higher one (a Mac with
10 cores, 2026-12-11), so a read runs no git whose answer cannot change the text it gives.

`GIT_WAIT` is the limit of all the runs of one read together, each run given what is left of
it. A git that fails, an object that does not read, and a read past the limit raise an
`OSError`. Git runs with no variable that would aim it at another repository than the folder
named, as `adapters.git_cli_shell.own` runs it.
"""

import os

TYPE_CHECKING = False
if TYPE_CHECKING:
    import subprocess
    from collections.abc import Iterator, Mapping, Sequence
    from typing import Self

OWN = ".lem/settings.toml"
HEADS = "refs/heads/"
ORIGIN = "refs/remotes/origin/"
# How long all the runs of git of one read may take together, in seconds: a guess, long for a
# read of one small file, and well inside the 5 seconds Claude Code gives the hook.
GIT_WAIT = 2.0
# The run that reads the team's file in commits, one name a line.
BATCH = ("cat-file", "--batch")
# What would aim git at another repository than the folder named (`git_cli_shell.AIMED`).
AIMED = frozenset(("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"))
# The fields of a found object's line in git's batch output: its id, its type and its size.
FIELDS = 3
# What `for-each-ref` writes of each ref: whether it is checked out, its name, its commit and the
# ref it points to.
EACH_REF = "--format=%(HEAD) %(refname) %(objectname) %(symref)"
# The exit of `merge-base` for two commits with no common commit.
NO_COMMON = 1

# A team's file in a commit: its blob's id and its text.
type Found = tuple[str, bytes]
# Git's answer for the file in a commit: the file when it is a blob, the type of an object of
# another type at its path (`tree`), and None when git answers "missing".
type Answer = Found | str | None


class Repo:
    """A main checkout, the moment by which its read of git ends, and the batch started for its
    first names; on its exit a batch that took none ends."""

    __slots__ = ("checkout", "until", "waiting")

    def __init__(self, checkout: str) -> None:
        import time

        self.checkout = checkout
        self.until = time.monotonic() + GIT_WAIT
        self.waiting: subprocess.Popen[bytes] | None = None

    def __enter__(self) -> Self:
        """The repository, for one read."""
        return self

    def __exit__(self, *_: object) -> None:
        """End the batch that waits for names it will not get."""
        waiting = self.taken()
        if waiting is not None:
            with waiting:
                waiting.kill()

    def taken(self) -> subprocess.Popen[bytes] | None:
        """The batch started for the first names, once; None after."""
        waiting = self.waiting
        self.waiting = None
        return waiting


class Refs:
    """The branches of a repository: the checked-out one, origin's default, and the tips of
    the local branches and of origin's, each by its branch's name."""

    __slots__ = ("default", "head", "local", "origin")

    def __init__(self) -> None:
        self.head: str | None = None
        self.default: str | None = None
        self.local: dict[str, str] = {}
        self.origin: dict[str, str] = {}

    def add(self, line: str) -> None:
        """Take one line of `EACH_REF`: a branch's tip, or origin's default."""
        name, tip, target = line[2:].split(" ")
        theirs = under(name, ORIGIN)
        if theirs == "HEAD":
            self.default = under(target, ORIGIN)
        elif theirs:
            self.origin[theirs] = tip
        else:
            mine = name.removeprefix(HEADS)
            self.local[mine] = tip
            if line.startswith("*"):
                self.head = mine


def refs(repo: Repo) -> Refs:
    """The branches of `repo`, read with one run of `git for-each-ref`. The first batch starts
    beside it, so the two runs of a sound read wait for git once, not twice."""
    repo.waiting = started(repo, BATCH)
    found = Refs()
    words = ("for-each-ref", EACH_REF, "refs/heads", "refs/remotes/origin")
    for line in checked(repo, words).decode().splitlines():
        found.add(line)
    return found


def under(name: str, prefix: str) -> str | None:
    """`name` without `prefix`; None when it does not open with it."""
    return name[len(prefix) :] if name.startswith(prefix) else None


def newer(repo: Repo, found: Refs, branch: str) -> str | None:
    """The newer tip of `branch`, its local one or origin's: the one that contains the other,
    the local one when they diverge; None when the branch has neither."""
    local = found.local.get(branch)
    theirs = found.origin.get(branch)
    if local is None:
        return theirs
    if theirs is None or theirs == local:
        return local
    ran = finished(repo, started(repo, ("merge-base", local, theirs)))
    if ran.returncode == NO_COMMON:
        return local
    if ran.returncode:
        raise OSError(f"git merge-base: {said(ran.stderr)}")
    return theirs if ran.stdout.decode().strip() == local else local


def shown(repo: Repo, tips: Sequence[str]) -> list[Found | None]:
    """The team's file in each commit of `tips`, as its blob's id and its text; None where the
    commit has no such file. OSError when git fails, or the file is there and does not read: an
    object of another type at its path is asked of `absent` as "missing" is, since the app's read
    of the base refuses it too."""
    files: list[Found | None] = []
    for tip, answer in zip(tips, batch(repo, tips), strict=True):
        if isinstance(answer, tuple):
            files.append(answer)
        else:
            absent(repo, tip)
            files.append(None)
    return files


def batch(repo: Repo, tips: Sequence[str]) -> list[Answer]:
    """Git's answer for the team's file in each commit of `tips`, read with one run of `git
    cat-file --batch`: None where git answers "missing", which `absent` tells apart, and the
    type of an object of another type at the file's path. The batch started beside
    `for-each-ref` answers the first call."""
    specs = "".join(f"{tip}:{OWN}\n" for tip in tips)
    output = checked(repo, BATCH, specs.encode(), repo.taken())
    return list(blobs(output, len(tips)))


def absent(repo: Repo, tip: str) -> None:
    """Nothing when the commit `tip` has no team's file; OSError when its tree holds anything at
    the file's path (a file that does not read, or an object of another type that `shown` asks
    of it), or git cannot read its tree. An object that does not read never stands for no
    file."""
    if checked(repo, ("ls-tree", tip, "--", OWN)):
        raise OSError(f"{tip}:{OWN} is in the tree, and its blob does not read")


def hashed(repo: Repo) -> str:
    """The blob's id of the checkout's own team's file, as git would commit it."""
    return checked(repo, ("hash-object", f"--path={OWN}", OWN)).decode().strip()


def checked(
    repo: Repo,
    words: Sequence[str],
    body: bytes = b"",
    waiting: subprocess.Popen[bytes] | None = None,
) -> bytes:
    """The output of a run of git that succeeds, the one `waiting` when it is started already;
    OSError with git's words when it fails."""
    ran = finished(repo, waiting or started(repo, words), body)
    if ran.returncode:
        raise OSError(f"git {words[0]}: {said(ran.stderr)}")
    return ran.stdout


def started(repo: Repo, words: Sequence[str]) -> subprocess.Popen[bytes]:
    """One run of git in `repo`, started; OSError when no time of its read is left, or git does
    not start."""
    import subprocess
    import time

    if repo.until <= time.monotonic():
        raise OSError(
            f"the read of git in {repo.checkout} took more than {GIT_WAIT:g} s"
        )
    return subprocess.Popen(
        ("git", "-C", repo.checkout, *words),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=unaimed(os.environ),
    )


def finished(
    repo: Repo, ran: subprocess.Popen[bytes], body: bytes = b""
) -> subprocess.CompletedProcess[bytes]:
    """The run `ran`, given `body` and waited for in what is left of its read's time; OSError,
    with the run ended, when it does not answer in time."""
    import subprocess
    import time

    left = repo.until - time.monotonic()
    try:
        stdout, stderr = ran.communicate(body, timeout=max(left, 0))
    except subprocess.TimeoutExpired as error:
        # Its pipes close unread, as `subprocess.run` ends a run: one that git's child holds
        # open would hold the read past its limit.
        with ran:
            ran.kill()
        raise OSError(
            f"the read of git in {repo.checkout} took more than {GIT_WAIT:g} s"
        ) from error
    return subprocess.CompletedProcess(ran.args, ran.returncode, stdout, stderr)


def said(stderr: bytes) -> str:
    """Git's words on its standard error, on one line."""
    return " / ".join(filter(None, stderr.decode(errors="replace").splitlines()))


def unaimed(environ: Mapping[str, str]) -> dict[str, str]:
    """`environ` without what would aim git at another repository."""
    return {name: word for name, word in environ.items() if name not in AIMED}


def blobs(output: bytes, count: int) -> Iterator[Answer]:
    """The `count` answers of `git cat-file --batch` in `output`: the id and the text of each
    blob, the type of an object of another type, and None for a name that git answers
    "missing" (any answer with no object)."""
    rest = output
    for _ in range(count):
        line, _, rest = rest.partition(b"\n")
        fields = line.split(b" ")
        if len(fields) != FIELDS:
            yield None
            continue
        size = int(fields[2])
        found = (fields[0].decode(), rest[:size])
        rest = rest[size + 1 :]
        yield found if fields[1] == b"blob" else fields[1].decode()
