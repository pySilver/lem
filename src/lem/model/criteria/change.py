"""The owner's change of the criteria that wait for his yes, on the standard track
(`criteria.cmd_typed`, `cmd_change`, `cmd_unchanged` and `waits_for_change` on `main`).

His change is never his yes: his No comes first, typed in the task's session or on the board, and
the first answer counts. The change keeps the text he answered and asks his yes again under a new
question, also when it changes only the load part; a No whose note changes no criterion (a
direction, a question) asks again of the same text. A change that moves only a part's heading
or its mark is a change too: the owner's order of parts in his words becomes a heading's mark
`(after SLUG)`, which reaches his yes only as a change
(`docs/plans/2026-12-12-split-names-what-each-part-needs.md`, criterion 8); `headings` gives
each heading that moved, for the change's page. A new text takes back a skip of the
personas' read (`skip.taken_back`), so its read runs unless the session skips it again; a No with
no new text keeps it. Once the standard track has an approval, a
criterion changes through its record instead (`lem decisions criterion`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import pairs, skip, waits
from lem.model.decisions.words import spaced
from lem.records.questions import Answer, OtherNotes

if TYPE_CHECKING:
    from datetime import datetime

    from lem.model.criteria.read import Sheet
    from lem.records.approvals import Size
    from lem.records.criteria import Change, Pair
    from lem.records.criterion import Criterion
    from lem.records.task import Task

FIRST = "answered-first"
# The headings of a text of criteria, each by its key (`key_of`).
type Headings = dict[str, str]
# The heading of a criterion under none, as the change's page names it.
UNHEADED = "no heading"
TAKE = "take that answer, and say in one line which answer was taken and from where"


def changeable(task: Task, size: Size | None) -> Refusal | None:
    """Why the criteria of `task`, whose file says `size`, take no change from his note now:
    they wait for no yes (his yes ended the wait), the standard track has an approval, or the
    task is on the fast track. An answer of his to the wait itself is its question's
    (`no_first`), so an approval in the second the task began to wait answers nothing."""
    slug, hold = task.slug, waits.hold_of(task)
    approvals = task.criteria.approvals
    kept = approvals[-1] if approvals else None
    if hold is None:
        return Refusal(
            "not-waiting",
            f"the criteria of {slug} do not wait for the owner's yes",
            "a change from his note is made while the interview's criteria, or a wait of "
            "the criteria, are held for his yes",
        )
    if kept is not None and kept.size == "full":
        return Refusal(
            "approved",
            f"{slug} has approval {kept.number} of its criteria on the standard track",
            f"a criterion changes through its record: lem decisions criterion {slug} "
            "--changed N --was TEXT --now TEXT",
        )
    if size == "small":
        return Refusal(
            "fast-track",
            f"{slug} is on the fast track",
            "the owner's change of its one criterion goes into criteria.md in his words "
            '(stages/new.md, "The fast track")',
        )
    return None


def typed(
    task: Task,
    now: datetime,
    words: str,
    *,
    context: str | None = None,
    other_notes: OtherNotes | None = None,
) -> Task:
    """The task with his No typed in its session, as the answer to the wait that stands;
    refused when an answer of the board came first. His own typed No again is no change."""
    question = waits.question_of(task) or waits.question(task, now, None)
    answer = question.answer
    if answer is None:
        note = spaced(words)
        said = Answer(
            option="no",
            label="No",
            note=note,
            source="session",
            at=now,
            context=context,
            other_notes=other_notes,
        )
        return waits.answered(task, question, said)
    if answer.option == waits.SAID_NO and answer.source == "session":
        return task
    raise first(answer)


def first(answer: Answer) -> Refusal:
    """The refusal of a change that an answer of his came before."""
    return Refusal(
        FIRST,
        f"the owner's answer {answer.label!r} to this wait came first, on the "
        f"{answer.source} at {answer.at}: nothing was changed",
        TAKE,
    )


def no_first(task: Task) -> None:
    """Refuse a change when his answer to the wait that stands is not a No."""
    question = waits.question_of(task)
    said = question.answer if question else None
    if said is not None and said.option != waits.SAID_NO:
        raise first(said)


def regrouped(before: Sheet, after: Sheet) -> bool:
    """Whether a criterion of one number is under another heading on the two sides
    (`Criterion.part`)."""
    parts = {one.number: one.part for one in before.criteria}
    moved = (one for one in after.criteria if one.number in parts)
    return any(parts[one.number] != one.part for one in moved)


def same(before: Sheet, after: Sheet, found: tuple[Pair, ...]) -> bool:
    """Whether the two sides hold the same criteria (no pair `found`), under the same
    headings, and the same load."""
    if found or regrouped(before, after):
        return False
    return before.load.text == after.load.text


def key_of(heading: str) -> str:
    """What pairs a heading with itself on the two sides of a change: a part's slug, the
    words before the first colon, else the whole heading."""
    return heading.split(":", 1)[0].strip()


def by_key(criteria: tuple[Criterion, ...]) -> Headings:
    """Each heading the criteria are under, by its key (`key_of`), in their order."""
    named = (one.part for one in criteria if one.part is not None)
    return {key_of(heading): heading for heading in named}


def pair_of(olds: Headings, news: Headings, key: str) -> tuple[str, str]:
    """The heading of `key` before and after a change, `UNHEADED` on a side that lacks it."""
    return olds.get(key, UNHEADED), news.get(key, UNHEADED)


def headings(
    before: tuple[Criterion, ...], after: tuple[Criterion, ...]
) -> tuple[tuple[str, str], ...]:
    """Each heading a change moved, before and after, in the order of the headings after it:
    a heading of one part whose words or mark changed, a heading only the text after has (none
    before it), and one only the text before has (none after it)."""
    olds, news = by_key(before), by_key(after)
    pairs_of = (pair_of(olds, news, key) for key in news | olds)
    return tuple(pair for pair in pairs_of if pair[0] != pair[1])


def changed(
    task: Task, *, sides: tuple[Sheet, Sheet], change: Change, shown: str
) -> Task:
    """The task whose criteria changed from the first of `sides` to the second by his note,
    waiting for his yes again on the file of mark `shown`; `change` holds his words, the text
    he answered and the marks of both sides."""
    no_first(task)
    before, after = sides
    tested = [one.number for one in after.criteria if one.tests or one.no_test]
    if tested:
        raise Refusal(
            "test-lines",
            f"criterion {tested[0]} has a test line, and the criteria that wait for his yes "
            "have none",
            "take the test lines out: the lead adds them in the plan",
        )
    if before.size != "full" or after.size != "full":
        raise Refusal(
            "not-full",
            "a change from the owner's note keeps the standard track, and these criteria "
            "say Size: small",
            "write Size: full, because WHY; the fast track's one criterion takes his change "
            "in his words",
        )
    found = pairs.pairs(before.criteria, after.criteria)
    if same(before, after, found):
        raise Refusal(
            "unchanged",
            "the file has the same criteria, under the same headings, and load as the ones "
            "the owner answered",
            "write each criterion his note changes in your words, with a concrete example; "
            f"a note that changes no criterion asks again: lem criteria change {task.slug} "
            "--unchanged",
        )
    kept = replace(
        skip.taken_back(task.criteria),
        change=replace(change, pairs=found),
        changed=(*task.criteria.changed, change.at),
    )
    return waits.asked(replace(task, criteria=kept), change.at, waits.CHANGED, shown)


def unchanged(task: Task, now: datetime, shown: str) -> Task:
    """The task whose same criteria, of file mark `shown`, wait for his yes again after his
    No whose note changes no criterion."""
    question = waits.question_of(task)
    said = question.answer if question else None
    if said is None:
        raise Refusal(
            "no-answer",
            f"no answer of the owner is on record for this wait of {task.slug}'s criteria",
            f"his yes approves them, lem criteria approve {task.slug} --file FILE; his "
            f"typed No is recorded first, lem criteria change {task.slug} --typed "
            '--words "HIS NOTE"',
        )
    if said.option != waits.SAID_NO:
        raise first(said)
    return waits.asked(task, now, waits.UNCHANGED, shown)
