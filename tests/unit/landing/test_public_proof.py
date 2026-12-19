"""The owner's word in each list of decisions that Lem writes from a task's record: the fold
"Decided with the owner" of the pull request's body and of its details, the squash commit's
body, the merge page that the pull request links, and the plan's message of a task that went
alone. A decision in his name shows only the sentence he typed or the option he picked, with its
channel and its time, and none of the other text of his message, which stays in the record: no
line of his `words`, and no reason that holds his message beyond the quote, while a reason of the
session's own shows. One answer shows its proof once in a list, and a later decision it proves
names the first decision it proved; each decision keeps its own line.

Every message here holds the sentence `HIDDEN`, and no list may show its part `PART`. A line is
found by the option its decision took, and checked by the values it must carry (the quote, the
time, the name of the first decision, a reason of the session's own), never by its words."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.addons.inbox import alone_plan
from lem.app.landing import explainer_given, pr_folds
from lem.model.landing import merge_decided
from lem.model.task import again_task
from lem.records.owner_word import OwnerWord
from unit.landing.proposals import full, taken

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.decisions import Taken
    from lem.records.record import Record

# The other text of every message of his: no list of decisions shows it.
HIDDEN = "Please also check the parking report."
# A part of `HIDDEN` that is no whole sentence of his message.
PART = "please also check"
# A reason of the session's own, as a stage file gives it: it holds no word of his message.
OWN = "his answer to the line of the open"
ONE_LAB = "agent"
CAREFUL = "whether the task is careful"
MARK = "the careful mark of the task"
MERGES = "who merges the task"
SHAPE = "where the task's shape runs"


def at(day: int, hour: int, minute: int) -> datetime:
    """A moment of December 2026, in UTC."""
    return datetime(2026, 12, day, hour, minute, tzinfo=UTC)


TYPED = OwnerWord(
    source="typed",
    quote="new.",
    message=f"new. {HIDDEN}",
    at=at(16, 18, 20),
    session="session-1",
)
REPLIED = OwnerWord(
    source="reply",
    quote="Careful",
    message=f"Careful. {HIDDEN}",
    at=at(17, 2, 19),
    thread="thread-1",
    reply="reply-1",
)
# His second pick in the same reply, on another question of it.
BUILD = replace(REPLIED, quote="Build")
AGAIN = OwnerWord(
    source="typed",
    quote="Start again.",
    message=f"Start again. {HIDDEN}",
    at=at(17, 9, 0),
    session="session-1",
)
# The reason of a start again as a release before this one stored it: the line of his word
# with his whole message.
OLD_WHY = (
    f'the owner typed "Start again." at 2026-12-17 09:00 UTC: "Start again. {HIDDEN}"'
)
# The time each proof shows, in UTC to the minute.
TIMES = {
    TYPED: "2026-12-16 18:20 UTC",
    REPLIED: "2026-12-17 02:19 UTC",
    BUILD: "2026-12-17 02:19 UTC",
    AGAIN: "2026-12-17 09:00 UTC",
}


def his(number: int, what: str, chose: str, proof: OwnerWord, **more: object) -> Taken:
    """A decision in the owner's name, proved by `proof`, with the other fields `more`."""
    return taken(number, what, chose, "owner", proof=proof, **more)


def started_again() -> Taken:
    """The first decision of a task that the owner started again with `AGAIN`."""
    return again_task.decided(full().task, AGAIN, AGAIN.at)


def old_start_again() -> Taken:
    """The same decision as a release before this one stored it, its reason `OLD_WHY`."""
    return replace(started_again(), why=OLD_WHY)


def body_fold(record: Record) -> list[str]:
    """The fold "Decided with the owner" of the pull request's body."""
    return folded(record, pr_folds.lined)


def details_fold(record: Record) -> list[str]:
    """The fold "Decided with the owner" of the pull request's details."""
    return folded(record, pr_folds.told)


def folded(record: Record, tell: pr_folds.Teller) -> list[str]:
    """The lines of the fold "Decided with the owner", each decision as `tell` gives it."""
    blocks = pr_folds.blocks(record, ONE_LAB, (), tell)
    (owners,) = [one for one in blocks if pr_folds.named(one) == pr_folds.WITH]
    return list(owners.lines)


def squash(record: Record) -> list[str]:
    """The decisions of the squash commit's body."""
    return (merge_decided.block(record.task.decisions) or "").splitlines()


def merge_page(record: Record) -> list[str]:
    """The decisions the owner took, on the merge page that the pull request links."""
    return list(explainer_given.his_lines(record.task, ONE_LAB))


def inbox_plan(record: Record) -> list[str]:
    """The decisions of a task that went alone, his own too, in the plan's message."""
    return list(alone_plan.others(record))


def only_line(lines: list[str], decision: Taken) -> str:
    """The one line of the list that holds the option `decision` took."""
    found = [line for line in lines if f'"{decision.chose}"' in line]
    assert len(found) == 1, (decision.chose, lines)
    return found[0]


@pytest.mark.parametrize(
    "listed",
    [
        pytest.param(body_fold, id="the body of the pull request"),
        pytest.param(details_fold, id="the details of the pull request"),
        pytest.param(squash, id="the squash commit"),
        pytest.param(merge_page, id="the merge page"),
        pytest.param(inbox_plan, id="the plan in the inbox"),
    ],
)
@pytest.mark.parametrize(
    ("decisions", "backs"),
    [
        pytest.param(
            lambda: (his(1, SHAPE, "in its session", TYPED),),
            (None,),
            id="a sentence he typed",
        ),
        pytest.param(
            lambda: (his(1, CAREFUL, "the full review", REPLIED),),
            (None,),
            id="his pick in the inbox",
        ),
        pytest.param(
            lambda: (started_again(),),
            (None,),
            id="a start again",
        ),
        pytest.param(
            lambda: (old_start_again(),),
            (None,),
            id="a start again a release before stored",
        ),
        pytest.param(
            lambda: (
                his(1, CAREFUL, "the full review", REPLIED),
                his(2, MARK, "set", REPLIED),
            ),
            (None, CAREFUL),
            id="one reply proves two decisions",
        ),
        pytest.param(
            lambda: (
                his(1, CAREFUL, "the full review", REPLIED),
                his(2, "what the build starts with", "the export", BUILD),
            ),
            (None, None),
            id="one reply answers two questions",
        ),
        pytest.param(
            lambda: (
                his(1, MERGES, "the owner", REPLIED),
                his(2, MERGES, "Lem", REPLIED),
            ),
            (None, MERGES),
            id="two decisions of one name and one proof",
        ),
        pytest.param(
            lambda: (
                his(1, MERGES, "the owner", REPLIED),
                his(2, MERGES, "Lem", TYPED),
                his(3, MARK, "set", REPLIED),
            ),
            (None, None, None),
            id="the first name on a line of another proof",
        ),
        pytest.param(
            lambda: (
                his(1, SHAPE, "in its session", TYPED, words=TYPED.message, why=OWN),
            ),
            (None,),
            id="his words and a reason of the session's own",
        ),
        pytest.param(
            lambda: (his(1, SHAPE, "in its session", TYPED, why=TYPED.message),),
            (None,),
            id="his message as his reason",
        ),
        pytest.param(
            lambda: (his(1, SHAPE, "in its session", TYPED, why=PART),),
            (None,),
            id="a part of his message as his reason",
        ),
    ],
)
def test_a_list_shows_his_quote_alone_and_one_answer_once(
    listed: Callable[[Record], list[str]],
    decisions: Callable[[], tuple[Taken, ...]],
    backs: tuple[str | None, ...],
) -> None:
    """Each decision keeps its line, and its reason when that holds no `PART`. A line with no
    back reference (None in `backs`) shows its proof's quote and time once; one with a name in
    `backs` names that first decision in quotes and shows no time of its proof. No line shows
    `PART`."""
    made = decisions()
    lines = listed(full(decisions=made))
    for decision, back in zip(made, backs, strict=True):
        line = only_line(lines, decision)
        proof = decision.proof
        assert proof is not None
        time = TIMES[proof]
        if PART not in decision.why.casefold():
            assert decision.why.rstrip(".") in line, line
        if back is None:
            assert f'"{proof.quote}"' in line, line
            assert line.count(time) == 1, line
        else:
            assert f'"{back}"' in line, line
            assert time not in line, line
    assert not [line for line in lines if PART in line.casefold()], lines
