"""The facts of git that `team_file` reads: the branches and their tips, which copy of a branch is
the newer, and the team's file in a commit.

A hook starts no git on its common path: the load fence reads the team's file only on a machine
that counts its test runs or at a high load, for a Bash call of a task's agent. Then one read
runs, in this order:

- one `git for-each-ref` gives the checked-out branch, origin's default branch and every tip,
  local and origin's;
- a `git merge-base` only for a branch whose local tip and origin's differ, since the newer of
  the two is read (the one that contains the other, the local one when they diverge);
- one `git cat-file --batch` for the file in each tip asked;
- a `git ls-tree` only for an answer of "missing", which tells a path that is not there (exit
  0, no line) from an object that does not read;
- one `git hash-object` only when the checkout is on the base and holds the file.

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

OWN = ".lem/settings.toml"
HEADS = "refs/heads/"
ORIGIN = "refs/remotes/origin/"
# How long all the runs of git of one read may take together, in seconds: a guess, long for a
# read of one small file, and well inside the 5 seconds Claude Code gives the hook.
GIT_WAIT = 2.0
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


class Repo:
    """A main checkout, and the moment by which its read of git ends."""

    __slots__ = ("checkout", "until")

    def __init__(self, checkout: str) -> None:
        import time

        self.checkout = checkout
        self.until = time.monotonic() + GIT_WAIT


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
    """The branches of `repo`, read with one run of `git for-each-ref`."""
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
    ran = command(repo, ("merge-base", local, theirs))
    if ran.returncode == NO_COMMON:
        return local
    if ran.returncode:
        raise OSError(f"git merge-base: {said(ran.stderr)}")
    return theirs if ran.stdout.decode().strip() == local else local


def shown(repo: Repo, tips: Sequence[str]) -> list[Found | None]:
    """The team's file in each commit of `tips`, as its blob's id and its text; None where the
    commit has no such file. OSError when git fails, or the file is there and does not read."""
    answers = batch(repo, tips)
    for index, answer in enumerate(answers):
        if answer is None:
            absent(repo, tips[index])
    return answers


def batch(repo: Repo, tips: Sequence[str]) -> list[Found | None]:
    """The team's file in each commit of `tips`, read with one run of `git cat-file --batch`;
    None where git answers "missing", which `absent` tells apart."""
    specs = "".join(f"{tip}:{OWN}\n" for tip in tips)
    return list(
        blobs(checked(repo, ("cat-file", "--batch"), specs.encode()), len(tips))
    )


def absent(repo: Repo, tip: str) -> None:
    """Nothing when the commit `tip` has no team's file; OSError when it has one that does not
    read, or git cannot read its tree. An object that does not read never stands for no file."""
    if checked(repo, ("ls-tree", tip, "--", OWN)):
        raise OSError(f"{tip}:{OWN} is in the tree, and its blob does not read")


def hashed(repo: Repo) -> str:
    """The blob's id of the checkout's own team's file, as git would commit it."""
    return checked(repo, ("hash-object", f"--path={OWN}", OWN)).decode().strip()


def checked(repo: Repo, words: Sequence[str], body: bytes = b"") -> bytes:
    """The output of a run of git that succeeds; OSError with git's words when it fails."""
    ran = command(repo, words, body)
    if ran.returncode:
        raise OSError(f"git {words[0]}: {said(ran.stderr)}")
    return ran.stdout


def command(
    repo: Repo, words: Sequence[str], body: bytes = b""
) -> subprocess.CompletedProcess[bytes]:
    """One run of git in `repo`, in what is left of its read's time; OSError when none is
    left, or git does not start or answer in time."""
    import subprocess
    import time

    left = repo.until - time.monotonic()
    if left <= 0:
        raise OSError(
            f"the read of git in {repo.checkout} took more than {GIT_WAIT:g} s"
        )
    try:
        return subprocess.run(
            ("git", "-C", repo.checkout, *words),
            input=body,
            env=unaimed(os.environ),
            capture_output=True,
            timeout=left,
            check=False,
        )
    except subprocess.SubprocessError as error:
        raise OSError(f"git in {repo.checkout}: {error}") from error


def said(stderr: bytes) -> str:
    """Git's words on its standard error, on one line."""
    return " / ".join(filter(None, stderr.decode(errors="replace").splitlines()))


def unaimed(environ: Mapping[str, str]) -> dict[str, str]:
    """`environ` without what would aim git at another repository."""
    return {name: word for name, word in environ.items() if name not in AIMED}


def blobs(output: bytes, count: int) -> Iterator[Found | None]:
    """The `count` answers of `git cat-file --batch` in `output`: the id and the text of each
    blob, and None for a name that is missing or no file."""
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
        yield found if fields[1] == b"blob" else None
