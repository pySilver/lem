"""A decision Lem took after the pull request opened goes into the fold "Decided without a person"
(`app/landing/merge_fold.py`): in place of the fold's own `none`."""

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
