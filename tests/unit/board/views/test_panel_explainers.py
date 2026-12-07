"""The list Explainers on a task's Overview (criteria 7 and 10 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): every explainer page of the task's
`explainer/` folder, an approval's `KIND-N.html` and a merge's `TIP/explainer.html` of Lem 0.4.26
too, newest first, each with its `<title>` and what it is for, linked to its view over the board."""

import dataclasses
from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views import explainer_titles, previews
from lem.board.views.facts import Stat
from lem.board.views.panel.panel import panel
from lem.model.task.explainer_address import address
from unit.board.views.small import NOW, VIEWER, task, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.explainer import Explainer
    from lem.board.views.world import Seen

TIP = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
VIEW = "/studio/shop/tasks/gift-note/explainer/"


def stat(path: str, minutes: int) -> Stat:
    """The file `path`, written `minutes` before the page's minute."""
    return Stat(path=path, size=100, changed=NOW - timedelta(minutes=minutes))


def listed(seen: Seen) -> tuple[Explainer, ...]:
    """The list Explainers of the Overview of the task `seen`."""
    shown = panel(world(seen), "gift-note", "overview").overview
    assert shown is not None
    return shown.explainers


def test_criterion_7_the_overview_lists_each_explainer_newest_first_with_its_title_and_kind() -> (
    None
):
    stats = (
        stat("explainer/interview-1.html", 50),
        stat("explainer/criteria-1.html", 40),
        stat("explainer/question-1.html", 30),
        stat("explainer/breaker-1.html", 20),
        stat("explainer/plan-1.html", 10),
        stat(f"explainer/{TIP}/explainer.html", 5),
        stat(f"explainer/{TIP}/explainer.json", 5),
        stat("explainer/notes.html", 1),
        stat("explainer/.old/explainer.html", 1),
        stat("explainer-draft/a1b2c3d.html", 1),
        stat("criteria.md", 1),
    )
    titles = (
        ("explainer/criteria-1.html", "The criteria of gift-note-in-export"),
        (f"explainer/{TIP}/explainer.html", "PR #42 · The gift note in the export"),
    )
    seen = replace(task(), stats=stats, titles=titles)
    assert [(one.title, one.kind, one.href) for one in listed(seen)] == [
        (
            "PR #42 · The gift note in the export",
            "merge",
            f"{VIEW}{TIP}/explainer.html",
        ),
        ("plan-1.html", "plan", f"{VIEW}plan-1.html"),
        ("breaker-1.html", "safety stop", f"{VIEW}breaker-1.html"),
        ("question-1.html", "question", f"{VIEW}question-1.html"),
        (
            "The criteria of gift-note-in-export",
            "criteria",
            f"{VIEW}criteria-1.html",
        ),
        ("interview-1.html", "interview", f"{VIEW}interview-1.html"),
    ]


def test_the_address_of_a_row_is_the_one_the_questions_link_to() -> None:
    seen = replace(task(), stats=(stat("explainer/criteria-1.html", 1),))
    (row,) = listed(seen)
    made = address(
        "http://127.0.0.1:4536", "studio", "shop", "gift-note", "criteria-1.html"
    )
    assert f"http://127.0.0.1:4536{row.href}" == made


def test_a_row_opened_under_a_view_goes_back_to_it() -> None:
    seen = replace(task(), stats=(stat("explainer/plan-1.html", 1),))
    viewer = replace(VIEWER, view="waits")
    shown = panel(
        dataclasses.replace(world(seen), viewer=viewer), "gift-note", "overview"
    ).overview
    assert shown is not None
    assert [one.href for one in shown.explainers] == [f"{VIEW}plan-1.html?in=waits"]


def test_a_task_with_no_explainer_page_shows_no_list() -> None:
    stats = (stat("criteria.md", 1), stat("explainer-draft/a1b2c3d.md", 1))
    assert listed(replace(task(), stats=stats)) == ()


def test_the_title_is_the_pages_own_with_its_entities_read_and_its_spaces_one() -> None:
    head = (
        b"<html><head><TITLE lang='en'>\n  Gift note &amp; export\n &lt;2&gt;</TITLE>"
    )
    assert explainer_titles.title_in(head) == "Gift note & export <2>"
    assert explainer_titles.title_in(b"<html><head><title> </title>") is None
    assert explainer_titles.title_in(b"<html><body>no title</body>") is None


def test_criterion_10_the_overview_reads_the_title_of_each_page_of_both_forms(
    tmp_path: Path,
) -> None:
    where = tmp_path / "gift-note"
    (where / "explainer" / TIP).mkdir(parents=True)
    pages = {
        "explainer/criteria-1.html": "<title>The criteria</title>",
        f"explainer/{TIP}/explainer.html": "<title>The merge of 0.4.26</title>",
        f"explainer/{TIP}/explainer.json": '{"tip": "x", "title": "<title>no</title>"}',
        "explainer/notes.html": "<title>No explainer</title>",
        "task.md": "<title>No page</title>",
    }
    for name, text in pages.items():
        (where / name).write_text(text, encoding="utf-8")
    viewer = replace(VIEWER, task="gift-note", tab="overview")
    seen = previews.read(task(), viewer, where, tmp_path / "worktree")
    assert seen.titles == (
        (f"explainer/{TIP}/explainer.html", "The merge of 0.4.26"),
        ("explainer/criteria-1.html", "The criteria"),
    )
    assert sorted((one.title, one.kind) for one in listed(seen)) == [
        ("The criteria", "criteria"),
        ("The merge of 0.4.26", "merge"),
    ]
    other = previews.read(task(), replace(viewer, tab="criteria"), where, tmp_path)
    assert other.titles == ()
