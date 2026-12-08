"""A label of a breaker's option that holds a dash keeps its option (review 1, M1, of
explainer-at-each-approval): the Inbox cuts a choice at its first dash, so the option's label is
the words before it, and the recommendation still finds that option by its letter."""

from lem.model.decisions.options import options_of, recommended

OPTIONS = (
    "| | A: Keep the test — report its time | B: Delete the test |",
    "|---|---|---|",
    "",
    "- **A: Keep the test — report its time** leads to x.",
    "- **B: Delete the test** leads to y.",
)
RECOMMENDATION = (
    "> **A: Keep the test — report its time.** Because the time is the measure.",
)


def test_a_head_with_a_dash_keeps_its_option_cut_where_the_inbox_cuts_it() -> None:
    assert options_of(OPTIONS) == ("A: Keep the test", "B: Delete the test")


def test_a_list_with_no_table_keeps_the_option_whose_bold_label_holds_a_dash() -> None:
    assert options_of(OPTIONS[3:]) == ("A: Keep the test", "B: Delete the test")


def test_a_recommendation_with_a_dash_names_its_option_by_the_cut_label() -> None:
    said = recommended(RECOMMENDATION, options_of(OPTIONS))
    assert said is not None
    assert said.label == "A: Keep the test"
    assert said.why == "Because the time is the measure."


def test_each_dash_the_inbox_cuts_at_cuts_the_label() -> None:
    for dash in (" — ", " – ", " - "):
        head = f"| A: Keep it{dash}as a measure | B: Delete it |"
        assert options_of((head,)) == ("A: Keep it", "B: Delete it")
