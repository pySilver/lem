"""The lines of the items in the pull request (`app/landing/pr_placed.py`): a notes line that
takes the place of the step's line of an item ends as that line ended, with Jev's score, with
why Jev was not asked, or with nothing when Jev did not read the item; a notes line Jev read
keeps its own word (task notes-line-keeps-jev-score, 2026-12-07)."""

from lem.app.landing import pr_outside, pr_placed, propose_marks
from lem.model.landing.propose_facts import Filing
from lem.model.landing.propose_lines import FILED, NOT_WORTH
from lem.records.landing.review import JevRead
from unit.landing.worlds import world

STALE = "docs/backlog/the-notes-keep-a-stale-link.md"
OLD = "docs/backlog/an-old-comment-names-a-gone-flag.md"
NOTES = f"- `{STALE}`, worth: no, filed by the polish pass"


def read_at(score: float | None = None, why: str | None = None) -> JevRead:
    """Jev's read of an item: a score, or why it was not asked."""
    return JevRead(key="a digest", at=world().now, score=score, not_asked=why)


def step_line(path: str, said: JevRead | None) -> str:
    """The step's line of an item with `worth: no`, its title ended with Jev's word."""
    words = {path: said} if said else {}
    item = Filing(path=path, title="a title", worth="no")
    return pr_outside.filing_line(propose_marks.titled(item, words))


def placed_under_the_bar(*notes: str, steps: tuple[str, ...]) -> tuple[str, ...]:
    """The lines under `## Filed as not worth it` once the notes' lines are put."""
    own = {FILED: (), NOT_WORTH: notes}
    lines = pr_placed.placed(own, {FILED: [], NOT_WORTH: list(steps)})
    return lines[NOT_WORTH]


def test_a_notes_line_in_an_items_place_keeps_jevs_score() -> None:
    step = step_line(STALE, read_at(score=0.30))
    assert step.endswith("; Jev: 0.30")
    assert placed_under_the_bar(NOTES, steps=(step,)) == (f"{NOTES}; Jev: 0.30",)


def test_a_notes_line_in_an_items_place_keeps_why_jev_was_not_asked() -> None:
    step = step_line(STALE, read_at(why="no key for Jev"))
    assert placed_under_the_bar(NOTES, steps=(step,)) == (
        f"{NOTES}; Jev: not asked (no key for Jev)",
    )


def test_a_notes_line_in_the_place_of_an_item_jev_did_not_read_ends_as_it_is() -> None:
    assert placed_under_the_bar(NOTES, steps=(step_line(STALE, None),)) == (NOTES,)


def test_a_notes_line_jev_read_keeps_its_own_word_and_gets_no_second() -> None:
    step = step_line(STALE, read_at(score=0.30))
    own = propose_marks.ended(NOTES, {NOTES: read_at(score=0.10)})
    assert own == f"{NOTES}; Jev: 0.10"
    assert placed_under_the_bar(own, steps=(step,)) == (own,)


def test_other_lines_keep_what_they_show() -> None:
    stale = step_line(STALE, read_at(score=0.30))
    old = step_line(OLD, read_at(score=0.20))
    both = f"- `{STALE}` and `{OLD}`, both under the bar"
    again = f"- `{STALE}` again"
    alone = "- a line that names no item"
    assert placed_under_the_bar(alone, both, again, steps=(stale, old)) == (
        alone,
        f"{both}; Jev: 0.30",
        old,
        again,
    )
