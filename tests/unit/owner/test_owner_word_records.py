"""The two releases of each record that now keeps the owner's word (`AGENTS.md`, "A change of the
form of a record"; `docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, tasks 1
to 3): the decision's `Taken.proof`; the `proof` of `StopAnswer`, `Standing`, `MergeIntent`,
`MergeAccepted` and `Merged`; the page's `Page.said`; and his own words on a page, the question's
`Question.page_words`. Each is one key beside the old ones.

A record of the release before, which has no such key, reads, and writes back each of its keys as
it was; and the record this release writes, with the key, reads in the release before's form with
each old key as the new one wrote it. The release before's form is the record's own with that one
key taken out. Each record sets every key it has, also one that a later change added beside it
(`Standing.criteria_digest`), so that the case sees each key it must keep."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.records.ask_steps import Page, PageAnswer, PageWords
from lem.records.asks import Answer, Question
from lem.records.decisions import Answered, Story, Taken
from lem.records.landing.merge import MergeAccepted, Merged, MergeIntent
from lem.records.landing.propose import ReasonKey, Standing
from lem.records.landing.record import StopAnswer
from lem.records.landing.repair import RepairEnded
from lem.records.owner_word import OwnerWord

if TYPE_CHECKING:
    from lem.records.base import Frozen

AT = datetime(2026, 11, 25, 10, 0, tzinfo=UTC)
LATER = datetime(2026, 11, 25, 10, 20, tzinfo=UTC)
TIP = "4f2a91c" + "0" * 33
BASE = "50040a6" + "1" * 33
MERGE = "cccc" + "2" * 36
WORD = OwnerWord(
    source="typed",
    quote="ok, merge it please",
    message="I read the diff. ok, merge it please",
    at=LATER,
    session="5f0c1e9a-7b2d-4c3e-9a1f-0d2b3c4e5f60",
)
KEYS = (ReasonKey(kind="must-fix", subject="review-3", facts="a1b2"),)

# Each record with every key it has set apart from its default, and the key this release adds.
WRITTEN: tuple[tuple[Frozen, str], ...] = (
    (
        Taken(
            id=7,
            at=AT,
            what="the export's column",
            chose="drop the column",
            why="the owner chose it",
            by="owner",
            said="drop the column",
            undo="put the column back",
            options=("drop the column", "keep it"),
            votes=(("architect", "drop the column"),),
            levels=(("lead", "keep it"),),
            unsettled=True,
            chart="flowchart TD",
            words="drop the column",
            breaker=1,
            advisers=("architect",),
            story=Story(case=("one", "two"), case_was="derived", cause="a cause"),
            waited=30,
            answered=(Answered(family="claude", pick="drop the column"),),
            brief="experts/7",
            proof=WORD,
        ),
        "proof",
    ),
    (
        StopAnswer(
            round=3,
            answer="merge",
            at=AT,
            tip=TIP,
            contract="c1",
            review_seen=AT,
            kept_paths=("docs/backlog/a.md",),
            listed=KEYS,
            review_count=2,
            proof=WORD,
            note="also check the plan files of 2026-11",
            ended=RepairEnded(at=LATER, why="the references were already gone"),
        ),
        "proof",
    ),
    (
        Standing(
            tip=TIP,
            reasons_digest="d1",
            by_act="stop-answer",
            at=AT,
            reason_keys=KEYS,
            review_seen=AT,
            review_count=2,
            proof=WORD,
            criteria_digest="c1",
        ),
        "proof",
    ),
    (
        MergeIntent(
            tip=TIP, by="owner", via="session", at=AT, queue_before="q1", proof=WORD
        ),
        "proof",
    ),
    (
        MergeAccepted(
            tip=TIP,
            at=AT,
            queued="merge queue",
            by="owner",
            via="session",
            queue_before="q1",
            proof=WORD,
        ),
        "proof",
    ),
    (
        Merged(
            by="owner",
            via="server",
            commit=MERGE,
            merged_head=TIP,
            parent=BASE,
            destination="main",
            base_checked=BASE,
            base_merged=BASE,
            base_read=BASE,
            uncovered="one commit",
            left_behind="the checkout",
            text_updated=False,
            at=AT,
            proof=WORD,
        ),
        "proof",
    ),
    (
        Page(
            number=2,
            keys=("1", "2"),
            pid=4242,
            address="http://127.0.0.1:4100",
            path="asks/ask-1/page-2.html",
            opened=AT,
            ended="answered",
            ended_at=LATER,
            said=PageAnswer(
                pick="No", notes=("Keep the export's date column.",), approved=True
            ),
        ),
        "said",
    ),
    (
        Question(
            number=2,
            block="question-text",
            prompt="Which cell stays empty?",
            options=("A", "B"),
            recommended="A",
            key="m-1/q-2",
            state="withdrawn",
            answer=Answer(
                words="only when the note is empty", source="typed", at=LATER
            ),
            late=("r-2",),
            went_alone=True,
            withdrawn=LATER,
            page_words=PageWords(words="only when the note is empty", at=LATER),
        ),
        "page_words",
    ),
)


def before_form(kind: type[Frozen], key: str) -> type[msgspec.Struct]:
    """The record `kind` as the release before reads it: every field but `key`."""
    config = kind.__struct_config__
    fields = [
        (one.name, one.type)
        if one.required
        else (one.name, one.type, msgspec.field(default=one.default))
        for one in msgspec.structs.fields(kind)
        if one.name != key
    ]
    return msgspec.defstruct(
        f"{kind.__name__}Before",
        fields,
        bases=kind.__bases__,
        tag=config.tag,
        tag_field=config.tag_field,
        frozen=True,
        kw_only=True,
        omit_defaults=True,
    )


def as_json(value: object) -> dict[str, object]:
    """A record as its file holds it."""
    return msgspec.json.decode(msgspec.json.encode(value), type=dict[str, object])


@pytest.mark.parametrize(
    ("written", "key"), WRITTEN, ids=[type(one).__name__ for one, _ in WRITTEN]
)
def test_each_record_with_the_owners_word_reads_the_release_before_and_keeps_its_keys(
    written: Frozen, key: str
) -> None:
    kind = type(written)
    new = as_json(written)
    assert key in new, new
    old = {name: value for name, value in new.items() if name != key}
    assert len(old) == len(msgspec.structs.fields(kind)) - 1 + bool(
        kind.__struct_config__.tag
    )

    read = msgspec.json.decode(msgspec.json.encode(old), type=kind)
    assert getattr(read, key) is None
    assert as_json(read) == old

    before = before_form(kind, key)
    assert (
        as_json(msgspec.json.decode(msgspec.json.encode(written), type=before)) == old
    )
