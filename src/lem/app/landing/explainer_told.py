"""What `lem land explainer` says while the landing prepares (`explainer_round.py`,
`explainer_end.py`): the builder of the proposal's page with the commands that write its end, the
`--made` of which takes the page's picture, and after a builder's repair of a conflict the old page
it starts from with the parts it makes again (`explainer_repaired.py`), the end that blocks when no
builder can make the page, the page of the tip proposed before that stands for the tip with no
builder, and what comes after an end on record: the proposal, the builder once more after a first
give-up, or the block."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing.explainer_said import JOB, Owed, quoted
from lem.kernel.envelope import Envelope, Next
from lem.model.task import span_forms
from lem.records.holds import Blocked

if TYPE_CHECKING:
    from lem.records.landing.explainer import Page
    from lem.records.record import Record

# The part of the builder's standing text for a page after a repair of a conflict.
REPAIRED = 'prompts/landing-explainer.md, "A page after a repair"'


def made_line(tip: str, landing_round: int) -> str:
    """Why no page of `tip` is owed: it is made, with its picture, in the landing's round."""
    return f"the page and the picture of {tip} are made in round {landing_round}"


def pinned_of(said: Owed) -> str:
    """The words that pin an end to the tip and the round the page is owed for."""
    return f"lem land explainer {said.task} --tip {said.tip} --round {said.round}"


def review_of(said: Owed) -> str | None:
    """The round's review the builder reads, or the line that the review gave no usable
    answer."""
    return said.review or said.review_line


def early_told(said: Owed) -> str:
    """The sentence on the early page's draft the builder finishes the page from, or none; after
    a repair, the draft gives only the parts to make again that it may give."""
    if said.early is None:
        return ""
    if said.kept is not None:
        return (
            f" The draft made while the checks ran, in {said.early}, gives only the parts to "
            "make again that its fast track allows: each other part comes from the old page."
        )
    return (
        f" It starts from the draft made while the checks ran, in {said.early}, and takes "
        "no verdict, checks line or decision from it: Lem's lines give those."
    )


def kept_told(said: Owed) -> str:
    """The sentence on the old page the builder starts from after a repair of a conflict, or
    none for a whole page."""
    if said.kept is None:
        return ""
    remake = "; ".join(said.remake)
    conflict = ", ".join(said.conflict)
    edited = ", ".join(said.edited)
    beyond = (
        f" and on {edited}, which the builder changed beyond the conflict,"
        if edited
        else ""
    )
    return (
        f" It starts from the page of {said.kept}, whose Markdown version is {said.kept_page}, "
        f"as {REPAIRED} says: it makes again only {remake}; it copies each other "
        'part word for word, but never its "Check your read"; it writes "The repair" on '
        f"{conflict}{beyond} from `{said.range_diff}` and `{said.base_log}`."
    )


def round_builder(said: Owed) -> Next:
    """The builder that makes the page of the proposal of the tip, with the commands that write
    its end; the `--made` of which takes the page's picture."""
    made = (
        f"{pinned_of(said)} --made --page {quoted(said.draft)} "
        f"--markdown {quoted(said.markdown)}"
    )
    missing = f'{pinned_of(said)} --missing "WHY"'
    last = said.since
    since_told = f" {last.told()}" if last else ""
    paths = (
        said.draft,
        said.markdown,
        said.review,
        said.criteria,
        said.report,
        said.notes,
        said.lines,
        said.early,
        said.kept_page,
        last.page if last else None,
    )
    return Next(
        act="spawn",
        job=span_forms.EXPLAINER_JOB,
        command=made,
        paths=tuple(path for path in paths if path),
        why=(
            f"a builder makes the explainer page of the proposal of {said.tip} in round "
            f"{said.round}, against the base {said.base}, as {JOB} says, from the review "
            f"({review_of(said)}), the criteria, the report, the notes and the lines Lem "
            f"gives the page ({said.lines}), whose verdict, checks line and decisions "
            "taken for the owner both drafts hold word for word; it writes the "
            f"page to {said.draft} and its Markdown version to {said.markdown} only, and "
            f"takes no picture.{kept_told(said)}{early_told(said)}{since_told} When it "
            f"replies that they are there, run {made}, which takes the page's picture and "
            f"keeps the page whole at {said.page} with its picture beside it; when it gives up "
            f"or ends with no page, run {missing} with its reason. A picture that --made "
            "cannot take is a give-up too, which Lem writes: the first give-up leaves the "
            "page due, and the second holds the task blocked with that reason"
        ),
    )


def stood_line(old: str, tip: str | None, opening: str = "the") -> str:
    """Why no builder makes the page of `tip`: the page and the picture of `old` stand for it;
    its first word `opening`, so that the owner's line opens with a capital."""
    return (
        f"{opening} page and the picture made for {old} stand for {tip}: git merges {old} onto the "
        "base now with no conflict into exactly the files of the tip, and what the page tells "
        "is the same, so Lem copied them under the tip with no builder"
    )


def stood_envelope(said: Owed, old: str) -> Envelope:
    """The page of the tip proposed before `old`, copied under the tip of `said` with no
    builder, said for the owner, and the proposal next."""
    why = stood_line(old, said.tip)
    found = replace(said, owed=False, why=why, stood=old)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(found)),
        say=f"{stood_line(old, said.tip, 'The')}.",
        following=proposal_next(said.task, why),
    )


def unbuilt(said: Owed, why: str) -> Next:
    """The end with no builder of a page that no builder can make (the skill is not
    installed), which holds the task blocked at once."""
    return Next(
        act="run",
        command=f'{pinned_of(said)} --missing "{why}"',
        why=f"no builder can make the page: {why}; this holds the task blocked with that line",
    )


def proposal_next(slug: str, why: str) -> Next:
    """The proposal of the task `slug`, next, after `why`."""
    return Next(
        act="run",
        command=f"lem land next {slug}",
        why=f"{why}: the proposal comes next",
    )


def after(slug: str, page: Page, record: Record) -> Next:
    """What comes after the builder's end `page` on record: the proposal, the builder once
    more after a first give-up, or the wait of the block."""
    hold = record.task.hold
    if isinstance(hold, Blocked):
        why = f"{slug} is blocked: {hold.why}. Fix: {hold.fix}."
        return Next(act="wait", why=why)
    if page.made:
        return proposal_next(slug, "the page and its picture are kept")
    return Next(
        act="run",
        command=f"lem land explainer {slug}",
        why=(
            f"the page or its picture could not be made ({page.why}): start the builder "
            "once more; a second give-up for this tip and round holds the task blocked"
        ),
    )


def round_envelope(slug: str, page: Page, record: Record) -> Envelope:
    """The builder's end of the page of a proposal on record, and what comes next."""
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(page)),
        following=after(slug, page, record),
    )
