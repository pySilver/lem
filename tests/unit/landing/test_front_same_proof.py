"""The front's run is the server's only while nothing but the base changed since the authority
(criterion 6 of `docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 2): the
owner's approval keeps the digest of the criteria with their tests, and when the test that proves
a criterion changed since, or the approval is of the release before and keeps no digest, the
`start` on the moved base is the session's, as today.

The test of criterion 1 has not run yet, so the request is not green for it, and the owner
approved it with that reason: a change of the test of the criterion keeps the reason's words and the
criteria's mark (`contract.mark` holds no test), so his approval stands after it, and only the
digest tells the two apart."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import taker
from lem.model.owner import due
from lem.records.criterion import CriterionTest
from unit.landing.front_line import EXPORT, at, authorized, front_look
from unit.landing.merges import opened
from unit.landing.test_review_stop_front import approved, named

if TYPE_CHECKING:
    from lem.records.record import Record

# The test that proves criterion 1 when the owner approved, and the one that proves it after.
LOGIN = CriterionTest(
    command=".venv/bin/python -I -B tests --level unit tests/unit/test_login.py",
    files=("tests/unit/test_login.py",),
)
SIGN_IN = CriterionTest(
    command=".venv/bin/python -I -B tests --level unit tests/unit/test_sign_in.py",
    files=("tests/unit/test_sign_in.py",),
)


def proved_by(record: Record, test: CriterionTest) -> Record:
    """The record with criterion 1 proved by `test`."""
    criteria = record.task.criteria
    first = replace(criteria.criteria[0], tests=(test,), no_test=None)
    task = replace(record.task, criteria=replace(criteria, criteria=(first,)))
    return replace(record, task=task)


def test_a_test_changed_since_the_approval_gives_the_run_to_the_session() -> None:
    """`export-notes`, approved at 10:00, holds the front on a moved base: its `start` is the
    server's; after the test of its criterion 1 changed, the `start` is its session's; and an
    approval with no digest, as the release before wrote it, leaves it to the session too."""
    old = approved(proved_by(named(opened(reads=()), EXPORT), LOGIN), at(10))
    record = authorized(old)
    changed = proved_by(record, SIGN_IN)
    found = [due.actor_of(front_look(one)) for one in (record, changed, old)]
    assert found == [taker.SERVER, taker.SESSION, taker.SESSION]
