"""The story of a decision, folded after its line in the pull request's text, which the forge
draws (`main:land.folded_stories`, `story_lines`, `chart_lines`): its case with how it is known,
its cause and its chart, for each decision that has a case or a chart (`pr_folds.py`)."""

from types import MappingProxyType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.records.decisions import Taken

KNOWN = MappingProxyType(
    {"reproduced": "reproduced", "derived": "derived from the code, not run"}
)
# The longest text of a decision's summary in the pull request, in characters: one line at
# the width of a laptop's window. A guess, not a measurement.
CELL = 80


def one_line(text: str) -> str:
    """A text in one line of at most `CELL` characters, cut at a word, with an ellipsis."""
    flat = " ".join(text.split())
    if len(flat) <= CELL:
        return flat
    cut = flat[:CELL].rsplit(" ", 1)[0]
    return f"{cut.rstrip(',;:.')}…"


def story_lines(decision: Taken) -> Lines:
    """A decision's story folded: its summary, the case with how it is known, the cause,
    and its chart as a fenced mermaid block."""
    summary = f"Decision {decision.id}, its story: {one_line(decision.what)}"
    found = ["", f"<details><summary>{summary}</summary>", ""]
    story = decision.story
    if story is not None:
        known = KNOWN[story.case_was]
        found.extend((f"**The case** ({known}):", "", *story.case, ""))
        found.extend((f"**Why it could happen:** {story.cause}", ""))
    if decision.chart:
        found.extend(("```mermaid", *decision.chart.splitlines(), "```", ""))
    return (*found, "</details>")
