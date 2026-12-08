"""Each chart of a `<details>` fold moves to the top level, before the first fold
(`model/asks/fold_charts.py`, criterion 11 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): every other line stays, a fence that never
closes stays where it is, and a `<details>` in code is no fold."""

from lem.model.asks.fold_charts import lifted

CHART = '```mermaid\nflowchart TD\n  A["One"] --> B["Two"]\n```'


def test_criterion_11_the_charts_of_two_folds_go_before_the_first_fold_in_their_order() -> (
    None
):
    second = CHART.replace("Two", "Three")
    text = (
        "Above.\n"
        f"<details>\n<summary>One</summary>\n\n{CHART}\n\nText one.\n\n</details>\n\n"
        f"<details>\n<summary>Two</summary>\n\nText two.\n\n{second}\n\n</details>\n"
    )
    assert lifted(text) == (
        f"Above.\n\n{CHART}\n\n{second}\n\n"
        "<details>\n<summary>One</summary>\n\nText one.\n\n</details>\n\n"
        "<details>\n<summary>Two</summary>\n\nText two.\n\n</details>\n"
    )


def test_an_indented_chart_leaves_its_fold_at_the_top_level() -> None:
    indented = "\n".join(f"   {line}" for line in CHART.splitlines())
    text = f"<details>\n<summary>S</summary>\n\n1. A step.\n\n{indented}\n\n</details>"
    assert lifted(text) == (
        f"{CHART}\n\n<details>\n<summary>S</summary>\n\n1. A step.\n\n</details>"
    )


def test_a_text_with_no_chart_in_a_fold_stays_as_it_is() -> None:
    for text in (
        f"{CHART}\n\n<details>\n<summary>S</summary>\n\nText.\n\n</details>\n",
        "No fold at all.\n",
        f"```\n<details>\n```\n\n{CHART}\n",
        f"Inline `<details>` is text.\n\n{CHART}\n",
        "<details>\n<summary>S</summary>\n\n```mermaid\nflowchart TD\n\n</details>\n",
    ):
        assert lifted(text) == text
