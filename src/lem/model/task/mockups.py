"""The versions of a task's mockup and the one the owner approved (task 4 of the plan
`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`).

A version is `mockup-N.html` at the top of the task's folder, N from 1. It is no explainer page:
`explainers.KINDS` stays as it is, since the release before parses only those kinds. His "it is
right" writes one line into the task's `directions.md`, ``The approved mockup: `mockup-2.html`
(his "it is right")``, a name relative to the task's folder (`skills/lem/stages/mockup.md`).
`approved` reads that line, and three readers take it: the cleanup keeps the file it names
(`app/retention/named.py`), the split copies it into each part's folder
(`app/tasks/split_files.py`), and a resume carries it into the new task's folder
(`app/tasks/carry.py`).
"""

import re

# The file that names the approved version, at the top of the task's folder.
DIRECTIONS = "directions.md"
# A version's file name at the top of the task's folder.
NAMED = re.compile(r"mockup-(?P<number>[1-9][0-9]*)[.]html")
# The line of `directions.md` that names the approved version, as a bullet of the file's list or
# on its own: a bare name of that form, so it names no file outside the folder's top.
APPROVED = re.compile(
    r"^(?:[-*] )?The approved mockup: `(?P<name>mockup-[1-9][0-9]*[.]html)`",
    re.MULTILINE,
)


def number_of(name: str) -> int | None:
    """The number of the version whose file name is `name`, or None for a name of no version."""
    found = NAMED.fullmatch(name)
    if found is None:
        return None
    return int(found["number"])


def approved(text: str) -> str | None:
    """The file name of the approved version that the text of `directions.md` names, or None;
    of two such lines the last, since `directions.md` takes each direction as a new line and
    rewrites none."""
    found = APPROVED.findall(text)
    if not found:
        return None
    return found[-1]
