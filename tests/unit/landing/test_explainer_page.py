"""`lem land explainer` (`app/landing/explainer_page.py`): the builder of the page of the newest
read that calls the owner, or why no page is owed; the builder's end under its tip; and the
refusal of a tip that is not the newest read's, so a builder of an earlier tip never writes for a
later one (criteria 2 and 4 of `docs/plans/2026-12-05-merge-messages-in-inbox-no-web-push.md`).

Each moment comes from the kernel's clock."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.command import lem
from lem.app.landing import (
    explainer_files,
    explainer_page,
    explainer_said,
    explainer_seen,
)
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
HOME_FILE = "~/.config/lem/settings.toml"
ON = explainer_seen.Setting(on=True, source="Lem's default", skill=True)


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
    setting: explainer_seen.Setting = ON,
    after: timedelta = timedelta(minutes=1),
) -> explainer_seen.Seen:
    """What the command reads, `after` the read."""
    return explainer_seen.Seen(
        look=Look(record=record or called(), basis=BASIS),
        setting=setting,
        folder=folder,
        now=NOW + after,
    )


def test_the_newest_read_that_calls_him_names_its_builder(tmp_path: Path) -> None:
    said = explainer_page.told(seen_of(tmp_path))
    page = tmp_path / explainer_files.named(TIP, explainer.PAGE)
    assert (said.owed, said.tip, said.page) == (True, TIP, str(page))
    following = explainer_said.owed_envelope(said).following
    assert following is not None
    assert (following.act, following.job) == ("spawn", "the explainer page")
    assert following.command == f"lem land explainer {said.task} --tip {TIP} --made"
    assert str(page) in following.paths
    assert explainer_said.JOB in (following.why or "")


@pytest.mark.parametrize(
    ("setting", "after", "why"),
    [
        (
            explainer_seen.Setting(on=False, source=HOME_FILE, skill=True),
            timedelta(minutes=1),
            f"branch.explainer is false in {HOME_FILE}",
        ),
        (
            explainer_seen.Setting(on=True, source="Lem's default", skill=False),
            timedelta(minutes=1),
            explainer.NOT_INSTALLED,
        ),
        (
            ON,
            explainer.LIMIT,
            (
                f"the 20 minutes for the page of {TIP} passed, so the owner's question goes "
                "without it"
            ),
        ),
    ],
    ids=["the setting off", "the skill not found", "the time passed"],
)
def test_no_page_is_owed_and_it_says_why(
    tmp_path: Path, setting: explainer_seen.Setting, after: timedelta, why: str
) -> None:
    said = explainer_page.told(seen_of(tmp_path, setting=setting, after=after))
    assert (said.owed, said.why) == (False, why)
    following = explainer_said.owed_envelope(said).following
    assert following is not None
    assert (following.act, following.why) == ("done", why)


def test_no_read_that_calls_him_owes_no_page(tmp_path: Path) -> None:
    said = explainer_page.told(seen_of(tmp_path, opened()))
    assert not said.owed
    assert said.why == f"no read of the merge agent calls the owner on {said.task}"


def test_the_builders_end_goes_under_its_tip_and_owes_no_second_page(
    tmp_path: Path,
) -> None:
    page = tmp_path / explainer_files.named(TIP, explainer.PAGE)
    page.parent.mkdir(parents=True)
    page.write_text("<html></html>", encoding="utf-8")
    given = explainer_page.Ended(tip=TIP, made=True)
    written = explainer_page.ended(seen_of(tmp_path), given)
    record = tmp_path / explainer_files.named(TIP, explainer.RECORD)
    assert msgspec.json.decode(record.read_bytes(), type=Page) == written
    assert written.made
    said = explainer_page.told(seen_of(tmp_path))
    assert (said.owed, said.why) == (False, f"the page of {TIP} is made")


def test_a_page_given_up_is_written_with_why(tmp_path: Path) -> None:
    given = explainer_page.Ended(tip=TIP, made=False, why="the diff did not load")
    explainer_page.ended(seen_of(tmp_path), given)
    said = explainer_page.told(seen_of(tmp_path))
    assert said.why == f"the page of {TIP} was given up: the diff did not load"


def test_a_tip_that_is_not_the_newest_reads_is_refused_and_writes_nothing(
    tmp_path: Path,
) -> None:
    seen = seen_of(tmp_path, called(NEWER))
    with pytest.raises(Refusal) as caught:
        explainer_page.ended(seen, explainer_page.Ended(tip=TIP, made=False, why="x"))
    assert caught.value.code == "not-newest"
    assert NEWER in caught.value.why
    assert not (tmp_path / explainer.FOLDER).exists()


def test_a_page_said_made_that_is_not_there_is_refused(tmp_path: Path) -> None:
    with pytest.raises(Refusal) as caught:
        explainer_page.ended(
            seen_of(tmp_path), explainer_page.Ended(tip=TIP, made=True)
        )
    assert caught.value.code == "no-page"
    assert not (tmp_path / explainer_files.named(TIP, explainer.RECORD)).exists()


@pytest.mark.parametrize(
    "words",
    [
        ("--made",),
        ("--missing", "why"),
        ("--tip", TIP),
        ("--tip", TIP, "--made", "--missing", "why"),
    ],
    ids=["an end with no tip", "a reason with no tip", "a tip with no end", "two ends"],
)
def test_the_command_refuses_an_end_it_cannot_write(
    tmp_path: Path, words: tuple[str, ...]
) -> None:
    ran = lem("land", "explainer", "gift-note", *words, cwd=tmp_path)
    assert ran.code == 1, ran.stdout + ran.stderr
    refusal = ran.envelope()["refusal"]
    assert isinstance(refusal, dict)
    assert refusal["code"] == "explainer-end"
