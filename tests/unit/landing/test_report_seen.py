"""The lines of a task's `report.md` that the review's read gives Jev (`app/landing/jev_items.py`,
`seen_entries`), the input of must-fix 1 of review 1 of under-bar-defects-get-no-file: a polish
pass writes its list as `### Seen, not filed` under `## The polish pass`, and its line called
under the bar is read as the fast track's `## Seen, not filed` line is."""

from typing import TYPE_CHECKING

from lem.app.landing import jev_items

if TYPE_CHECKING:
    from pathlib import Path

BADGE = "- `src/lem/board/views/panel.py:badge`: the badge has no title; under: only a screen reader meets it"
REPORT = f"""# Report

## The polish pass

### Fixed on the way

none

### Seen, not filed

{BADGE}

### Filed in the backlog

none

## Next

- `src/lem/board/views/head.py:title`: the tooltip repeats the column name; under: a note, not a list
"""


def test_a_polish_pass_line_under_a_third_level_heading_is_read(tmp_path: Path) -> None:
    (tmp_path / "report.md").write_text(REPORT, encoding="utf-8")
    assert jev_items.seen_entries(tmp_path, "fix-board-tooltip") == ((BADGE,),)
