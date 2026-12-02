"""Where the load part stands in a text of criteria: one heading `## The load`, after the
criteria and after `## How it works` when the text has one, up to the next `# ` or `## `
heading (`stages/interview.md`, step 4). A heading inside a code block is an example.
"""

import re

from lem.model.criteria import section
from lem.records.base import Frozen

HEADING = re.compile(r"^## The load\s*$")


class Load(Frozen, frozen=True, kw_only=True):
    """The load part of a text: its body (empty when the part has none; None when the text has
    no part), and why it does not stand where it must, or None."""

    text: str | None = None
    wrong: str | None = None


def headings(rows: section.Rows, code: section.Code) -> list[int]:
    """The lines of each `## The load` heading outside a code block."""
    return [
        index
        for index, row in enumerate(rows)
        if index not in code and HEADING.match(row)
    ]


def load_of(rows: section.Rows, code: section.Code, criteria: int) -> Load:
    """The one load part of `rows`, which must come after line `criteria`, the heading of the
    criteria, and after the heading of How it works when the text has one."""
    after = max(criteria, section.heading(rows, code, section.HOW))
    found = headings(rows, code)
    if not found:
        return Load()
    if len(found) > 1:
        return Load(wrong=f"the text has {len(found)} `## The load` parts, not one")
    if found[0] < after:
        return Load(
            wrong="`## The load` comes before the criteria or before `## How it works`"
        )
    return Load(text=section.part(rows, code, HEADING) or "")
