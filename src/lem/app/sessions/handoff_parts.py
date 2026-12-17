"""The five required parts of `handoff.md` under their headings, and the files its last part
names (`templates/handoff.md`, `session.handoff_form` on `main`).

`## Changed files` takes the lines sessions write: one or more paths in backquotes (or one bare
path), a colon and their one status; a line that names the commits of the committed work; or
`none`, with or without a reason, alone in the part. In the transcripts of 2026-11-27 to
2026-12-05, 30 of 133 checks refused a line of this part, and about 28 of its 29 distinct
lines were of the first two kinds (an agent's scan, 2026-12-06)."""

import itertools
import re

from lem.records.base import Frozen

# A line of `## Changed files` that names files: what it names (paths in backquotes, words
# beside them, or one bare path), a colon outside the backquotes, and the one status.
CHANGED = re.compile(r"[-*]\s+(?P<what>(?:`[^`]*`|[^`:])+):\s*(?P<status>\S.*)")
QUOTED = re.compile(r"`([^`]+)`")
# One bare path, the whole of what a line names.
BARE = re.compile(r"\A[^\s`]+\Z")
# A line of the list that names a commit: an id of 7 to 40 hex digits, one of them a number.
LISTED = re.compile(r"[-*]\s+\S.*")
COMMIT = re.compile(r"\b(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}\b")
NONE = re.compile(r"(?:[-*]\s+)?none\b.*", re.IGNORECASE)
# The required parts of the form, each by its heading in lower case and as written.
PARTS = (
    ("settled", "Settled"),
    ("open", "Open"),
    ("next step", "Next step"),
    ("failed", "Failed"),
    ("changed files", "Changed files"),
)
CHANGED_FILES = "changed files"


type Lacking = tuple[list[str], tuple["Changed", ...]]


class Changed(Frozen, frozen=True, kw_only=True):
    """A changed file the handoff names, and its status."""

    path: str
    status: str


def lacking(parts: list[str]) -> Lacking:
    """The headings of the form with no words under them in `parts` (the titles and bodies of
    the headings in turn), with the lines of `## Changed files` that name no file, no commit
    and no `none`; and the changed files."""
    bodies = bodies_of(parts)
    lacks = missing(bodies)
    wrong, changed = changed_of(bodies.get(CHANGED_FILES, ""))
    if wrong:
        lacks.append(
            "on each line of ## Changed files, files and their status (`PATH`, `PATH`: "
            "STATUS), the commits of the committed work, or `none`, and these lines name "
            f"none of them: {wrong}"
        )
    return lacks, changed


def missing(bodies: dict[str, str]) -> list[str]:
    """The headings of the parts with no words under them."""
    return [f"## {title}" for key, title in PARTS if key not in bodies]


def bodies_of(parts: list[str]) -> dict[str, str]:
    """Each heading in lower case, and the words under it, for the headings with words."""
    pairs = itertools.batched(parts, 2, strict=True)
    return {key_of(title): body for title, body in pairs if body.strip()}


def key_of(title: str) -> str:
    """A heading in lower case, its words joined by one space."""
    return " ".join(title.lower().split())


def changed_of(body: str) -> tuple[str, tuple[Changed, ...]]:
    """The lines of `## Changed files` that name no file, no commit and no `none`, joined, and
    the changed files; none for a part that says `none`."""
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    if len(lines) == 1 and NONE.fullmatch(lines[0]):
        return "", ()
    read = tuple(map(changed_line, lines))
    wrong = "; ".join(one for one in read if isinstance(one, str))
    named = (one for one in read if not isinstance(one, str))
    return wrong, tuple(itertools.chain.from_iterable(named))


def changed_line(line: str) -> tuple[Changed, ...] | str:
    """The changed files a line names, each path in backquotes (or its one bare path) with the
    line's one status; none for a line that names the committed work by its commits; or the
    line as it is quoted for a refusal."""
    found = CHANGED.fullmatch(line)
    what = found["what"].strip() if found else ""
    paths = QUOTED.findall(what) or BARE.findall(what)
    if found and paths:
        status = found["status"].strip()
        return tuple(Changed(path=path, status=status) for path in paths)
    if LISTED.fullmatch(line) and COMMIT.search(line):
        return ()
    return repr(line)
