"""The explainer page of an approval, kept in the task (task 1 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): `lem task explainer` folds the page's
Markdown version into it and writes it whole as `explainer/KIND-N.html`, with the next free number
of its kind, and says its name, its absolute path and the board's addresses of it; it refuses a
page that is no HTML, a page with no `</body>`, an empty Markdown version and a task that is not
here, and writes nothing then.

Criterion 6: the Markdown goes in and comes out word for word, with `\\r\\n` line ends, a first
blank line, `<`, `&` and `</textarea>` in it, and a second fold of the same page replaces only what
is between the markers; `lem task explainer SLUG --read NAME` gives an agent the Markdown of a page
of the task, of an approval or of a pull request, and refuses a page with none, a page that is not
there and a name of no page."""

import os
from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.served import HOST, URL, served
from lem.app.tasks import explainer_draft
from lem.app.tasks import explainers as explainers_app
from lem.kernel import files
from lem.model.task import explainer_address, explainer_fold, explainers
from lem.store import places
from unit.task.spaces import made, refusal, result, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.command import Ran

SLUG = "gift-note-in-export"
PAGE = """<!DOCTYPE html>
<html lang="en">
<head><title>The criteria of gift-note-in-export</title></head>
<body>
<main><h1>The criteria</h1></main>
</body>
</html>
"""
MARKDOWN = "# The criteria of gift-note-in-export\n\nA note < 200 & no tags.\n"
CASES = {
    "plain": MARKDOWN,
    "crlf line ends": "# Title\r\n\r\nOne line.\r\n",
    "a first blank line": "\n# Title\n",
    "less than and ampersand": "a < b && c > d; &amp; stays &amp;\n",
    "a closing textarea": "close </textarea> here, and <!-- /lem:markdown --> too\n",
    "quotes": "\"double\" and 'single'\n",
}


def drafts(
    folder: Path, page: str = PAGE, markdown: str = MARKDOWN
) -> tuple[Path, Path]:
    """The skill's two drafts in a folder of the session's, outside the task's folder."""
    folder.mkdir(parents=True, exist_ok=True)
    html, text = folder / "draft.html", folder / "draft.md"
    html.write_bytes(page.encode("utf-8"))
    text.write_bytes(markdown.encode("utf-8"))
    return html, text


def placed(kind: str, html: Path, text: Path) -> tuple[str, ...]:
    """The words of `lem task explainer`."""
    return (
        "task",
        "explainer",
        SLUG,
        "--kind",
        kind,
        "--page",
        str(html),
        "--markdown",
        str(text),
    )


def explainer_folder(where: places.Workspace) -> Path:
    """The task's `explainer/` folder."""
    return places.task_folder(where.state, SLUG) / "explainer"


@pytest.mark.parametrize("markdown", list(CASES.values()), ids=list(CASES))
def test_criterion_6_the_markdown_comes_back_word_for_word(markdown: str) -> None:
    page = explainer_fold.folded(PAGE, markdown)
    assert explainer_fold.markdown_of(page) == markdown
    assert page.count(explainer_fold.CLOSE) == 1
    assert page.count(explainer_fold.END) == 1
    assert page.index(explainer_fold.END) < page.index("</body>")


def test_criterion_6_the_fold_is_a_closed_details_with_a_read_only_textarea() -> None:
    page = explainer_fold.folded(PAGE, MARKDOWN)
    start = page.index(explainer_fold.START)
    assert page[:start] == PAGE[: PAGE.index("</body>")]
    fold = page[start : page.index(explainer_fold.END)]
    assert '<details class="lem-markdown">' in fold
    assert "<details open" not in fold
    assert '<textarea readonly spellcheck="false">\n' in fold
    assert "# The criteria of gift-note-in-export" in fold
    assert "&lt; 200 &amp; no tags." in fold


def test_criterion_6_a_second_fold_replaces_only_what_is_between_the_markers() -> None:
    first = explainer_fold.folded(PAGE, MARKDOWN)
    second = explainer_fold.folded(first, "# Another text\n")
    assert explainer_fold.markdown_of(second) == "# Another text\n"
    assert second.count(explainer_fold.START) == 1
    assert second == explainer_fold.folded(PAGE, "# Another text\n")


def test_a_page_with_no_fold_holds_no_markdown() -> None:
    assert explainer_fold.markdown_of(PAGE) is None


@pytest.mark.parametrize(
    ("page", "markdown", "why"),
    [
        ("# Not a page\n</body>", MARKDOWN, explainer_fold.NOT_HTML),
        ("<!DOCTYPE html><html><body><p>open", MARKDOWN, explainer_fold.NO_BODY_END),
        (PAGE, "", explainer_fold.EMPTY),
        (PAGE, " \n\n", explainer_fold.EMPTY),
    ],
    ids=["no html", "no body end", "empty markdown", "blank markdown"],
)
def test_a_page_it_cannot_take_says_why(page: str, markdown: str, why: str) -> None:
    assert explainer_fold.fault(page, markdown) == why


@pytest.mark.parametrize(
    "start", ["<html>", "<!doctype html>", "\ufeff  <!DOCTYPE HTML>\n<html>"]
)
def test_a_page_may_open_with_its_doctype_or_its_html_tag(start: str) -> None:
    page = f"{start}<body></body></html>"
    assert explainer_fold.fault(page, MARKDOWN) is None


def test_the_next_free_number_is_of_its_own_kind() -> None:
    names = ("criteria-1.html", "criteria-3.html", "breaker-1.html", "notes.md")
    assert explainers.next_number(names, "criteria") == 4
    assert explainers.next_number(names, "breaker") == 2
    assert explainers.next_number(names, "plan") == 1
    assert explainers.parsed("criteria-01.html") is None
    assert explainers.parsed("breaker-2.html") == ("breaker", 2)


def test_the_board_address_is_one_pure_function() -> None:
    found = explainer_address.address(
        "http://127.0.0.1:4537/", "studio", "shop one", SLUG, "criteria-1.html"
    )
    assert found == (
        "http://127.0.0.1:4537/studio/shop%20one/tasks/gift-note-in-export/explainer/"
        "criteria-1.html"
    )
    tip = explainer_address.address(
        "https://mac.ts.net", "studio", "shop", SLUG, "a1b2/explainer.html"
    )
    assert tip == (
        "https://mac.ts.net/studio/shop/tasks/gift-note-in-export/explainer/a1b2/explainer.html"
    )


def test_the_tailnet_address_only_while_the_door_is_open() -> None:
    bases = explainer_address.Bases(local=URL, host=HOST, workspace="shop")
    shown = explainer_address.addresses(bases, SLUG, "plan-1.html")
    assert shown.tailnet is None
    assert shown.local.startswith(f"{URL}{HOST}/shop/tasks/{SLUG}/explainer/")
    door = explainer_address.Bases(
        local=URL, tailnet="https://mac.ts.net/", host=HOST, workspace="shop"
    )
    assert explainer_address.addresses(door, SLUG, "plan-1.html").tailnet == (
        f"https://mac.ts.net/{HOST}/shop/tasks/{SLUG}/explainer/plan-1.html"
    )


def test_a_taken_name_is_never_written_over(tmp_path: Path) -> None:
    path = tmp_path / "criteria-1.html"
    assert files.write_new(path, b"first")
    assert not files.write_new(path, b"second")
    assert path.read_bytes() == b"first"
    assert sorted(child.name for child in tmp_path.iterdir()) == ["criteria-1.html"]


def test_the_command_keeps_the_page_and_says_its_name_path_and_board_address(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG)
    board = served(where.checkout)
    html, text = drafts(tmp_path / "session")
    ran = lem(*placed("criteria", html, text), cwd=where.checkout)
    said = result(ran)
    path = explainer_folder(where) / "criteria-1.html"
    assert said == {
        "name": "criteria-1.html",
        "kind": "criteria",
        "path": str(path),
        "board": f"{board}/tasks/{SLUG}/explainer/criteria-1.html",
    }
    assert explainer_draft.markdown_in(path) == MARKDOWN
    assert path.read_text(encoding="utf-8").startswith("<!DOCTYPE html>")
    again = result(lem(*placed("criteria", html, text), cwd=where.checkout))
    assert again["name"] == "criteria-2.html"
    stop = result(lem(*placed("breaker", html, text), cwd=where.checkout))
    assert stop["name"] == "breaker-1.html"


def test_the_command_keeps_line_ends_and_says_no_address_with_no_board(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG)
    markdown = "\n# The plan\r\n\r\na < b & c </textarea>\r\n"
    html, text = drafts(tmp_path / "session", markdown=markdown)
    alone = {**os.environ, "XDG_CONFIG_HOME": str(tmp_path / "no-board")}
    said = result(lem(*placed("plan", html, text), cwd=where.checkout, env=alone))
    assert "board" not in said
    assert (
        explainer_draft.markdown_in(explainer_folder(where) / "plan-1.html") == markdown
    )


@pytest.mark.parametrize(
    ("page", "markdown", "why"),
    [
        ("# Not a page\n", MARKDOWN, explainer_fold.NOT_HTML),
        ("<html><body><p>open</p>", MARKDOWN, explainer_fold.NO_BODY_END),
        (PAGE, "", explainer_fold.EMPTY),
    ],
    ids=["no html", "no body end", "empty markdown"],
)
def test_the_command_refuses_a_draft_it_cannot_take_and_writes_nothing(
    tmp_path: Path, page: str, markdown: str, why: str
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG)
    html, text = drafts(tmp_path / "session", page, markdown)
    refused = refusal(lem(*placed("question", html, text), cwd=where.checkout))
    assert refused["code"] == explainer_draft.CODE
    assert refused["why"].endswith(why)
    assert not explainer_folder(where).exists()


def test_the_command_refuses_a_missing_draft_and_a_task_that_is_not_here(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    html, text = drafts(tmp_path / "session")
    assert (
        refusal(lem(*placed("interview", html, text), cwd=where.checkout))["code"]
        == "no-task"
    )
    made(where, SLUG)
    gone = tmp_path / "session" / "gone.md"
    refused = refusal(lem(*placed("interview", html, gone), cwd=where.checkout))
    assert refused["code"] == explainer_draft.CODE
    assert not explainer_folder(where).exists()


def test_the_command_takes_only_the_kinds_of_approval(tmp_path: Path) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG)
    html, text = drafts(tmp_path / "session")
    ran = lem(*placed("merge", html, text), cwd=where.checkout)
    assert ran.code == 2, ran


def read_back(where: places.Workspace, name: str) -> Ran:
    """The run of `lem task explainer SLUG --read NAME` in the workspace `where`."""
    return lem("task", "explainer", SLUG, "--read", name, cwd=where.checkout)


def test_criterion_6_the_command_reads_the_markdown_of_a_page_back_word_for_word(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG)
    markdown = CASES["a closing textarea"]
    html, text = drafts(tmp_path / "session", markdown=markdown)
    lem(*placed("criteria", html, text), cwd=where.checkout)
    said = result(read_back(where, "criteria-1.html"))
    path = explainer_folder(where) / "criteria-1.html"
    assert said == {"name": "criteria-1.html", "path": str(path), "markdown": markdown}


def test_the_command_reads_the_markdown_of_the_page_of_a_pull_request(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG)
    name = f"{'a' * 40}/explainer.html"
    page = explainer_folder(where) / name
    page.parent.mkdir(parents=True)
    page.write_text(explainer_fold.folded(PAGE, MARKDOWN), encoding="utf-8")
    assert result(read_back(where, name))["markdown"] == MARKDOWN


def test_the_command_refuses_a_page_with_no_markdown_one_not_there_and_no_page(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG)
    old = explainer_folder(where) / f"{'b' * 40}/explainer.html"
    old.parent.mkdir(parents=True)
    old.write_text(PAGE, encoding="utf-8")
    none = refusal(read_back(where, f"{'b' * 40}/explainer.html"))
    assert none["code"] == explainers_app.READ_CODE
    assert none["why"] == f"the page {old} holds no Markdown version"
    gone = refusal(read_back(where, "plan-1.html"))
    assert gone["why"].endswith("plan-1.html is not there")
    for name in ("../task.json", "criteria-1.md", f"{'c' * 40}/explainer.json"):
        outside = refusal(read_back(where, name))
        assert outside["why"] == f"{name} is no name of a page of {SLUG}"


def test_read_with_a_word_of_a_page_to_keep_and_a_page_with_fewer_words_are_wrong_calls(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG)
    mixed = lem(
        "task",
        "explainer",
        SLUG,
        "--read",
        "plan-1.html",
        "--kind",
        "plan",
        cwd=where.checkout,
    )
    assert mixed.code == 2, mixed
    alone = lem("task", "explainer", SLUG, "--kind", "plan", cwd=where.checkout)
    assert alone.code == 2, alone
