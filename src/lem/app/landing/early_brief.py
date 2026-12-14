"""The two briefs `lem land early SLUG` publishes in the run's folder, `early/RUN/` of the task's
folder (`model/landing/early.py`), each naming the run of the checks by its id, the tip and the
base it runs on.

The early read's brief holds the inputs of the review's brief (`review_brief.py`) with no proof,
since no test of this run has printed yet, and the attempt and the floor of the review of the
change that is due after a pass, and the path of the early read's answer. The early page's brief
holds the request, the criteria, the report, the range, and the draft's folder of the run, never
a path under `explainer-draft/`, whose files `explainer_made.drafts_of` names by the tip alone:
a late draft of a red run on the same tip cannot write over the files of the page the pull
request carries. Each brief is named by its digest, so that the line taken twice in one run
publishes the same files, or new ones beside them.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import explainer_inputs, propose_seen, review_brief, review_facts
from lem.kernel import files
from lem.model.landing import early, review_due
from lem.records.base import Frozen
from lem.records.landing.record import Landing
from lem.records.landing.review import Reviewed
from lem.settings.load import team_of

if TYPE_CHECKING:
    from lem.app.landing.frame import Context

# The characters of the digest that names a published brief.
SHORT = 12


class Read(Frozen, frozen=True, kw_only=True):
    """The early read's brief: the run, its tip and base; the attempt, the round and the floor
    of the review of the change that is due after a pass, and why; each reason the request is
    careful, the track, the plan's tasks, the change's lines and whether it is read in parts,
    the reviews before it, the review's inputs with no proof, the run's folder, and where the
    early read writes its answer."""

    task: str
    run: str
    tip: str
    base: str
    attempt: int
    round: int
    floor: str
    floor_why: str
    careful: tuple[str, ...] = ()
    small: bool
    tasks: int | None = None
    lines: int
    in_parts: bool
    reads: tuple[Reviewed, ...] = ()
    inputs: review_brief.Inputs
    folder: str
    answer: str


class Page(Frozen, frozen=True, kw_only=True):
    """The early page's brief: the run, its tip and base, the request, the criteria and the
    report, each where its file is, the range, the draft's folder of the run, and the file the
    draft's builder writes last, with the run id."""

    task: str
    run: str
    tip: str
    base: str
    request: str | None = None
    criteria: str | None = None
    report: str | None = None
    range: str
    draft: str
    done: str


def read_of(context: Context, run: str) -> tuple[Read, review_facts.Gathered]:
    """The early read's brief of the run `run`, and the facts it was made from."""
    found = review_facts.gathered(context)
    careful = review_facts.facts(context, found).careful
    landing, task = context.record.landing or Landing(), context.record.task
    least = review_due.floor(context.record, careful)
    return Read(
        task=task.slug,
        run=run,
        tip=context.world.tip or "",
        base=context.world.base,
        attempt=len(landing.reviews) + 1,
        round=review_brief.round_of(landing, None, None),
        floor=least.kind,
        floor_why=least.why,
        careful=careful,
        small=early.track(context.record) is None,
        tasks=task.plan.tasks if task.plan else None,
        lines=found.lines,
        in_parts=found.lines > review_brief.READ_AT,
        reads=landing.reviews,
        inputs=inputs_of(context, found),
        folder=str(context.folder / early.FOLDER.format(run)),
        answer=str(context.folder / early.ANSWER.format(run)),
    ), found


def inputs_of(context: Context, found: review_facts.Gathered) -> review_brief.Inputs:
    """The review's inputs, with no proof: no test of the run printed yet."""
    topics = team_of(context.workspace.checkout).flow.topics
    made = review_brief.inputs(context, found, topics)
    return msgspec.structs.replace(made, proof=(), overlaid=())


def page_of(context: Context, run: str) -> Page:
    """The early page's brief of the run `run`."""
    folder = context.folder
    given = explainer_inputs.Given(
        record=context.record, folder=folder, worktree=context.worktree
    )
    return Page(
        task=context.record.task.slug,
        run=run,
        tip=context.world.tip or "",
        base=context.world.base,
        request=explainer_inputs.present(folder / "task.md"),
        criteria=explainer_inputs.criteria_of(given),
        report=explainer_inputs.present(folder / explainer_inputs.REPORT),
        range="..".join(propose_seen.span(context)),
        draft=str(folder / early.DRAFT.format(run)),
        done=str(folder / early.DONE.format(run)),
    )


def published(context: Context, run: str) -> tuple[str, str]:
    """Publish both briefs of the run `run` in its folder, with the files beside the early
    read's at the paths its inputs name (`review_brief.beside`: the backlog's lists and the
    lines the change removes), and give their paths in the task's folder."""
    read, found = read_of(context, run)
    review_brief.beside(context.folder, found)
    return (
        named(context, run, "read", read),
        named(context, run, "page", page_of(context, run)),
    )


def named(context: Context, run: str, kind: str, brief: Read | Page) -> str:
    """Publish `brief` as `early/RUN/KIND-DIGEST.json`, and give that path."""
    encoded = msgspec.json.format(msgspec.json.encode(brief))
    short = files.digest(encoded)[:SHORT]
    folder = early.FOLDER.format(run)
    path = f"{folder}/{kind}-{short}.json"
    files.publish(context.folder / path, encoded)
    return path
