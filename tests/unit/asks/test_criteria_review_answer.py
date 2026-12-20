"""His answer on the criteria's review of two documents, the explainer then the criteria, is
recorded as on the page of one document, bound to the bytes of `criteria.md` the page showed
(criterion 2 of `docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`).

Each export is a real one of `plannotator annotate EXPLAINER.html page.md --gate --json`
(Plannotator 0.29.29, the probe of plan task 1, 2026-12-11), with the case's folder written as
`FOLDER` and the criteria's question as `PROMPT`; the twin of each is the same answer on the page
of one document. The bare No is the export of the No with its note taken out."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.app.asks import moving, show, took_inbox, took_page
from lem.app.asks.took_out import PageEnd
from lem.app.criteria import answer_no
from lem.app.owner import asked as owner_asked
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import digest
from lem.model.criteria.read import sheet_of
from lem.ports.plannotator_pages import AnnotateEnd
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places
from unit.asks import pages, talk_pages, world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.asks.took_out import Took
    from lem.records.ask_steps import PageAnswer
    from lem.records.asks import Ask

SEVERAL = (
    "# File Feedback\n\nThe following feedback is on the files under review, one section per "
    "file, in the order they were given for review.\n\n"
)
YES = """## FOLDER/page.md

### Answers to your questions

1 of 1 question answered.

#### Q1. PROMPT (line 6)
Answer: Yes

---
"""
NO_WITH_NOTE = """## FOLDER/page.md

### Answers to your questions

1 of 1 question answered.

#### Q1. PROMPT (line 6)
Answer: No

I've reviewed this document and have 1 piece of feedback:

### 1. (line 24) Feedback on: "His answer on that review is recorded as on t"
> also cover empty rows

---
"""
ON_THE_EXPLAINER = """## FOLDER/criteria-1.html

I've reviewed this document and have 1 piece of feedback:

### 1. Feedback on: "Each flagged criterion and each obstacle is a ca"
> why 60?

---
"""
ONE_YES = """# File Feedback

## Answers to your questions

1 of 1 question answered.

### Q1. PROMPT (line 6)
Answer: Yes

---
"""
ONE_NO_WITH_NOTE = """# File Feedback

## Answers to your questions

1 of 1 question answered.

### Q1. PROMPT (line 6)
Answer: No

I've reviewed this file and have 1 piece of feedback:

## 1. (line 24) Feedback on: "His answer on that review is recorded as on t"
> also cover empty rows

---
"""
ONE_BARE_NO = """# File Feedback

## Answers to your questions

1 of 1 question answered.

### Q1. PROMPT (line 6)
Answer: No

---
"""
ONE_ON_THE_TEXT = """# File Feedback

I've reviewed this file and have 1 piece of feedback:

## 1. (line 14) Feedback on: "2 test readers (personas) read these criter"
> why 60?

---
"""
TWO = ("FOLDER/criteria-1.html", "FOLDER/page.md")
ONE = "FOLDER/page.md"
# Each answer of criterion 2 on the review of two documents and on the page of one: the export
# of each, his note when he wrote one, and how Lem reads it there: the criteria's rule, his
# pick, his Approve, and whether his yes is on record.
ANSWERS = (
    (
        "2.1: Approve with no pick and no note",
        {"decision": "approved", "target": TWO},
        {"decision": "approved", "target": ONE},
        None,
        ("yes", None, True, True),
    ),
    (
        "2.1: Yes, then Approve with no note",
        {"decision": "approved", "feedback": SEVERAL + YES, "target": TWO},
        {"decision": "approved", "feedback": ONE_YES, "target": ONE},
        None,
        ("yes", "Yes", True, True),
    ),
    (
        "2.2: No with a note on criterion 2",
        {"decision": "annotated", "feedback": SEVERAL + NO_WITH_NOTE, "target": TWO},
        {"decision": "annotated", "feedback": ONE_NO_WITH_NOTE, "target": ONE},
        "also cover empty rows",
        ("note", "No", False, False),
    ),
    (
        "2.3: a note on the explainer, then Approve",
        {"decision": "approved", "feedback": SEVERAL + ON_THE_EXPLAINER, "target": TWO},
        {"decision": "approved", "feedback": ONE_ON_THE_TEXT, "target": ONE},
        "why 60?",
        ("note", None, True, False),
    ),
)


def end_of(export: Mapping[str, object], folder: Path, prompt: str) -> AnnotateEnd:
    """The page's end `export` as Plannotator printed it, in the case's folder `folder`, for
    the criteria's question `prompt`."""
    text = msgspec.json.encode(export).decode()
    shown = text.replace("FOLDER", str(folder)).replace("PROMPT", prompt)
    return msgspec.json.decode(shown, type=AnnotateEnd)


def asked(checkout: Path) -> Ask:
    """The criteria of a talk in their review over the session, opened as page 1."""
    talk_pages.criteria_asked(checkout, pages.pages())
    ask = world.ask_of(checkout)
    world.opened(checkout, ask)
    return world.ask_of(checkout)


def answered(checkout: Path, export: Mapping[str, object]) -> Took:
    """His answer `export` on the criteria's page, read as `lem ask took --page` reads it."""
    ask = asked(checkout)
    prompt = ask.questions[0].prompt
    end = end_of(export, world.folder_of(checkout), prompt)
    given = PageEnd(ask=ask.id, page=1, end=end)
    return took_page.took(checkout, world.SLUG, given, pages.pages())


def outcome(checkout: Path, export: Mapping[str, object], note: str | None) -> tuple:
    """How Lem reads his answer `export`: the criteria's rule, his pick, his Approve, whether
    his yes is on record for the bytes of `criteria.md` the page showed, and whether his note
    reached the session's read whole."""
    took = answered(checkout, export)
    said = took.criteria
    assert said is not None
    approvals = world.read(checkout).task.criteria.approvals
    sheet = sheet_of(FULL, "criteria.md")
    bound = [
        one.digest == digest.of_texts(sheet.size, sheet.criteria)
        for one in approvals
        if one.by == "owner"
    ]
    heard = note is None or any(note in one.words for one in took.notes)
    return (said.reading, said.pick, said.approved, bound == [True]), heard


def test_criterion_2_his_answer_on_the_review_of_two_documents_reads_as_on_the_page_of_one(
    tmp_path: Path,
) -> None:
    read = [
        (
            name,
            outcome(world.workspace(tmp_path / f"{index}-two"), two, note),
            outcome(world.workspace(tmp_path / f"{index}-one"), one, note),
        )
        for index, (name, two, one, note, _) in enumerate(ANSWERS)
    ]
    expected = [
        (name, (reading, True), (reading, True)) for name, _, _, _, reading in ANSWERS
    ]
    assert read == expected


def test_criterion_2_his_answer_is_bound_to_the_bytes_of_criteria_md_the_page_showed(
    tmp_path: Path,
) -> None:
    # His No with a note: the session's command for his No carries the mark of the page.
    noted = world.workspace(tmp_path / "noted")
    took = answered(noted, ANSWERS[2][1])
    wait = world.ask_of(noted).criteria
    assert wait is not None
    assert took.criteria is not None
    assert f"--source page --shown {wait.shown}" in took.criteria.say
    # A restart before the session records his No must give it his correction first.
    inbox = pages.pages()

    def saved() -> PageAnswer | None:
        return show.show(noted, world.SLUG, inbox, None).asks[-1].page_answer

    answer = saved()
    assert answer is not None and answer.pick == "No"
    assert any("also cover empty rows" in note for note in answer.notes)
    sheet = world.folder_of(noted) / "criteria.md"
    original = sheet.read_bytes()
    sheet.write_bytes(original + b"3. One more line.\n")
    assert saved() is None
    sheet.write_bytes(original)
    # The server can move the same wait to the Inbox before the restart.
    where = (places.workspace(noted).state, world.SLUG)
    moved = moving.sent(inbox, where, clock.now())
    assert moved is not None and moved.receipt is not None
    assert saved() == answer
    proof = owner_asked.criteria(world.read(noted).task, approves=False, on_page=True)
    assert proof.page is not None and proof.page.said == answer
    receipt = moved.receipt
    reply = inbox.owner_answers(
        receipt.thread_id,
        {f"{receipt.message_id}/q-1": ThreadAnswer(selected=("Yes",))},
        "Yes",
    )
    later = took_inbox.took(noted, world.SLUG, reply, inbox)
    assert later.criteria is not None and later.criteria.pick == "No"
    assert "page note came first" in later.criteria.say
    assert not world.read(noted).task.criteria.approvals
    assert saved() == answer
    given = (wait.question, "page", wait.shown)
    answer_no.taken(noted, world.SLUG, "also cover empty rows", given, inbox)
    assert saved() is None
    # His yes and his bare No to a criteria.md changed under his page are refused alike.
    bare = {"decision": "annotated", "feedback": ONE_BARE_NO, "target": ONE}
    for name, export in (("yes", ANSWERS[1][1]), ("no", bare)):
        checkout = world.workspace(tmp_path / name)
        ask = asked(checkout)
        sheet = world.folder_of(checkout) / "criteria.md"
        sheet.write_text(FULL + "3. One more line.\n", encoding="utf-8")
        end = end_of(export, world.folder_of(checkout), ask.questions[0].prompt)
        with pytest.raises(Refusal) as refused:
            took_page.took(
                checkout,
                world.SLUG,
                PageEnd(ask=ask.id, page=1, end=end),
                pages.pages(),
            )
        assert (name, refused.value.code) == (name, "shown-changed")
        criteria = world.read(checkout).task.criteria
        assert (criteria.approvals, criteria.change) == ((), None)
