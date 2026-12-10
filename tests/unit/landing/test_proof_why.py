"""Why each proof holds, on the criterion's lines of the pull request (`pr_criteria.py`,
`criterion_lines`): under each test of the proof on record, the newest answered review's verdict
on its failure on the base, with its sentence of why, or that no review judged it."""

from msgspec.structs import replace

from lem.app.landing import pr_criteria
from lem.model.landing import green_proof
from lem.records.criterion import Criterion, CriterionTest
from lem.records.red import Inputs, Proved, Red, RedTest
from unit.landing.worlds import BASE, MOMENT, REVIEWED, TIP, task

COMMAND = "sh t/login.sh"
CRITERION = Criterion(
    number=1,
    text="The login refuses an expired token.",
    tests=(CriterionTest(command=COMMAND, files=("t/login.sh",)),),
)
RAN = RedTest(
    criterion=1, command=COMMAND, files=("t/login.sh",), on_branch=0, on_base=1
)
WHY = "on the base the login lets the expired token in, and the test sees a 200"


def lines(*proof: Proved) -> tuple[str, ...]:
    """The criterion's lines in the pull request, for a task whose red run holds `RAN` and
    whose one answered review gives `proof`."""
    made = task(reviews=(replace(REVIEWED, proof=proof),))
    red = Red(
        ok=True, at=MOMENT, digest="d", inputs=Inputs(tip=TIP, base=BASE), tests=(RAN,)
    )
    criteria = replace(made.task.criteria, criteria=(CRITERION,), red=red)
    record = replace(made, task=replace(made.task, criteria=criteria))
    return pr_criteria.criterion_lines(record, CRITERION)


def test_the_review_s_why_stands_under_the_test_it_judged() -> None:
    evidence = green_proof.evidence(RAN)
    shown = lines(Proved(evidence=evidence, shows=True, why=WHY))
    assert shown[1:] == (
        f"   - `{COMMAND}`: not checked",
        f"     - the review: yes, it fails on the base because the change is absent. {WHY}.",
    )
    other = "the test imports a helper the base does not have."
    refused = lines(Proved(evidence=evidence, shows=False, why=other))
    assert refused[-1] == (
        f"     - the review: no, its failure on the base is no proof. {other}"
    )
    assert lines()[-1] == "     - the review: no review said why it fails on the base"
