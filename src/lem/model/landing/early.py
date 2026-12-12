"""The rules of the early work of a fast task's landing: the early read of the change and the
draft of the pull request's page, which start while the checks run (`lem land early SLUG`,
`app/landing/early.py`).

The early work belongs to one run of the checks, named by the run id of the checks' step lock
(`store/steps.py:Holder.run`, a fresh uuid for each run): its folder is `early/RUN/` in the
task's folder, where the early read writes its answer (`review.json`) and the draft's builder
writes the draft (`draft/`, its file `done` with the run id last). `lem land early` publishes its
briefs only while that run holds the lock, so the tip and the base they name are those the checks
run on. It refuses a task on the standard track, whose polish pass changes the tip after the
first checks; a task whose checks hold no lock now, as when the run ended before the session took
the line; and a landing whose due step is not the checks.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing.propose_facts import small

if TYPE_CHECKING:
    from lem.model.landing.world import Due
    from lem.records.record import Record

# The word of the line `lem: SLUG early` the checks' step tells the task's session.
EARLY = "early"
# The step of the checks, as the lock names it and as it is due.
CHECKS = "checks"
# The folder of a run's early work in the task's folder, by the run id, and what is in it: the
# early read's answer, the draft's folder, and the draft's last file, which holds the run id.
FOLDER = "early/{0}"
ANSWER = "early/{0}/review.json"
DRAFT = "early/{0}/draft"
DONE = "early/{0}/draft/done"


def line(slug: str) -> str:
    """The line the checks' step of a fast task tells the task's session."""
    return f"lem: {slug} {EARLY}"


def track(record: Record) -> Refusal | None:
    """Refuse the early work of a task on the standard track: nothing is wrong."""
    if small(record):
        return None
    slug = record.task.slug
    return Refusal(
        "standard-track",
        f"{slug} takes the standard track, which has no early read: nothing is wrong",
        "the landing goes on as it is: the polish pass, then the checks, then the review",
    )


def holding(
    slug: str, step: str | None, run: str | None, ended: str | None
) -> str | Refusal:
    """The run id of the checks' step that holds the lock now (its step `step` and run `run`),
    or the refusal of the early work when none does, with the outcome `ended` of the newest end
    of the checks."""
    if step == CHECKS and run is not None:
        return run
    last = f"their last run ended {ended}" if ended else "no run of them ended yet"
    return Refusal(
        "no-checks",
        f"no run of the checks of {slug} holds the task's lock now ({last}): a run that told "
        "the line ended before the session took it, and the review reads the whole change "
        "after the checks",
        f"`lem land next {slug}` names the step that is due",
    )


def due_at_checks(slug: str, due: Due) -> Refusal | None:
    """Refuse the early work of a landing whose due step is not the checks."""
    if due.step == CHECKS:
        return None
    return Refusal(
        "not-checks",
        f"the landing of {slug} is due at `{due.step}`, past the checks: {due.why}",
        f"`lem land next {slug}` names the step that is due",
    )
