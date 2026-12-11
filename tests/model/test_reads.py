"""The merge agent's reads over drawn replies (`model/landing/mergeread.py`, `merge_said.py`;
`landing.md` C and E, "Two unusable answers", "No answer", "Base moved, open PR"): a reply is
recorded with a verdict exactly when its first line gives one, and on a moved base a call;
the second answer that cannot be recorded for one tip and base settles it, so no third read is
due: the owner on a base that did not move, a new round on a moved one."""

from hypothesis import given
from hypothesis import strategies as st
from msgspec.structs import replace

from lem.model.landing import merge_said, mergeread
from lem.model.landing.mergeread import Briefed
from lem.records.landing.record import Landing
from model.landings import LANDING
from unit.landing.merges import MOVED, MOVED_TREE
from unit.landing.worlds import BASE, MOMENT, TIP, TREE

LINES = st.sampled_from(
    (
        "Verdict: merge",
        "Verdict: call. The owner reads the migration.",
        "**Verdict: merge** it is one word.",
        "Base: safe. Only docs moved.",
        "Base: another round: the API moved.",
        "Merge conflicts remain.",
        "# Verdict",
        "",
        "Verdict merge",
    )
)
REPLIES = st.none() | st.lists(LINES | st.text(max_size=20), max_size=4).map("\n".join)
UNMOVED = Briefed(
    tip=TIP, base=BASE, base_tree=TREE, moved=False, by="claude/opus:high"
)
ON_MOVED = replace(UNMOVED, base=MOVED, base_tree=MOVED_TREE, moved=True)


@LANDING
@given(reply=REPLIES, on_moved=st.booleans())
def test_a_reply_is_recorded_with_a_verdict_exactly_when_it_can_be(
    reply: str | None, *, on_moved: bool
) -> None:
    briefed = ON_MOVED if on_moved else UNMOVED
    read = mergeread.made(Landing(), briefed, reply, MOMENT)
    problem = merge_said.problem_of(reply, moved=briefed.moved)
    assert (read.verdict is not None) == (problem is None)
    assert read.no_answer == (reply is None)
    if problem is None:
        assert reply is not None
        assert read.verdict == merge_said.verdict_of(reply)
        if briefed.moved:
            assert read.base_call in {"safe", "another round"}
    else:
        assert read.attempts == 1
        assert read.why == problem
        assert mergeread.again(read) is not None
