"""`lem land merge`: the merge of the open pull request, under the workspace's merge lock.

Under the lock the record and the world are read again (a fetch of origin, the worktree's tip,
the forge's pull request): an intent on record is reconciled with what the forge shows before
any new call, and a new call goes, while only an open pull request is visible, on the owner's
word alone. A new call on the owner's own word goes only with its proof, checked there against
the record read again (`owner_proof.py`); the server's call in his name carries out only an
approval on record (`--standing`). Else the evidence is checked again, the intent is written,
the forge's merge is called with the proposed tip as the head it must have, and its answer is
written (`reconcile.py`). A merge that waits for another task's holds a `MergeWait` in the
journal.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import (
    merge_called,
    merge_count,
    merge_kept,
    merge_lock,
    merge_now,
    merge_word,
    owner_offer,
    reconcile,
)
from lem.app.landing.owner_proof import proven, unheard
from lem.app.tasks import parts
from lem.kernel.errors import Refusal
from lem.model.landing import merge_asked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.app.landing.owner_proof import Hear
    from lem.kernel.envelope import Envelope
    from lem.records.task import Task


def squashes(state: Path, task: Task, history: str) -> bool:
    """Whether the merge of `task` lands one squashed commit, before any world is read: where
    `branch.history` squashes, and always for a feature (`app/tasks/parts.py`)."""
    return history == "squash" or parts.named(state, task)


def locked(
    context: Context,
    asked: merge_asked.Asked,
    say: merge_count.Say = merge_count.on_stderr,
    hear: Hear = unheard,
) -> object:
    """Under the merge lock, on the record and the world read again: reconcile an intent on
    record, else check the proof of the owner's own word for a new call (`hear`) and merge on
    the evidence as it is now (`new_call`)."""
    record = context.record
    stale = merge_asked.tip_refusal(record, asked, context.world)
    if stale is not None:
        raise merge_kept.server_kept(context, stale, asked)
    intent = record.landing.intent if record.landing else None
    if intent is None:
        merge_word.unchecked(asked)
    else:
        found = merge_now.shown(context, intent)
        if not merge_word.explicit(asked, intent, found):
            return reconcile.written(context, record, found, intent.by)
    checked = proven(record, asked, hear)
    if checked.proof is not None and checked.proof.source == "reply":
        owner_offer.check_read(context, checked.proof, checked.review_digest)
    return new_call(context, checked, say)


def new_call(
    context: Context, asked: merge_asked.Asked, say: merge_count.Say
) -> object:
    """A new merge call, on the record read under the lock: the owner's word over a kept
    intent noted first (`merge_word.heard`), then the merge on the evidence as it is now, with
    who merges read once more right before the decision (`merge_now.decided`)."""
    record = context.record
    intent = record.landing.intent if record.landing else None
    if intent is not None:
        record = merge_word.heard(context, record, intent)
    decided = merge_now.decided(context, record, asked)
    if isinstance(decided, Refusal):
        raise reconcile.kept(context, record, decided, asked)
    return merge_called.called(context, record, decided, say, asked=asked)


def act(
    context: Context,
    *,
    asked: merge_asked.Asked,
    say: merge_count.Say = merge_count.on_stderr,
    hear: Hear = unheard,
) -> object:
    """Take the merge lock, read the record and the world again, and merge on what they say
    now (`main:land.merge_locked`), with the proof of the owner's own word as `hear` checks
    it."""
    with merge_lock.held(context):
        refreshed = context.again()
        return locked(refreshed, asked, say, hear)


def run(
    folder: Path,
    slug: str,
    asked: merge_asked.Asked,
    *,
    say: merge_count.Say = merge_count.on_stderr,
    hear: Hear = unheard,
) -> Envelope:
    """`lem land merge SLUG --by owner|merger [--message M] [--via V] [--standing] [--tip T]
    [--checked MOMENT] [--typed SENTENCE | --reply ID]`: the server's call in the owner's
    name with no `--standing` is refused before anything is read; `hear` checks the proof of
    his own word under the merge lock."""
    refused = merge_asked.server_refusal(slug, asked)
    if refused is not None:
        raise refused
    action = partial(act, asked=asked, say=say, hear=hear)
    return merge_kept.landed(folder, slug, action, asked)
