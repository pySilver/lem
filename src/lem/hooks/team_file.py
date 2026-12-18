"""The text of the team's file that counts, read as `settings.base.team_text` reads it, with the
standard library alone. A task's branch never counts, so it cannot set its own fence. Origin's
default branch names the base, which must name itself. The base's file comes from the newer of
the local and origin's tips, the local one when they diverge. On the base, the developer's edit
or deletion against the local commit counts first.

With no default branch or no copy of its file, the checked-out file counts only while no other
branch holds the file. A branch is told by its name, even at an equal tip. Every tip is read,
the checked-out one too, so an object that does not read fails here as in the app. A tree is no
file.

A refusal or a failed read (`git_files`) raises `LookupError` or `OSError`. The load fence then
lets the call through, and the next `lem` that needs the settings gives the fault.
"""

from lem.hooks import git_files, raw

OWN = git_files.OWN

# The base, the text of its file, and the blob's id of its local copy's file when the checkout
# is on it.
type Base = tuple[str, bytes, str | None]
# The text of a branch's file, and the blob's id of its local copy's file when the checkout is
# on it.
type Read = tuple[bytes, str | None]


def team_text(checkout: str) -> bytes | None:
    """The text of the team's file that counts for the main checkout `checkout`; None when
    there is none."""
    try:
        working = raw.read_bytes(f"{checkout}/{OWN}")
    except FileNotFoundError:
        working = None
    with git_files.Repo(checkout) as repo:
        found = git_files.refs(repo)
        base = committed(repo, found)
        if base is None:
            scanned(repo, found)
            return working
        return working if edited(repo, found, base, working) else base[1]


def edited(
    repo: git_files.Repo, found: git_files.Refs, base: Base, working: bytes | None
) -> bool:
    """Whether the checkout is on the base and its working file is the developer's own edit:
    one that git says differs from the local base's committed file, or a deletion of the file
    the local base's commit holds, which leaves no team's file, as the app reads it. Git is not
    asked when the file holds the text that counts without an edit: the answer would not change
    the text."""
    branch, text, mine = base
    if found.head != branch:
        return False
    if working is None:
        return mine is not None
    if working == text:
        return False
    return git_files.hashed(repo) != mine


def committed(repo: git_files.Repo, found: git_files.Refs) -> Base | None:
    """The base that the file of origin's default branch names, with its file; None when
    origin names no default branch or no copy of it holds the file. LookupError when the base
    it names holds no file, or a file that names another base."""
    default = found.default
    first = read(repo, found, default) if default else None
    if default is None or first is None:
        return None
    named = named_base(first[0]) or default
    if named == default:
        return named, *first
    second = read(repo, found, named)
    if second is None:
        raise LookupError(f"{default}'s {OWN} names {named}, which holds none")
    if (named_base(second[0]) or named) != named:
        raise LookupError(f"{default}'s {OWN} names {named}, whose own names another")
    return named, *second


def read(repo: git_files.Repo, found: git_files.Refs, branch: str) -> Read | None:
    """The text of the team's file in the newer copy of `branch`, and, when the checkout is on
    `branch`, the blob's id of its local copy's file; None when the newer copy has none."""
    tip = git_files.newer(repo, found, branch)
    mine = found.local.get(branch) if found.head == branch else None
    answers = answered(repo, (tip, mine))
    chosen = answers.get(tip)
    if chosen is None:
        return None
    own = answers.get(mine)
    return chosen[1], own[0] if own else None


def answered(
    repo: git_files.Repo, tips: tuple[str | None, ...]
) -> dict[str | None, git_files.Found | None]:
    """The team's file in each commit of `tips`, each asked once, by its commit."""
    asked = tuple(dict.fromkeys(tip for tip in tips if tip))
    if not asked:
        return {}
    return dict(zip(asked, git_files.shown(repo, asked), strict=True))


def scanned(repo: git_files.Repo, found: git_files.Refs) -> None:
    """Nothing while no branch but the checked-out one, local or origin's copy, holds a
    committed team's file; LookupError when one does. Every tip is asked, the checked-out
    branch's too, and an answer of "missing" in any of them goes to `absent`, which raises an
    OSError for an object that does not read."""
    tips = every(found)
    if not tips:
        return
    asked = git_files.batch(repo, tips)
    answers = dict(zip(tips, asked, strict=True))
    if any(isinstance(answers[tip], tuple) for tip in others(found)):
        raise LookupError(held(found.default))
    for tip, answer in answers.items():
        if answer is None:
            git_files.absent(repo, tip)


def every(found: git_files.Refs) -> list[str]:
    """The tips of every branch, local and origin's, the checked-out one's too, each once."""
    return sorted({*found.local.values(), *found.origin.values()})


def others(found: git_files.Refs) -> list[str]:
    """The tips of every branch but the checked-out one, local and origin's, each once."""
    branches = (*found.local.items(), *found.origin.items())
    return sorted({tip for name, tip in branches if name != found.head})


def held(default: str | None) -> str:
    """Why the read stops when another branch holds the team's file."""
    if default is None:
        return f"origin names no default branch, and another branch holds {OWN}"
    return f"no copy of {default} holds {OWN}, and another branch does"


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
