"""The waits of the owner a read may not put in a task that runs without him, a night's too
(`model/owner/way.py`): its one question (`--wait request`), and in a night's task his order
with no task to queue behind (`--order` with no `--after`). Such a task asks him nothing until its
pull request (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, criterion 2): the
session decides the request and logs what it took (decision 24 of that task). Its stop after the
plan (`--plan-only`) is refused too, as `lem task open` refuses it with `--auto`: the stop waits
for his read, and such a task takes the build
(`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, criterion 5).

His order in his words that names no task Lem has is his to settle, also in a task that runs
without him (his answer of 2026-12-10, `docs/plans/2026-12-10-after-order-asks-which-task.md`): the
read with `--order` and no `--after` puts the hold `owner: order` there as in a task with him, whose
place is his Inbox (`model/asks/place.py`, `hold_place`), and the task builds nothing before his
answer. A task on the night's path keeps the refusal (`model/owner/alone.py`, `night_path`): the
night opens backlog items, not his words, and its read takes no order when none fits."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.owner import alone, way

if TYPE_CHECKING:
    from lem.records.task import Task


def refusal(task: Task, wait: str | None, *, order_held: bool) -> Refusal | None:
    """Why the read may not put the wait `wait` on a task that runs without the owner, or his
    order with no task to queue behind (`order_held`) on a task on the night's path; None when
    it may."""
    if not way.autonomous(task):
        return None
    slug = task.slug
    log = log_of(slug)
    if wait == "request":
        return Refusal(
            "autonomous",
            f"{slug} runs without the owner, and Lem asks him nothing until its pull request: "
            "--wait request would put the read's one question to him",
            f"take your guess, read the request with no --wait, and log it: {log}",
        )
    if order_held and alone.night_path(task):
        return Refusal(
            "autonomous",
            f"{slug} is a task of the night, and Lem asks the owner nothing until its pull "
            "request: --order with no --after would hold the task for his answer",
            "queue it with --after for each open task that fits his words, or read it with no "
            f"--order when none fits, and log what you took with his words: {log}",
        )
    return None


def stop_refusal(task: Task, *, stop: bool | None) -> Refusal | None:
    """Why the read may not stop a task that runs without the owner after its plan
    (`--plan-only`); None when it may."""
    if not stop or not way.autonomous(task):
        return None
    slug = task.slug
    return Refusal(
        "auto-plan-only",
        f"{slug} runs without the owner to its pull request, and --plan-only would stop it "
        "after its plan for the owner to read",
        f"read it with no --plan-only, and log the build you took: {log_of(slug)}",
    )


def log_of(slug: str) -> str:
    """The command that logs a choice Lem took for the owner on task `slug`."""
    return (
        f'lem decisions log {slug} --by lem --what QUESTION --chose CHOICE --why "WHY"'
    )
