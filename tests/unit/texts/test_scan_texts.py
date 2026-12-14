"""The scan's stage (`stages/scan.md`), against the plan of 2026-12-08 (`docs/plans/2026-12-08-global-scan-
across-projects.md`, task 3, criteria 1 to 5 as texts).

The stage files a cause that comes back as one proposal for that cause, never one for each
repository: the code counts each finding's sessions alone and joins no findings, so the stage's
words are what keeps a cause seen in two repositories from becoming two findings.

A real scan is what tests how an agent follows the text.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCAN = "skills/lem/stages/scan.md"


def raw(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def text(name: str) -> str:
    """A text of the repository, as one line with its bold marks gone, so that a sentence wrapped
    over two lines is found."""
    return " ".join(raw(name).replace("**", "").split())


def part(name: str, start: str, end: str) -> str:
    """The text of `name` from `start` up to `end`."""
    whole = text(name)
    begin = whole.index(start)
    return whole[begin : whole.index(end, begin)]


def test_the_stage_looks_for_what_came_back_and_names_a_filed_cause() -> None:
    looks = part(SCAN, "3. What it looks for", "4. End the run")
    for sought in (
        "a correction the owner gave again",
        "a step that failed the same way in two tasks",
        "a review finding that repeats",
        "a held finding that a session of this run shows again: name it in `same_as`",
    ):
        assert sought in looks
    assert "one proposal for one cause, never one for each repository" in looks
    assert (
        "stays in the report, since that cause waits for the owner's pick or its item waits"
        in looks
    )
    assert "with `new_fact`, the fact the reviewer's reason did not know" in looks
