"""`lem land next SLUG --record`: where a landing stands, from the task's record alone, with no
fetch of origin, no git and no call to the forge, in the form of `model/landing/record_status.py`
and in plain words (`record_said.py`).

It reads the task's record, every task's record for the front of the merge line, the session's
acts (`acts.jsonl`) for the bases its wakes named, the step lock's file and the process it names
(`checks_watch.status`), and the board server's last look at the forge (`forge.json`). The due step
and who takes it come from the board's rule (`model/owner/due.py`, `model/landing/taker.py`) on the
newest base on record whose tree the record keeps (`on_record.basis`), never from a wake; a landing
that prepares has its step from the record's rows (`record_step.py`), which the board's server
takes while its run at the front of the merge line holds the round (`front_round.py`). The job at
work is a builder span that is open, any step that holds the step lock, or a merge agent that has
not answered (`model/landing/jobs.py`, the rule the server's wake reads too): a wake that reaches
the session after its step started costs one read. The last look also says whether the forge
calls the open pull request conflicting at the proposed tip (`forge.conflicts`, which the server's
conflict duty reads), and the record keeps the refusal of the merge of that tip; which hold waits
for the owner's word is `model/landing/record_held.py`. The session takes the step its `next`
names, and `lem land next SLUG` reads the world when the record cannot name the step on the base
as it is now.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import checks_watch, clean_taken, following, step_release
from lem.app.owner import forge, forge_open, merge_look
from lem.app.sessions import log
from lem.app.sessions.acts import Wake
from lem.app.tasks.listing import hold_line
from lem.kernel import clock
from lem.kernel.envelope import Envelope, Next
from lem.model.landing import (
    fixed,
    jobs,
    merge_front,
    on_record,
    phases,
    record_said,
    record_step,
    taker,
)
from lem.model.landing.front_round import STEPS
from lem.model.landing.record_held import kind_of, owned, owners, refusal_of
from lem.model.landing.record_status import End, Job, Looked, Standing
from lem.model.landing.world import Due
from lem.model.owner import due
from lem.model.owner.looks import MergeBasis
from lem.records.landing.record import Landing
from lem.store import places, survey

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

type Bases = tuple[on_record.Known | None, on_record.Known | None]
WORKS = "a job of the task works: its end, or the board's server, wakes the session"
REPAIRS = (
    "the end of the checks on record holds the task: its repair is the session's step"
)
LOOKS = "it reads the world and names the step on the base as it is now"
STOPS = "the owner stopped the checks on this tip: the landing waits for his next word"
CONFLICTS = (
    "GitHub calls the pull request conflicting at the proposed tip: the session brings it "
    "onto the base by the steps of `stages/conflict.md`"
)
SERVES = (
    "the board's server takes this step of its run at the front of the merge line: a stop of "
    "its run gives the step to the session, and wakes it"
)
# No tip on record is joined to another by the items `file` committed: only git shows it.
UNJOINED: frozenset[str] = frozenset()


def status_now(folder: Path, slug: str) -> Envelope:
    """Where the landing of the task `slug` stands, from its record alone."""
    state = places.workspace(folder).state
    record = step_release.observed(state, slug)
    found = standing(folder, state, record)
    encoded = msgspec.Raw(msgspec.json.encode(found))
    return Envelope(
        ok=True, outcome=encoded, say=record_said.said(found), following=then(found)
    )


def standing(folder: Path, state: Path, record: Record) -> Standing:
    """Where the task's landing stands, read from the record and the files beside it."""
    bases = based(state, record)
    watch = checks_watch.status(folder, record.task.slug)
    step, from_rows = stepped(state, record, bases[0])
    look = forge.read(state)
    return owned(
        Standing(
            task=record.task.slug,
            status=record.task.status,
            phase=None if record.landing is None else record.landing.phase,
            hold=kind_of(record.task.hold),
            hold_line=hold_line(record.task.hold),
            hold_owner=owners(record.task.hold),
            step=step.step,
            why=step.why,
            actor=step.actor,
            record_step=from_rows,
            base=bases[0],
            moved=bases[1],
            tip=on_record.tip(record),
            job=job_of(record, watch, bases),
            end=end_of(record),
            conflict=record.task.status == "open" and forge.conflicts(look, record),
            refused=refusal_of(record),
            overdue=watch.overdue,
            overdue_say=watch.say,
            looked=looked_of(look, record.task.slug),
        )
    )


def based(state: Path, record: Record) -> Bases:
    """The newest base on record with its tree, and the newer base a later record names: a
    start of the merge agent, the rebase, or a wake of the session."""
    landing = record.landing or Landing()
    known = on_record.basis(landing)
    named = on_record.named(landing) + woken(state, record.task.slug)
    return known, on_record.newer(known, named)


def woken(state: Path, slug: str) -> tuple[on_record.Known, ...]:
    """The base commit each wake of the task's session named, with its moment."""
    acts = log.read(places.task_folder(state, slug))
    return tuple(
        on_record.Known(base=act.base, source="wake", at=act.at)
        for act in acts
        if isinstance(act, Wake) and act.base is not None
    )


def stepped(
    state: Path, record: Record, known: on_record.Known | None
) -> tuple[Due, bool]:
    """The due step with who takes it, and whether it is the record's row of a landing that
    prepares: what the record alone decides, the step of an open pull request on the basis
    `known`, else the record's row."""
    settled = phases.settled(record)
    if settled is not None:
        return taker.taken(record, settled, clean_taken.facts(state, record)), False
    if record.task.status == "open":
        return opened(state, record, known), False
    return taker.taken(record, record_step.preparing(record), taker.Facts()), True


def opened(state: Path, record: Record, known: on_record.Known | None) -> Due:
    """The due step of an open pull request with who takes it, by the board's rule over the
    basis `known` and the front of every task's record, which reads no settings: who lands
    is each proposal's own view (`land=None`, as `merge.authority` reads it)."""
    basis = MergeBasis(
        base=None if known is None else known.base,
        tree=None if known is None else known.tree,
        feature=clean_taken.facts(state, record).feature,
        front=merge_front.front(survey.records(state).readable, land=None),
    )
    look = merge_look.look(record, basis)
    found = due.due_of(look) or due.WAITS
    return taker.taken(record, found, due.facts_of(look))


def job_of(record: Record, watch: checks_watch.Status, bases: Bases) -> Job | None:
    """The job of the task at work: a builder span that is open, the run of the checks or
    another step that holds the step lock, or a merge agent that has not answered."""
    span = jobs.building(record)
    if span is not None:
        return Job(kind="builder", name=span.job, since=span.start)
    if watch.running:
        return Job(kind="checks", since=watch.since, pid=watch.pid)
    if watch.step is not None:
        return Job(kind="step", name=watch.step)
    return merger(record, bases)


def merger(record: Record, bases: Bases) -> Job | None:
    """The merge agent started on the proposed tip and the newest base on record that has not
    answered, as the server's wake reads it (`jobs.dispatched`)."""
    known, moved = bases
    newest = moved or known
    start = None if newest is None else jobs.dispatched(record, newest.base)
    if start is None:
        return None
    return Job(kind="merger", name=str(start.number), since=start.at)


def end_of(record: Record) -> End | None:
    """The end of the checks that holds the task on the newest tip on record (`fixed.held_on`):
    a repair's new commit releases it once a step puts that commit on record."""
    tip = on_record.tip(record)
    end = fixed.held_on(record, tip, UNJOINED.__contains__)
    if end is None:
        return None
    outcome, at = end.outcome, end.at
    return End(outcome=outcome, say=end.say, tip=end.tip, at=at)


def looked_of(look: forge.Look, slug: str) -> Looked:
    """The board server's last look `look` that saw the task's pull request; else the
    workspace's last look, which makes no claim about this pull request; or why the file did
    not read."""
    if look.said is not None:
        return Looked(said=look.said)
    pull = forge_open.looks_of(look).get(slug)
    at = pull or look.looked
    if at is None:
        return Looked()
    seconds = max(0, int((clock.now() - at).total_seconds()))
    return Looked(at=at, seconds=seconds, of="workspace" if pull is None else "pull")


def then(found: Standing) -> Next:
    """What comes next for the session: a wait while a job works, the conflict's steps while the
    forge calls the pull request conflicting, a wait for the owner's word after his stop of the
    checks, the repair of another end of the checks that holds the task, `lem land next SLUG`
    where the record cannot name the step on the base as it is now (a newer base on record, a
    row of a landing that prepares, a merge of its own), a wait while the step is not its own,
    else the due step's command. A step of the front's run that the board's server takes is a
    wait until a stop line of its run gives the round back (`front_round.py`); after it, the
    record's row is the session's, and `lem land next SLUG` names the step, the explainer
    among them."""
    slug = found.task
    look = f"lem land next {slug}"
    if found.job is not None:
        return Next(act="wait", why=WORKS)
    held = held_next(found)
    if held is not None:
        return held
    own = found.actor == taker.SESSION
    if found.moved is not None or (
        own and (found.record_step or found.step == "merge")
    ):
        return Next(act="run", command=look, why=f"{look}: {LOOKS}")
    if not own:
        return Next(act="wait", why=served(found))
    shown = Due(step=found.step, why=found.why, actor=found.actor)
    return following.following(slug, shown)


def served(found: Standing) -> str:
    """Why the session waits for a step that is not its own: the board's server's run of the
    front takes it, or the step's own why."""
    serves = found.actor == taker.SERVER and found.step in STEPS
    return SERVES if serves else found.why


def held_next(found: Standing) -> Next | None:
    """What comes next for the session while the forge's conflict or an end of the checks holds
    the task: the conflict's steps, a wait for the owner's word after his stop of the checks, or
    the repair of another end; None while neither holds it."""
    slug = found.task
    if found.conflict and found.hold is None:
        start = f"lem land start {slug} --conflicting"
        return Next(act="run", command=start, why=CONFLICTS)
    end = found.end
    if end is not None and end.outcome == fixed.STOP:
        return Next(act="wait", why=STOPS)
    if end is not None and found.actor == taker.SESSION:
        return Next(act="run", command=f"lem land next {slug}", why=REPAIRS)
    return None
