"""The owner's word on a start again and its intent
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`,
"How it works", steps 1 to 3; criteria 1, 2 and 4, decisions 2 and 6).

Step 1 runs with nothing written and no check stopped: the task ended, his word does not prove it,
or a refusal of the task, its git or its probes (`again_refusals.py`). Step 2 runs under the old
task's step lock: the refusals the record and the forge answer run again, the drop's
`merged_refusal` too.
A refusal of step 1 or 2 in a run whose proof held spends that proof: it writes a new ask into
`again.json`, and nothing else, so that only a word of his after that refusal proves the next run.

Step 3 writes the intent: the new slug, its branch, the commit of the base it starts from (origin's
base after a fetch, as every resume takes it; the local base when the fetch fails, with the fetch's
line), and his word. It reserves the new branch at that commit first, so that a branch of that
name here or on origin refuses the start again before its pull request closes or a queued task
names the new one, and spends his word as the refusals before it do. From then on a run again
reads the intent and never his Inbox or his session, and takes the branch it reserved. An intent
that is there already is taken as it is.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import (
    again_file,
    again_new,
    again_refusals,
    again_word,
    drop,
    heads,
    ports,
    worktree,
)
from lem.app.tasks.where import own_branch
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.task import again_task, resumes
from lem.records.again import Intent
from lem.settings.load import team_of
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.wiring import Ports
    from lem.ports.plannotator_messages import Put
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record
    from lem.store.places import Workspace


def spending(check: Callable[[], None], where: Workspace, slug: str) -> None:
    """Run `check`; on its refusal, spend the owner's word that held before it is raised."""
    try:
        check()
    except Refusal:
        again_file.spent(where, slug, clock.now())
        raise


def proven(
    folder: Path,
    where: Workspace,
    record: Record,
    given: tuple[again_word.Proof, Put | None],
) -> OwnerWord:
    """Step 1: the owner's word that the call proves, once every refusal of the task, its git
    and its probes passed; nothing is written but a spent word."""
    again_refusals.ended(record)
    slug = record.task.slug
    said = again_word.heard(folder, record, again_file.read(where, slug), given)
    check = partial(again_refusals.checked, ports.bound(where), where, record)
    spending(check, where, slug)
    return said


def rechecked(given: Ports, where: Workspace, record: Record) -> None:
    """Step 2: the refusals the record and the forge answer, under the step lock."""
    again_refusals.ended(record)
    again_refusals.parts(where, record)
    drop.merged_refusal(given, where, record)


def start_of(given: Ports, where: Workspace, record: Record) -> tuple[str, str | None]:
    """The commit the new branch starts from, after a fetch, and the fetch's line when it did
    not run; refused when git names no commit there."""
    source = worktree.start_of(given, where, record, None)
    source, said = heads.fetched(given, where.checkout, source)
    start = given.git.tip(where.checkout, source)
    if start is None:
        slug = record.task.slug
        raise Refusal(
            "again-base",
            f"git names no commit at {source}, where the new task of {slug} starts: nothing "
            "was started",
            "the owner fetches the base or puts it right, then the start again runs again",
        )
    return start, said


def intent_of(
    given: Ports, where: Workspace, record: Record, word: OwnerWord
) -> Intent:
    """The intent of the start again of the task of `record`: the new slug, its branch, the
    commit it starts from after a fetch, and the owner's word."""
    new = resumes.next_slug(record.task.slug, tasks.every(where.state))
    branch = f"{again_task.type_of(record.task)}/{new}"
    start, said = start_of(given, where, record)
    return Intent(
        new=new,
        branch=own_branch(branch, team_of(where.checkout).branch),
        start=start,
        said=said,
        word=word,
        at=clock.now(),
    )


def intended(given: Ports, where: Workspace, slug: str, word: OwnerWord) -> Intent:
    """Steps 2 and 3, under the step lock: the refusals again, then the new branch reserved
    and the intent; one on record already is taken as it is."""
    found = again_file.pending(where, slug)
    if found is not None:
        return found
    record = tasks.read(where.state, slug)
    spending(partial(rechecked, given, where, record), where, slug)
    intent = intent_of(given, where, record, word)
    spending(partial(again_new.reserved, given, where.checkout, intent), where, slug)
    return again_file.intended(where, slug, intent)
