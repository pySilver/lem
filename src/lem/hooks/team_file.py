"""The text of the team's file that counts, read as `settings.base.team_text` reads it, on the
standard library only.

The rule is that function's, and this keeps it whole: the main checkout's working file while it
is on the base, else the base's newest commit. The bases are origin's default branch, then the
one the working file names, each once, read from the files git keeps; the first of them whose
newest commit holds the file counts, followed to the base that file names; and the working file
counts when the checkout's `HEAD` is that base, or before any commit of the base holds the file
(an onboarding). A task's branch never counts: its worktree's own file is no rule while it is not
merged.

The base's file is read with git (`git_files`), in at most two runs: one for the bases, one for
the base a file names when it is another. A file of git that does not read, a git that fails or
takes too long, and a base named with no file of its own raise an `OSError` or a `LookupError`,
which the hook takes as no fence. One read differs from the app's: a blob of the base's file
lost from the repository reads here as no file, so the working file counts, where
`settings.base.team_text` raises `Unanswered`.
"""

from lem.hooks import git_files, raw

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Sequence

OWN = git_files.OWN
REF = "ref: refs/heads/"
ORIGIN = "ref: refs/remotes/origin/"


def team_text(checkout: str) -> bytes | None:
    """The text of the team's file that counts for the main checkout `checkout`; None when
    there is none."""
    try:
        working = raw.read_bytes(f"{checkout}/{OWN}")
    except FileNotFoundError:
        working = None
    candidates = bases(checkout, working)
    base = committed(checkout, candidates) if candidates else None
    head = branch_named(f"{checkout}/.git/HEAD", REF)
    if base is None or head == base[1]:
        return working
    return base[0]


def bases(checkout: str, working: bytes | None) -> tuple[str, ...]:
    """The branches that may be the base: origin's default, then the one the working file
    names, each once."""
    origin = branch_named(f"{checkout}/.git/refs/remotes/origin/HEAD", ORIGIN)
    named = [branch for branch in (origin, named_base(working)) if branch]
    return tuple(dict.fromkeys(named))


def branch_named(path: str, prefix: str) -> str | None:
    """The branch a symbolic ref file of git names after `prefix`; None when it names none or
    is not there."""
    try:
        said = raw.read_bytes(path).decode().strip()
    except FileNotFoundError:
        return None
    return said.removeprefix(prefix) if said.startswith(prefix) else None


def named_base(body: bytes | None) -> str | None:
    """The `branch.base` a text of the team's file names; None when it names none or does not
    read."""
    import tomllib

    text = (body or b"").decode(errors="replace")
    try:
        branch = tomllib.loads(text).get("branch", {})
    except tomllib.TOMLDecodeError:
        return None
    base = branch.get("base") if isinstance(branch, dict) else None
    return base if isinstance(base, str) and base.strip() else None


def committed(checkout: str, candidates: Sequence[str]) -> tuple[bytes, str] | None:
    """The team's file as the base has it, and that base: the first of `candidates` whose
    newest commit holds the file, followed to the base that file names; None when no candidate
    holds it; LookupError when the named base holds none."""
    found = first_held(candidates, git_files.shown(checkout, candidates))
    if found is None:
        return None
    start, body = found
    named = named_base(body) or start
    if named == start:
        return body, named
    followed = git_files.shown(checkout, (named,))[0]
    if followed is None:
        raise LookupError(f"{named} holds no {OWN}")
    return followed, named


def first_held(
    candidates: Sequence[str], bodies: Sequence[bytes | None]
) -> tuple[str, bytes] | None:
    """The first candidate whose file is there, with its text; None when none is."""
    for branch, body in zip(candidates, bodies, strict=True):
        if body is not None:
            return branch, body
    return None
