"""What the tests of a stop for the owner share (task 3 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): the explainer page of a stop, kept as
`lem task explainer` keeps it, the skill that makes it where Claude Code reads it, and a breaker's
document with its handoff."""

from typing import TYPE_CHECKING

from fakes.command import lem
from lem.store import places
from unit.task.spaces import result

if TYPE_CHECKING:
    from pathlib import Path

SKILL = "plannotator-visual-explainer"
PAGE = """<!DOCTYPE html>
<html lang="en">
<head><title>The stop of the task</title></head>
<body><main><h1>The stop</h1></main></body>
</html>
"""
MARKDOWN = "# The stop of the task\n"
DOCUMENT = """# The next step deletes the old price table

## Today and after

**Today**:

1. Order 1042 is priced.
2. The shop reads the old price table.

**After**:

1. Order 1042 is priced.
2. The old price table is gone.

## The case that broke

1. The build drops the table price_old.
2. The report of last year reads it.

```mermaid
flowchart TD
  A["The next step"] --> B["price_old is gone"]
```

## The root cause

The plan moves every price to the new table.

## The options

| | A: keep | B: drop |
| --- | --- | --- |
| Sees | old | new |

## The recommendation

A: keep.

## The assumptions

- Nothing else reads the old table.
"""
HANDOFF = "## Settled\n\n- prices\n"


def page(where: places.Workspace, slug: str, kind: str) -> str:
    """The explainer page of `kind` the lead made for the task `slug`, kept by `lem task
    explainer`: the name it printed."""
    drafts = where.checkout.parent / "drafts"
    drafts.mkdir(parents=True, exist_ok=True)
    html, text = drafts / "page.html", drafts / "page.md"
    html.write_text(PAGE, encoding="utf-8")
    text.write_text(MARKDOWN, encoding="utf-8")
    words = ("task", "explainer", slug, "--kind", kind)
    ran = lem(*words, "--page", str(html), "--markdown", str(text), cwd=where.checkout)
    assert ran.code == 0, ran
    name = result(ran)["name"]
    assert isinstance(name, str)
    return name


def installed(where: places.Workspace) -> Path:
    """The skill that makes the page, in the repository's own skills folder, where Claude Code
    reads it."""
    path = where.checkout / ".claude" / "skills" / SKILL / "SKILL.md"
    path.parent.mkdir(parents=True)
    path.write_text("---\nname: plannotator-visual-explainer\n---\n", encoding="utf-8")
    return path


def documents(where: places.Workspace, slug: str) -> Path:
    """The breaker's document and the handoff in the task's folder; the folder."""
    folder = places.task_folder(where.state, slug)
    (folder / "breaker.md").write_text(DOCUMENT, encoding="utf-8")
    (folder / "handoff.md").write_text(HANDOFF, encoding="utf-8")
    return folder
