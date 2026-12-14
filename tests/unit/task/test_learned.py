"""`learned.md`, which a start again writes from the old task's files
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, task 2; criterion 8).

The task `gift-note-export` stopped at breaker 1, with its `handoff.md` and `breaker-1.md` in its
folder, and no `talk.md`, no `criteria.md` and no worktree, so no plan. The owner approved three
criteria; after that the lead changed criterion 1 on his own, and a change of criterion 3 waited
for the owner's Yes, which he gave. The file holds what stopped the task, from the hand-over and
the breaker; it proposes the criteria with his change and without the lead's, which it lists
apart for the new interview to ask about (the rulings "After he changes the criteria, he approves
the changed criteria again"); and it names each file it did not find. On the code before the
change there is no `lem.app.tasks.learned`: the case fails at its import.
"""

from datetime import timedelta
from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.tasks import learned
from lem.model.asks import change_ask
from lem.model.decisions import breaker
from lem.model.task import learned as learned_text
from lem.records.approvals import Approval
from lem.records.asks import Answer, Ask, Question
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.decisions import Breaker, CriterionChanged
from lem.records.owner_word import OwnerWord
from lem.store import places
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = "gift-note-export"
LATER = MOMENT + timedelta(hours=1)
APPROVED = (
    "The export holds one row for each gift note.",
    "The export keeps the line breaks of a note.",
    "The export names its columns in the order's language.",
)
LEADS = "The export holds one row for each order."
HIS = "The export names its columns in English."
STOP = "No option keeps the line breaks in a CSV cell"
OPEN = "Whether a reader of the export opens it in a spreadsheet"
HANDOFF = f"# Hand-over\n\n## Settled\n\n- The rows.\n\n## Open\n\n- {OPEN}.\n"
DOCUMENT = (
    f"# {STOP}.\n\n## The options\n\n- **A: Quote each cell.** Keeps the breaks.\n"
    "- **B: Drop the breaks.** Loses them.\n"
)


def changed(
    number: int,
    criterion: int,
    texts: tuple[str, str],
    *,
    by: Literal["lead"] | None = None,
    decision: int | None = None,
) -> CriterionChanged:
    """The change `number` of criterion `criterion` of approval 1, from the first of `texts`
    to the second, by `by` or after the decision `decision`."""
    was, now = texts
    return CriterionChanged(
        id=number,
        at=LATER,
        how="changed",
        criterion=criterion,
        why="the export's readers",
        approval=1,
        was=was,
        now=now,
        by=by,
        decision=decision,
    )


def yes_to(change: int) -> Ask:
    """The owner's Yes, typed, to Lem's ask of the change `change`."""
    answer = Answer(
        words="Yes", picked=(change_ask.CONFIRMED,), source="typed", at=LATER
    )
    question = Question(
        number=1,
        block="question",
        prompt="Before: A. After: B. Yes or No?",
        options=(change_ask.CONFIRMED, change_ask.REFUSED),
        state="answered",
        answer=answer,
    )
    return Ask(
        id="a1",
        kind="line",
        path="asks/a1.md",
        digest="d",
        title="Criterion 3",
        thread=f"lem {SLUG}",
        idempotency_key="k1",
        asked=LATER,
        questions=(question,),
        change=change,
    )


def stopped() -> Record:
    """The old task: three approved criteria, the lead's change of criterion 1, the owner's
    confirmed change of criterion 3, and breaker 1 waiting."""
    criteria = tuple(
        Criterion(number=number, text=text) for number, text in enumerate(APPROVED, 1)
    )
    approval = Approval(
        number=1,
        at=MOMENT,
        by="owner",
        size="full",
        why="a new export",
        digest="approved",
        criteria=criteria,
    )
    lead = changed(1, 1, (APPROVED[0], LEADS), by="lead")
    his = changed(2, 3, (APPROVED[2], HIS), decision=1)
    made = record(
        SLUG, ask="export the gift notes", status="building", branch=f"feat/{SLUG}"
    )
    task = replace(
        made.task,
        criteria=Criteria(size="full", criteria=criteria, approvals=(approval,)),
        decisions=(lead, his),
        asks=(yes_to(his.id),),
    )
    tripped = Breaker(
        id=3,
        at=LATER,
        cause="criteria",
        what="the line breaks of a note",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    why = breaker.CAUSES["criteria"]
    return breaker.tripped(
        replace(made, task=task), breaker=tripped, why=why, now=LATER
    )


def parts_of(text: str) -> dict[str, str]:
    """The text of each part of `learned.md` under its `## ` heading."""
    found: dict[str, list[str]] = {}
    rows: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            rows = found.setdefault(line.removeprefix("## "), [])
        else:
            rows.append(line)
    return {title: "\n".join(lines) for title, lines in found.items()}


def test_criterion_8_learned_md_names_the_stop_his_criteria_and_what_is_missing(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    old = stopped()
    folder = places.task_folder(where.state, SLUG)
    folder.mkdir(parents=True)
    (folder / "handoff.md").write_text(HANDOFF, encoding="utf-8")
    (folder / "breaker-1.md").write_text(DOCUMENT, encoding="utf-8")
    word = OwnerWord(
        source="typed", quote="Start again.", message="Start again.", at=LATER
    )
    path = learned.written(where, old, None, word)
    assert path == folder / "learned.md"
    parts = parts_of(path.read_text(encoding="utf-8"))
    stop = parts["What stopped it"]
    assert STOP in stop, stop
    assert OPEN in stop, stop
    proposed = parts[learned_text.PROPOSED]
    assert HIS in proposed, proposed
    assert APPROVED[0] in proposed, proposed
    assert LEADS not in proposed, proposed
    assert APPROVED[2] not in proposed, proposed
    assert LEADS.removesuffix(".") in parts[learned_text.UNCONFIRMED], parts
    missing = parts["Missing"]
    for name in ("talk.md", "criteria.md", "the plan"):
        assert name in missing, missing
    for name in ("handoff.md", "breaker-1.md"):
        assert name not in missing, missing
