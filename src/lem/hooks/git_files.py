"""The team's file in the newest commit of branches, read with one run of `git cat-file --batch`.

A hook starts no git on its common path: the load fence reads the base's file only at a high
load, for a Bash call of a task's agent, in a repository with a base to read (origin's default
branch, or the `branch.base` of the working file). One run
answers for every branch asked, so the rule of `team_file` takes at most two runs, each of at
most `GIT_WAIT` seconds. Git runs with no variable that would aim it at another repository
than the folder named, as `adapters.git_cli_shell.own` runs it.
"""

import os

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

OWN = ".lem/settings.toml"
HEADS = "refs/heads/"
# How long one run of git may take, in seconds: a guess, long for a read of one small file, and
# well inside the 5 seconds Claude Code gives the hook.
GIT_WAIT = 2.0
# What would aim git at another repository than the folder named (`git_cli_shell.AIMED`).
AIMED = frozenset(("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"))
# The fields of a found object's line in git's batch output: its id, its type and its size.
FIELDS = 3


def shown(checkout: str, branches: Sequence[str]) -> list[bytes | None]:
    """The team's file in the newest commit of each of `branches`, None where it has none;
    OSError when git fails or takes longer than `GIT_WAIT`."""
    import subprocess

    specs = (f"{HEADS}{branch}:{OWN}\n" for branch in branches)
    try:
        ran = subprocess.run(
            ("git", "-C", checkout, "cat-file", "--batch"),
            input="".join(specs).encode(),
            env=unaimed(os.environ),
            capture_output=True,
            timeout=GIT_WAIT,
            check=True,
        )
    except subprocess.SubprocessError as error:
        raise OSError(f"git cat-file in {checkout}: {error}") from error
    return list(blobs(ran.stdout, len(branches)))


def unaimed(environ: Mapping[str, str]) -> dict[str, str]:
    """`environ` without what would aim git at another repository."""
    return {name: word for name, word in environ.items() if name not in AIMED}


def blobs(output: bytes, count: int) -> Iterator[bytes | None]:
    """The `count` answers of `git cat-file --batch` in `output`: the text of each blob, and
    None for a name that is missing or no file."""
    rest = output
    for _ in range(count):
        line, _, rest = rest.partition(b"\n")
        fields = line.split(b" ")
        if len(fields) != FIELDS:
            yield None
            continue
        size = int(fields[2])
        yield rest[:size] if fields[1] == b"blob" else None
        rest = rest[size + 1 :]
