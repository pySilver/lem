"""The typed records of a task's investigation and plan talk, in the one form the landing and
the board read (`InvestigationForm`, `TalkForm` and `TalkStartForm` of `main`): each rule refuses
with the words of the real command, and the record ends its stage's span. The tester's and the
writer's runs are jobs of the span `builder`, which the time card draws on the builders' lane."""

from msgspec.structs import replace

from fakes.records import MOMENT
from lem.model.task import talk
from lem.records.work import Talk

TALK = Talk(
    reviewer="codex",
    turns=6,
    questions=3,
    settled=2,
    open=1,
    repaired=2,
    design=1,
    unargued=0,
    root=1,
    layer=1,
    shared=1,
    at=MOMENT,
)
NO_QUESTION = replace(
    TALK,
    turns=2,
    questions=0,
    settled=0,
    open=0,
    repaired=0,
    design=0,
    root=0,
    layer=0,
    shared=0,
)


def test_what_breaks_a_rule_of_the_talk_and_not_a_count_is_taken() -> None:
    # more decisions two questions named than design choices, and more turns than its bound
    over = replace(
        TALK,
        turns=11,
        questions=2,
        settled=1,
        open=1,
        repaired=1,
        design=1,
        unargued=3,
        root=0,
        layer=0,
        shared=0,
    )
    for counts in (
        replace(TALK, shared=2),
        over,
        replace(NO_QUESTION, turns=3, unargued=1),
    ):
        assert talk.refusal(counts) is None
    assert talk.bound(over) == 10
    assert over.turns > talk.bound(over)
