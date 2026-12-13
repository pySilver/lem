"""What `lem land explainer` says (`explainer_page.py`; for a proposal `explainer_told.py` too):
the page owed and the builder that makes it, why none is owed, the builder's end on record, and the
refusal of a tip that is not the newest read's."""

import shlex
from typing import TYPE_CHECKING

import msgspec

from lem.kernel.envelope import Envelope, Next
from lem.kernel.errors import Refusal
from lem.model.landing.last_look import Since
from lem.model.task import span_forms
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.landing.explainer import Page
    from lem.records.landing.propose import MergeRead

# The standing text of the builder's job, by its place in the plugin.
JOB = 'prompts/landing-explainer.md, "The explainer page"'


class Owed(Frozen, frozen=True, kw_only=True):
    """The task, the tip the page is of, whether its page is owed and why not, the page's
    path, the builder's drafts (the page, its Markdown version and, for a proposal, its
    picture), and its inputs: the merge agent's review of a read that calls the owner, or for a
    proposal the landing's round, the base its checks ran on, the round's review or the line that
    says it gave no usable answer, the criteria, the report, the notes of the pull request, the
    file of the lines Lem gives the page (`lines`: the verdict, the checks, each criterion with
    what proves it, each decision and what keeps the request from green, `explainer_given.py`),
    and the owner's last look the page opens with (`since`, None on a first look:
    `model/landing/last_look.py`); the folder of the early page's draft of the run of the checks
    that passed on the tip, which the builder finishes the page from (`early`, a proposal's
    only, `explainer_inputs.early_draft`); the pull request; and, for a page that stands through
    a clean rebase, the tip proposed before whose page and picture Lem copied under this tip with
    no builder (`stood`, `explainer_kept.copied`); and, for a page after a builder's repair of a
    conflict, the tip proposed before whose page the builder starts from (`kept`), the path of
    that page's Markdown version (`kept_page`), the parts to make again by their names on the page
    (`remake`), the conflict files, the files the builder changed beyond them (`edited`), the
    `git range-diff` command from the old change to the new one for both and the `git log` command
    of the base's commits that touched them since the old base (`explainer_repaired.py`)."""

    task: str
    tip: str | None = None
    owed: bool = False
    why: str | None = None
    page: str | None = None
    draft: str | None = None
    markdown: str | None = None
    picture: str | None = None
    review: str | None = None
    pull: str | None = None
    round: int | None = None
    base: str | None = None
    review_line: str | None = None
    criteria: str | None = None
    report: str | None = None
    since: Since | None = None
    notes: str | None = None
    lines: str | None = None
    early: str | None = None
    stood: str | None = None
    kept: str | None = None
    kept_page: str | None = None
    remake: tuple[str, ...] = ()
    conflict: tuple[str, ...] = ()
    edited: tuple[str, ...] = ()
    range_diff: str | None = None
    base_log: str | None = None


def quoted(path: str | None) -> str:
    """`path` as a word of a shell command, quoted when it holds a space or another sign the
    shell splits on, so that the command runs as Lem gives it."""
    return shlex.quote(path or "")


def builder(said: Owed) -> Next:
    """The builder that makes the page of a read that calls the owner on a pull request that is
    open, with the commands that write its end."""
    slug, tip = said.task, said.tip
    made = (
        f"lem land explainer {slug} --tip {tip} --made --page {quoted(said.draft)} "
        f"--markdown {quoted(said.markdown)}"
    )
    missing = f'lem land explainer {slug} --tip {tip} --missing "WHY"'
    paths = (said.draft, said.markdown, said.review)
    return Next(
        act="spawn",
        job=span_forms.EXPLAINER_JOB,
        command=made,
        paths=tuple(path for path in paths if path),
        why=(
            f"a builder makes the explainer page of the pull request {said.pull} at {tip}, "
            f"as {JOB} says, and writes it to {said.draft} and its Markdown version to "
            f"{said.markdown} only. When it replies that the page is there, run {made}, "
            f"which keeps the page whole at {said.page}; when it gives up or ends with no "
            f"page, run {missing} with its reason. The owner's merge question went without "
            "the page: it stays in the task's folder, and the board lists it"
        ),
    )


def owed_envelope(said: Owed, following: Next | None = None) -> Envelope:
    """The page owed and its builder, or why none is owed."""
    found = following or builder(said)
    if not said.owed:
        found = Next(act="done", why=said.why)
    return Envelope(
        ok=True, outcome=msgspec.Raw(msgspec.json.encode(said)), following=found
    )


def ended_envelope(slug: str, page: Page) -> Envelope:
    """The builder's end on record, for a pull request that is open."""
    said = "the page" if page.made else f"the line that says why: {page.why}"
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(page)),
        following=Next(
            act="done",
            why=(
                f"the page of {slug} is kept with {said}; the owner's merge question that went "
                "stays as it is"
            ),
        ),
    )


def not_newest(slug: str, tip: str, read: MergeRead | None) -> Refusal:
    """The refusal of a tip that is not the tip of the newest read that calls the owner."""
    newest = (
        "no read of the merge agent calls the owner"
        if read is None
        else f"the newest read that calls the owner is of {read.tip}"
    )
    return Refusal(
        "not-newest",
        f"{tip} is not the tip of the newest read that calls the owner on {slug}: {newest}",
        f"lem land explainer {slug} names the page owed now; a page of an earlier tip goes "
        "with no message",
    )
