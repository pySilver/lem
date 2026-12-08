"""`lem land explainer` on a pull request that is open (`app/landing/explainer_page.py`, the form
of a pull request that Lem 0.4.26 opened): the builder of the page of the newest read that calls
the owner, or why no page is owed; the builder's end under its tip, with the page
made from its two drafts and written whole with its Markdown inside, and the landing's round; and
the refusal of a tip that is not the newest read's, so a builder of an earlier tip never writes for
a later one (criteria 2 and 4 of `docs/plans/2026-12-05-merge-messages-in-inbox-no-web-push.md`;
task 1 of `docs/plans/2026-12-07-explainer-at-each-approval.md`).

Each moment comes from the kernel's clock."""

import shlex
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.command import lem
from lem.app.landing import (
    explainer_files,
    explainer_made,
    explainer_page,
    explainer_said,
    explainer_seen,
    explainer_told,
)
from lem.app.tasks import explainer_draft
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing import explainer
from lem.model.owner.looks import Look, MergeBasis
from lem.records.landing.explainer import Page
from unit.landing.merges import opened
from unit.landing.worlds import BASE, READ, TIP, TREE

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

NOW = clock.now()
BASIS = MergeBasis(tree=TREE, base=BASE, land="agent")
NEWER = "2" * 40
PAGE = "<!DOCTYPE html>\n<html><body><main>The change</main></body></html>\n"
MARKDOWN = "# The change of gift-note\n\nA < B & C.\n"


def called(tip: str = TIP) -> Record:
    """A green change whose newest read, of `tip`, calls the owner, made now."""
    record = opened()
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    call = replace(READ, tip=tip, verdict="call", why="A look of the owner's.", at=NOW)
    proposed = replace(landing.proposed, tip=tip)
    return replace(record, landing=replace(landing, proposed=proposed, reads=(call,)))


def seen_of(
    folder: Path,
    record: Record | None = None,
    *,
    skill: bool = True,
    after: timedelta = timedelta(minutes=1),
) -> explainer_seen.Seen:
    """What the command reads, `after` the read."""
    return explainer_seen.Seen(
        look=Look(record=record or called(), basis=BASIS),
        skill=skill,
        folder=folder,
        now=NOW + after,
    )


def drafted(folder: Path, page: str = PAGE) -> explainer_made.Drafts:
    """The builder's two drafts of the page of `TIP`, where the command names them."""
    found = explainer_made.drafts_of(folder, TIP)
    html, text = found.page, found.markdown
    html.parent.mkdir(parents=True, exist_ok=True)
    html.write_text(page, encoding="utf-8")
    text.write_text(MARKDOWN, encoding="utf-8")
    return explainer_made.Drafts(page=html, markdown=text)


def test_the_newest_read_that_calls_him_names_its_builder(tmp_path: Path) -> None:
    said = explainer_page.told(seen_of(tmp_path))
    page = tmp_path / explainer_files.named(TIP, explainer.PAGE)
    drafts = explainer_made.drafts_of(tmp_path, TIP)
    html, text = drafts.page, drafts.markdown
    assert (said.owed, said.tip, said.page) == (True, TIP, str(page))
    assert (said.draft, said.markdown) == (str(html), str(text))
    following = explainer_said.owed_envelope(said).following
    assert following is not None
    assert (following.act, following.job) == ("spawn", "the explainer page")
    assert following.command == (
        f"lem land explainer {said.task} --tip {TIP} --made --page {html} --markdown {text}"
    )
    assert str(html) in following.paths
    assert str(text) in following.paths
    assert str(page) in (following.why or "")
    assert explainer_said.JOB in (following.why or "")


def test_a_path_with_a_space_stays_one_word_of_each_made_command() -> None:
    folder = "/Users/the owner/My Shop/.lem/state/tasks/fix-the-login/explainer"
    draft, text, picture = (
        f"{folder}/draft {TIP}.{one}" for one in ("html", "md", "png")
    )
    said = explainer_said.Owed(
        task="fix-the-login",
        tip=TIP,
        owed=True,
        draft=draft,
        markdown=text,
        picture=picture,
        round=1,
    )
    for following in (explainer_said.builder(said), explainer_told.round_builder(said)):
        words = shlex.split(following.command or "")
        assert words[words.index("--page") + 1] == draft
        assert words[words.index("--markdown") + 1] == text
    words = shlex.split(explainer_told.round_builder(said).command or "")
    assert words[words.index("--picture") + 1] == picture


def test_with_the_skill_not_found_no_page_is_owed_and_it_says_why(
    tmp_path: Path,
) -> None:
    said = explainer_page.told(seen_of(tmp_path, skill=False))
    assert (said.owed, said.why) == (False, explainer.NOT_INSTALLED)
    following = explainer_said.owed_envelope(said).following
    assert following is not None
    assert (following.act, following.why) == ("done", explainer.NOT_INSTALLED)


def test_a_page_on_record_owes_no_builder_long_after_the_read(tmp_path: Path) -> None:
    given = explainer_page.Ended(tip=TIP, drafts=drafted(tmp_path))
    explainer_page.ended(seen_of(tmp_path), given)
    said = explainer_page.told(seen_of(tmp_path, skill=False, after=timedelta(hours=2)))
    assert (said.owed, said.why) == (False, f"the page of {TIP} is made")


def test_no_read_that_calls_him_owes_no_page(tmp_path: Path) -> None:
    said = explainer_page.told(seen_of(tmp_path, opened()))
    assert not said.owed
    assert said.why == f"no read of the merge agent calls the owner on {said.task}"


def test_the_builders_end_goes_under_its_tip_and_owes_no_second_page(
    tmp_path: Path,
) -> None:
    given = explainer_page.Ended(tip=TIP, drafts=drafted(tmp_path))
    written = explainer_page.ended(seen_of(tmp_path), given)
    record = tmp_path / explainer_files.named(TIP, explainer.RECORD)
    assert msgspec.json.decode(record.read_bytes(), type=Page) == written
    assert written.made
    said = explainer_page.told(seen_of(tmp_path))
    assert (said.owed, said.why) == (False, f"the page of {TIP} is made")


def test_criterion_6_the_page_made_holds_its_markdown_and_the_round(
    tmp_path: Path,
) -> None:
    record = called()
    assert record.landing is not None
    record = replace(record, landing=replace(record.landing, round=3))
    given = explainer_page.Ended(tip=TIP, drafts=drafted(tmp_path))
    written = explainer_page.ended(seen_of(tmp_path, record), given)
    page = explainer_files.page_path(tmp_path, TIP)
    assert explainer_draft.markdown_in(page) == MARKDOWN
    assert written.round == 3
    again = explainer_page.ended(seen_of(tmp_path, record), given)
    assert again.made
    text = page.read_text(encoding="utf-8")
    assert text.count("<!-- lem:markdown -->") == 1
    assert explainer_draft.markdown_in(page) == MARKDOWN


def test_a_record_of_lem_0_4_26_reads_and_the_new_one_keeps_its_keys() -> None:
    old = f'{{"tip":"{TIP}","made":true,"at":"2026-12-07T10:00:00Z"}}'.encode()
    found = msgspec.json.decode(old, type=Page)
    assert (found.tip, found.made, found.round) == (TIP, True, None)
    keys = msgspec.json.decode(msgspec.json.encode(replace(found, round=2)))
    assert set(msgspec.json.decode(old)) <= set(keys)
    assert keys["round"] == 2


def test_drafts_it_cannot_take_are_refused_and_nothing_is_written(
    tmp_path: Path,
) -> None:
    given = explainer_page.Ended(tip=TIP, drafts=drafted(tmp_path, "<p>no page</p>"))
    with pytest.raises(Refusal) as caught:
        explainer_page.ended(seen_of(tmp_path), given)
    assert caught.value.code == explainer_draft.CODE
    assert not (tmp_path / explainer.FOLDER).exists()


def test_a_page_given_up_is_written_with_why(tmp_path: Path) -> None:
    given = explainer_page.Ended(tip=TIP, why="the diff did not load")
    explainer_page.ended(seen_of(tmp_path), given)
    said = explainer_page.told(seen_of(tmp_path))
    assert said.why == f"the page of {TIP} was given up: the diff did not load"


def test_a_tip_that_is_not_the_newest_reads_is_refused_and_writes_nothing(
    tmp_path: Path,
) -> None:
    seen = seen_of(tmp_path, called(NEWER))
    with pytest.raises(Refusal) as caught:
        explainer_page.ended(seen, explainer_page.Ended(tip=TIP, why="x"))
    assert caught.value.code == "not-newest"
    assert NEWER in caught.value.why
    assert not (tmp_path / explainer.FOLDER).exists()


def test_a_page_whose_drafts_are_not_there_is_refused(tmp_path: Path) -> None:
    drafts = explainer_made.Drafts(
        page=tmp_path / "no.html", markdown=tmp_path / "no.md"
    )
    with pytest.raises(Refusal) as caught:
        explainer_page.ended(
            seen_of(tmp_path), explainer_page.Ended(tip=TIP, drafts=drafts)
        )
    assert caught.value.code == explainer_draft.CODE
    assert not (tmp_path / explainer_files.named(TIP, explainer.RECORD)).exists()


@pytest.mark.parametrize(
    "words",
    [
        ("--made",),
        ("--missing", "why"),
        ("--tip", TIP),
        ("--tip", TIP, "--made", "--missing", "why"),
        ("--tip", TIP, "--made"),
        ("--tip", TIP, "--made", "--page", "a.html"),
        ("--tip", TIP, "--missing", "why", "--page", "a.html", "--markdown", "a.md"),
    ],
    ids=[
        "an end with no tip",
        "a reason with no tip",
        "a tip with no end",
        "two ends",
        "a page made with no drafts",
        "a page made with no markdown",
        "drafts beside a page given up",
    ],
)
def test_the_command_refuses_an_end_it_cannot_write(
    tmp_path: Path, words: tuple[str, ...]
) -> None:
    ran = lem("land", "explainer", "gift-note", *words, cwd=tmp_path)
    assert ran.code == 1, ran.stdout + ran.stderr
    refusal = ran.envelope()["refusal"]
    assert isinstance(refusal, dict)
    assert refusal["code"] == "explainer-end"
