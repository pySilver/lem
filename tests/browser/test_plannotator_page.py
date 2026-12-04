"""A real Plannotator page in a browser: the port's adapter opens an annotate page for a document
with one `:::question` of options A and B, a person picks B and sends, and the port reads B in
the answer (criterion 9 of docs/plans/2026-12-03-plannotator-port.md).

The page is the installed `plannotator`, which Lem needs (decision 5 of the plan): with no
`plannotator` on the PATH the open is a refusal, and the case fails with its fix. The program reads
and writes only the case's own data folder, and reports no use and no ping. The page ends in the
case: its send ends it, and the teardown stops it when the case failed before the send.
"""

import os
import re
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from lem.adapters.plannotator import PlannotatorCli
from lem.ports.plannotator import PageFile
from lem.ports.plannotator_pages import Annotated

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from browser.conftest import OpenWindow
    from lem.ports.plannotator import Page

QUESTION = "Which page should the owner see?"
DOCUMENT = f"""# Which page

:::question
{QUESTION}

The page shows one answer.

- [ ] A
- [ ] B
:::
"""
# How long the case waits for the page's program to print the decision and exit, in seconds (an
# unmeasured estimate; it took under one second in the runs of 2026-12-03).
END_WAIT = 10
# Where Plannotator 0.29.17 puts the answers in the feedback: a section of its own, one heading
# for each question with its line in the document, then its answer.
ANSWERS = "## Answers to your questions"
PICKED_B = re.compile(rf"### Q1\. {re.escape(QUESTION)} \(line \d+\)\nAnswer: B\n")


@pytest.fixture
def plannotator(tmp_path: Path) -> PlannotatorCli:
    """The port's adapter, with no `PLANNOTATOR_` variable of the shell but a data folder of the
    case's own, and no usage report and no daily ping."""
    kept = {
        name: word
        for name, word in os.environ.items()
        if not name.startswith("PLANNOTATOR_")
    }
    environ = {
        **kept,
        "PLANNOTATOR_DATA_DIR": str(tmp_path / "plannotator"),
        "DO_NOT_TRACK": "1",
        "NO_ANON_PING": "1",
    }
    return PlannotatorCli(checkout=tmp_path, environ=environ)


@pytest.fixture
def page(plannotator: PlannotatorCli, tmp_path: Path) -> Iterator[Page]:
    """An annotate page for the question, stopped at the end of the case whatever it did."""
    opened = plannotator.annotate(
        PageFile(folder=str(tmp_path / "pages"), name="question"),
        DOCUMENT,
        tailscale=False,
    )
    try:
        yield opened
    finally:
        plannotator.stop(opened)


def test_a_person_picks_b_on_a_real_page_and_the_port_reads_b(
    window: OpenWindow, plannotator: PlannotatorCli, page: Page
) -> None:
    tab = window().new_page()
    tab.goto(page.url)
    # A fresh browser gets Plannotator's first-visit dialogs, one after the other: the choice of
    # how plans look, then the news of its other tools. A person closes each with its button, and
    # so does the case.
    tab.get_by_role("dialog").get_by_role("button", name="Continue").click()
    tab.get_by_role("dialog").get_by_role("button", name="Got it").click()
    expect(tab.get_by_role("dialog")).to_have_count(0)
    choices = tab.get_by_role("radiogroup", name=QUESTION)
    expect(choices.get_by_role("radio")).to_have_count(2)
    expect(choices.get_by_role("radio", name="A", exact=True)).to_be_visible()
    choices.get_by_role("radio", name="B", exact=True).check()
    tab.get_by_role("button", name="Send Feedback").click()
    end = plannotator.annotated(page, END_WAIT)
    assert isinstance(end, Annotated), end
    answers = end.feedback.partition(ANSWERS)[2]
    assert PICKED_B.search(answers), end.feedback
