"""The merge agent's brief: the standing text it follows, by its absolute path under Lem's
root (`ROOT`), the facts of the task as JSON (`merge_facts.py`), and the path from the
repository's root of the proposed tip's explainer page where it is made (`pr_explainers.py`),
which the review names after its results; published once for each dispatch at a path named by
the tip and the base it reads, the round and the dispatch's number (`main:land.brief_file`).

The brief of a later base never takes the place of the one an agent was started with, and a
fresh agent asked again on the same seat reads the same brief. A stand-in, or a seat the
settings changed, is a new dispatch with a brief of its own, whose facts name the stand-in;
the brief the agent before it read stays as it was (`merge_dispatch.py`).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import merge_dispatch, merge_facts, pr_explainers
from lem.app.sessions.seating import Shown
from lem.kernel import files, paths
from lem.kernel.errors import Refusal
from lem.records.base import Frozen, Sha
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.records.landing.propose import Proposed
    from lem.records.landing.record import Pull
    from lem.records.record import Record

# Lem's root by the name of Homebrew's `opt` link where one holds it, never by the folder of
# the Lem that wrote the brief, which an update removes: the name a brief kept for a repeated
# start still reads after an update (`paths.lasting`), and the folder `lem seat run` gives a
# reader to read (`cli/seat/run.py:read_of`).
ROOT = paths.lasting(paths.root())
STANDING = ROOT / "skills" / "lem" / "prompts" / "merge.md"
# The first line of every brief: the standing text by its absolute path, so that a reader with
# no shell, or with a sandbox that does not reach Lem's home, runs no `lem` command for it.
FOLLOW = (
    f"Read `{STANDING}` and follow it; Lem's root, which holds each file of Lem that it names, "
    f"is `{ROOT}`. When you cannot read it, stop and say so. Your reply is the review, in the "
    "form that file gives, and nothing else: its first line `Verdict: merge.` or `Verdict: "
    "call.` with one sentence of why, on a moved base its second line `Base: safe.` or `Base: "
    "another round.` with one sentence of why, and for a gap a builder can close `Verdict: "
    "call.` alone on the first line and `Gap:` with one sentence on the line after the "
    "verdict, or after the base line; for a call that found something to repair or check, "
    "right after those lines, `Failure:`, `Risk:`, `Fix:` or `Check:`, and after a `Fix:` "
    "inside what the owner approved `Recommended: Repair.` with one sentence of why, each on "
    "a line of its own; then the results in five lines at most, and the explainer page's path."
)
BODY = (
    "{0}\n\nThe facts of this task, as `lem land merge-review` gave them:\n\n"
    "```json\n{1}\n```\n{2}"
)
EXPLAINER = "\nThe explainer page of this tip, from the repository's root: `{0}`\n"


class Brief(Frozen, frozen=True, kw_only=True):
    """The brief the merge agent reads: its path, the tip and base it is of, the seat it
    starts on, and the number of its dispatch, which the reply carries back."""

    brief: str
    tip: Sha
    base: Sha
    seat: Shown
    dispatch: int


def proposal_of(record: Record) -> tuple[Pull, Proposed]:
    """The pull request and the proposal the brief is of, or why there is none to read."""
    landing = record.landing or Landing()
    if landing.pull is None or landing.proposed is None:
        slug = record.task.slug
        raise Refusal(
            "no-pull",
            f"{slug} proposes no pull request yet",
            f"lem land propose {slug}",
        )
    return landing.pull, landing.proposed


def explainer_line(context: Context, tip: Sha) -> str:
    """The line that names the explainer page of `tip` by its path from the repository's
    root, or nothing while its file is not there."""
    slug = context.record.task.slug
    found = pr_explainers.made(context.folder, tip)
    paths = (pr_explainers.path_of(slug, one) for one in found)
    return "".join(map(EXPLAINER.format, paths))


def text_of(context: Context, read: tuple[Pull, Proposed]) -> bytes:
    """The brief's text: the line that names the standing text, the facts, then the line of
    the explainer page."""
    landing = context.record.landing or Landing()
    facts = msgspec.json.encode(merge_facts.facts_of(context, landing, read))
    shown = msgspec.json.format(facts, indent=2).decode()
    page = explainer_line(context, read[1].tip)
    return BODY.format(FOLLOW, shown, page).encode()


def published(context: Context) -> Brief:
    """Start the merge agent on the seat in use (a stand-in while one holds): its dispatch on
    record, and its brief published once; a dispatch repeated reads the brief it had."""
    read = proposal_of(context.record)
    dispatch, shown = merge_dispatch.dispatched(context, read[1].tip)
    path = context.folder / dispatch.brief
    if not path.is_file():
        files.publish(path, text_of(context, read))
    return Brief(
        brief=str(path),
        tip=dispatch.tip,
        base=dispatch.base,
        seat=shown,
        dispatch=dispatch.number,
    )
