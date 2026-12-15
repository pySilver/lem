"""The night's candidates (`stages/night.md`, step 2) against the owner's ruling on Lem's agreed
paths (`docs/rulings/rulings.md`): the backlog item his Keep writes is one he starts as a task, so
the night leaves it out, and still takes an item a builder filed. His Keep writes its item into
`docs/backlog` beside the builders' items (`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`,
decision 4), and only its head's `proposals` tells the two apart.

No code chooses the night's candidates: the night's agent reads the text. A real night is what
tests how an agent follows it.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def text(name: str) -> str:
    """A text of the repository, as one line with its bold marks gone, so that a sentence wrapped
    over two lines is found."""
    found = (ROOT / name).read_text(encoding="utf-8")
    return " ".join(found.replace("**", "").split())


def candidates() -> str:
    """Step 2 of the night, the candidates, up to step 3."""
    night = text("skills/lem/stages/night.md")
    return night.partition(" 2. The candidates.")[2].partition(" 3. One at a time")[0]


def item_format() -> str:
    """The item format of rule 6 of the builder's file, which every item a builder files takes."""
    builder = text("agents/lem-builder.md")
    rule = builder.partition("The item format, for a builder that files:")[2]
    return rule.partition(" 7. ")[0]


def test_the_night_leaves_out_a_kept_item_and_still_takes_a_builders_later_item() -> (
    None
):
    step = candidates()
    assert (
        "Never an item his Keep in a review wrote either, whose head names its `proposals`: "
        "it waits for the owner's start" in step
    )
    # A builder's item has no `proposals` in its head, so the rule above never reaches it.
    assert "`worth: later`" in item_format()
    assert "proposals" not in item_format()
    # By its worth the night leaves out only an item decided against: `worth: later` stays in.
    assert "Leave out an item that is decided against (`worth: no`)" in step
    assert "worth: later" not in step
