"""A decision Lem took after the pull request opened goes into the fold "Decided without a person"
(`app/landing/merge_fold.py`): in place of the fold's own `none`, else before the fold's own
`</details>`, never in place of a `none` of an earlier decision's story, and never before a
`</details>` inside a code fence of the build's notes (review 2 of explainer-at-each-approval,
should 1 and nit 2)."""

from lem.app.landing import merge_fold, pr_folds

LATER = "- Decision 3, by Lem: Sort the export by date? Yes."


def test_a_later_decision_takes_the_place_of_the_folds_own_none() -> None:
    rows = [merge_fold.OPENING, "", pr_folds.NONE, "", pr_folds.CLOSE]
    assert merge_fold.placed(rows, LATER).splitlines() == [
        merge_fold.OPENING,
        "",
        LATER,
        "",
        pr_folds.CLOSE,
    ]


def test_a_none_inside_an_earlier_decisions_story_stays() -> None:
    story = [
        "- Decision 1, by Lem: Keep the empty cell? Yes.",
        "<details><summary>Decision 1, its story: Keep the empty cell?</summary>",
        "",
        "```",
        pr_folds.NONE,
        "```",
        "",
        pr_folds.CLOSE,
    ]
    rows = [merge_fold.OPENING, "", *story, "", pr_folds.CLOSE]
    placed = merge_fold.placed(rows, LATER).splitlines()
    assert placed[: len(story) + 2] == [merge_fold.OPENING, "", *story]
    assert placed[-3:] == [LATER, "", pr_folds.CLOSE]


def test_a_close_inside_a_code_fence_of_the_notes_closes_no_fold() -> None:
    notes = [pr_folds.FROM_NOTES, "", "```html", pr_folds.CLOSE, "```"]
    rows = [
        merge_fold.OPENING,
        "",
        "- Decision 1, by Lem: Keep the empty cell? Yes.",
        "",
        *notes,
        "",
        pr_folds.CLOSE,
        "",
        "## Checks",
    ]
    placed = merge_fold.placed(rows, LATER).splitlines()
    end = placed.index("## Checks")
    assert placed[end - 4 : end] == [LATER, "", pr_folds.CLOSE, ""]
    assert placed.index(LATER) > placed.index("```html")
