"""`lem land polish SLUG --done`: the check of what the polish pass committed, and the pass
kept (`land.cmd_polish` on `main`). The check of the criteria runs in a place of the machine,
after the gate, as a landing's does, only when the criteria name a test; with none it takes no
place (`polish_run.py`). A refusal goes back to a builder with the same job and the step's
message; `base-broke` goes to the landing's repair builder.

The freeze comes first, on the plan's text at the pass's start and at the tip: it leaves out
the files of the tests Lem named as broken by the base during this pass, and a plan whose one
change is files added to their lines (`polish.frozen`). Only after it, and only when the plan
changed, the plan is taken into the record, as the pass's start takes it (`checks_take.taken`),
so that a test line a repair changed is on record with no `lem criteria record`. A red run of
the criteria runs its tests that fail on the branch again at the pass's start, and those red
there too are the base's (`checks_again.at_done`)."""

import copy
from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import (
    changes,
    checks_diff,
    checks_ready,
    checks_record,
    checks_take,
    polish_run,
)
from lem.model.landing import polish
from lem.records.landing.start import Polished

# Each commit of the pass with the paths it changed.
type ByCommit = dict[str, tuple[str, ...]]
# The plan's text at the pass's start and at the tip, each None when it is no text there.
type Texts = tuple[str | None, str | None]

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.records.record import Record


def kept(record: Record, *, polished: Polished) -> Record:
    """The record with the pass done, and its span ended."""
    changed = changes.landing(record, polished=polished)
    return checks_record.closed(changed, name="polish", at=polished.at)


def touched(context: frame.Context, before: str, tip: str) -> tuple[str, ...]:
    """Each file of the contract the pass changed, with the commits that changed it; the
    freeze reads the plan's text at the pass's start and at the tip (`plan_texts`)."""
    worktree = context.worktree
    differs = set(checks_diff.paths(worktree, before, tip))
    commits = context.ports.git.commits(worktree, before, tip)
    by_commit = {one.sha: checks_diff.touched(worktree, one.sha) for one in commits}
    return tuple(
        named_by(path, by_commit)
        for path in frozen_of(context, before, tip)
        if path in differs
    )


def frozen_of(context: frame.Context, before: str, tip: str) -> tuple[str, ...]:
    """What the pass may not change, with the plan's texts at its start and at the tip."""
    start, now = plan_texts(context, before, tip)
    return polish.frozen(context.record, start=start, tip=now)


def plan_texts(context: frame.Context, before: str, tip: str) -> Texts:
    """The plan's text at the pass's start and at the tip, as git holds it at each; None for
    a commit where it is no file, or no UTF-8 text, which keeps the plan frozen."""
    plan = context.record.task.plan
    if plan is None:
        return None, None
    return (
        text_at(context, before, plan.path),
        text_at(context, tip, plan.path),
    )


def text_at(context: frame.Context, rev: str, path: str) -> str | None:
    """The text of `path` at the commit `rev`; None when it is no file there, or no UTF-8."""
    raw = context.ports.git.show(context.worktree, rev, path)
    if raw is None:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def named_by(path: str, by_commit: ByCommit) -> str:
    """A file of the contract with the commits that changed it."""
    shas = (sha for sha, paths in by_commit.items() if path in paths)
    listed = ", ".join(sha[: polish.SHORT] for sha in shas)
    return f"{path} (by {listed})"


def filed_of(context: frame.Context, before: str, tip: str) -> tuple[str, ...]:
    """The backlog items the pass added."""
    folder = f"{polish.BACKLOG}/"
    added = checks_diff.added(context.worktree, before, tip)
    return tuple(path for path in added if path.startswith(folder))


def before_of(context: frame.Context) -> str:
    """The tip the pass started at, once what the pass did may be kept."""
    record = context.record
    refused = polish.small(record) or polish.unstarted(
        record, clean=context.world.clean
    )
    if refused is not None:
        raise refused
    landing = record.landing
    before = landing.polished.before if landing and landing.polished else ""
    tip = context.world.tip or ""
    if not context.ports.git.is_ancestor(context.worktree, before, tip):
        raise polish.rewritten(before, record.task.slug)
    refused = polish.kept_back(touched(context, before, tip))
    if refused is not None:
        raise refused
    return before


def taken(context: frame.Context, before: str) -> frame.Context:
    """The context with the plan taken into the record, when the pass changed the plan: by
    then the freeze let only files added to the line of a named test through."""
    tip = context.world.tip or ""
    start, now = plan_texts(context, before, tip)
    if start == now:
        return context
    return copy.replace(context, record=checks_take.taken(context))


def finished(context: frame.Context) -> Polished:
    """Check what the pass committed, and keep it, with its span ended."""
    before = before_of(context)
    held = taken(context, before)
    tip = held.world.tip or ""
    commits = len(held.ports.git.commits(held.worktree, before, tip))
    done = Polished(
        before=before,
        after=tip,
        commits=commits,
        filed=filed_of(held, before, tip),
        run=polish_run.run_of(held, commits, before),
        at=held.world.now,
    )
    checks_ready.written(held, partial(kept, polished=done))
    return done
