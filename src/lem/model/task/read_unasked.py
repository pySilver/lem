"""The waits of the owner a read may not put in a task that runs without him, a night's too
(`model/owner/way.py`): its one question (`--wait request`) and his order with no task to queue
behind (`--order` with no `--after`), whose holds go to his Inbox. Such a task asks him nothing
until its pull request (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`,
criterion 2): the session decides the request, and an order that fits no task is read with no
order; either way it logs what it took (decision 24 of that task). Its stop after the plan
(`--plan-only`) is refused too, as `lem task open` refuses it with `--auto`: the stop waits for
his read, and such a task takes the build
(`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, criterion 5)."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.owner import way

if TYPE_CHECKING:
    from lem.records.task import Task


def refusal(task: Task, wait: str | None, *, order_held: bool) -> Refusal | None:
    """Why the read may not put the wait `wait`, or his order with no task to queue behind
    (`order_held`), on a task that runs without the owner; None when it may."""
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
    if order_held:
        return Refusal(
            "autonomous",
            f"{slug} runs without the owner, and Lem asks him nothing until its pull request: "
            "--order with no --after would hold the task for his answer",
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
