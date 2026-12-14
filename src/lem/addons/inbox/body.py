"""A note or one question in the task's Inbox thread."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.addons.inbox import merge_reasons, merges, recommend, stops
from lem.model.landing import merge_careful, owner_repair
from lem.model.landing.merge import REVIEWS, WITHOUT
from lem.records.holds import Blocked, OwnerHold

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.records.landing.record import Landing

type Lines = tuple[str, ...]

# The question of a breaker whose document names no option (`breaker_ask.py` asks the options
# of one that does), and what Help and Start again do. A breaker offers help, start again and
# drop. The bare label of Start again is the pick `lem task again --reply` takes
# (`app/tasks/again_word.py`, `PICK`).
BREAKER = "Help, Start again or Drop?"
HELP = (
    "Help — you talk it through with the task's session, and the task goes on from what you "
    "decide"
)
AGAIN = "Start again — the task starts over from the base, with what it learned"
DROP = "Drop — the task ends, and nothing is merged"
# The question of the review's stop, which comes first in its message
# (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, criterion 5). The bare label of each
# of its choices, in small letters, is the answer word of `lem land answer`.
STOP = "Repair, Merge or Drop?"
REPAIR = "Repair — once more: one builder fixes the open must-fix, and one more review round runs"
# What Merge does (`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, criterion 4): the one
# answer merges the pull request in his name with the reasons the message lists under the block
# (`stop_parts.py`), also in an autonomous task, and a reason it did not list asks him again.
FILED = (
    "Merge — with the findings filed: each open must-fix is written as an item in "
    "docs/backlog/, and this answer merges the pull request in the owner's name, not green, "
    "with the reasons listed below, also in an autonomous task; a reason not listed below (a "
    "new one after this answer, or a call of the merge agent) brings the merge question to "
    "the owner"
)
# The owner's Repair on the merge question
# (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 3): his note on it
# is what to repair, which `lem land repair` takes as his word; with no note, the question of
# what to repair asks it (`ASK_REPAIR`). The bare label is the pick the proof reads.
MERGE_REPAIR = (
    "Repair — one builder makes the repair your note names, then one review round reads it; "
    "the tip does not merge"
)
# The question of what to repair after his Repair with no note, a question in words, and what
# comes of his answer.
ASK_REPAIR = "What should the repair of {slug} at commit {tip} change?"
REPAIRS = (
    "The owner answered the merge question with Repair and no note. One builder makes the "
    "repair his answer here names, then one review round reads it; the tip does not merge."
)
# The line of the merge question that goes to him again after the builder of his repair of
# its tip committed nothing, with the words of criterion 5 of that plan.
NO_COMMIT = "Lem asks again, since the repair '{what}' made no commit: {why}"
# The choices of each question with a choice, each with what happens next (criteria 7 and 8 of
# `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, in their words). The Inbox
# gives back the bare label of a choice written `- [ ] LABEL — WHAT HAPPENS` (the probe of that
# task, `probe/result.md`, `b-reply-bare-label`), so his reply reads as before.
CHOICES = MappingProxyType(
    {
        "breaker": (HELP, AGAIN, DROP),
        "merge": ("Merge", MERGE_REPAIR, "Not now"),
        "plan": (
            "Build — builders start on the task's branch",
            "Drop — the task ends, and nothing is built or merged",
        ),
        "stop": (
            REPAIR,
            FILED,
            "Drop — the task ends, and its pull request stays open for the owner to close",
        ),
    }
)


def question(found: RowFacts, places: str = "") -> str:
    """The prompt and choices the owner can answer in their thread: a merge with why the
    merge agent calls him (its whole review is attached when its file is there; else one line
    says that it is missing, `payload.Material`), and `places`, the lines of its Before and
    After pairs (`framed.places`), at the question's indent before its choices, where the
    Inbox draws them, and its `Recommended:` line when its merge agent would merge. A
    breaker's and a plan's question hold their prompt and their choices alone: the lines of the
    case stand above the block, and what the owner reads to choose under it
    (`payload.asked`). The review's stop's holds them alone too, and what the owner reads to
    choose follows the block. The question of what to repair asks his words, with no choice
    (`merges.repairs`)."""
    choices = choices_of(found)
    fence = "question" if choices else "question-text"
    label, context = words(found)
    inside = inside_of((context, places), choices, recommend.merge(found))
    return f":::{fence}\n{label}\n\n{inside}\n:::"


def choices_of(found: RowFacts) -> Lines:
    """The choices of the question of `found`; none for a question in words, as the question
    of what to repair is (`merges.repairs`)."""
    if merges.repairs(found):
        return ()
    return CHOICES.get(stops.kind_of(found), ())


def inside_of(parts: Lines, choices: Lines, after: Lines = ()) -> str:
    """The lines under a question's prompt: each part of its context that it has, then its
    choices, then each line of `after` (its `Recommended:` and `Why:` lines)."""
    said = "".join(f"{part}\n\n" for part in parts if part)
    listed = "\n".join(f"- [ ] {choice}" for choice in choices)
    return "\n\n".join((said + listed, *after))


def words(found: RowFacts) -> tuple[str, str]:
    """The question's subject and the state it asks about."""
    kind = found.row.kind
    if kind == "merge":
        return merge(found)
    task = found.look.record.task
    hold = task.hold
    if kind == "plan":
        return f"Build the plan of {task.slug}, or drop it?", ""
    if kind == "breaker":
        return BREAKER, ""
    if isinstance(hold, OwnerHold) and hold.on == "order":
        return f"Which task should {task.slug} wait for?", hold.line
    return common(found)


def common(found: RowFacts) -> tuple[str, str]:
    """The other questions use the board's owner instruction; the block of the review's stop
    asks its own question, with its choices alone (`STOP`)."""
    task = found.look.record.task
    row = found.row
    hold = task.hold
    if stops.kind_of(found) == "stop":
        return STOP, ""
    if row.kind == "blocked":
        fallback = row.why or task.ask
        detail = stops.block(task.slug, hold) if isinstance(hold, Blocked) else fallback
        return f"What should the session of {task.slug} do?", detail
    if isinstance(hold, OwnerHold):
        return f"{task.slug} waits for the owner.", hold.line
    return f"{task.slug} waits for the owner.", row.why or task.ask


def merge(found: RowFacts) -> tuple[str, str]:
    """Name the full tip, and why the merge is the owner's; of the question of what to repair,
    its own words (`repair`)."""
    if merges.repairs(found):
        return repair(found)
    record = found.look.record
    tip = merges.tip_of(found)
    said = merge_said(found)
    slug = record.task.slug
    return f"Merge {slug} at commit {tip}?", merge_context(record.landing, said)


def repair(found: RowFacts) -> tuple[str, str]:
    """The question of what to repair: the full tip of his repair, and what his answer
    starts."""
    record = found.look.record
    tip = merges.tip_of(found)
    asked = ASK_REPAIR.format(slug=record.task.slug, tip=tip)
    return asked, merge_context(record.landing, REPAIRS)


def merge_said(found: RowFacts) -> str:
    """Why the merge is the owner's, in lines Lem writes: the merge agent's call with its own
    reason folded into Lem's one line (`merge_reasons.reason`), or, for a review that would
    merge, the rule of Lem's that gives the merge to him (`model/owner/merge_calls.calling`), and
    his mark that he reviews the task beside a call, with its reason (a task that ran without
    him, or his word); then each reason the pull request is not green, and last, under a safe
    read on a moved base, the move of the base in a line of its own (`merge_reasons.after`). No
    text of a file stands in the block. After the builder of his repair of the tip committed
    nothing, the line that says so, with the builder's reason, follows Lem's line
    (`NO_COMMIT`)."""
    read = merges.review_of(found)
    record = found.look.record
    reads = record.landing.reads if record.landing else ()
    if read is not None and read.verdict == "merge":
        said = f"The merge is the owner's: {merge_reasons.flat(read.why or '')}"
    else:
        why = "" if read is None else f" {merge_reasons.reason(read, reads)}"
        said = f"The merge agent calls the owner.{why}"
        if record.task.owner_review is not None:
            why = WITHOUT if merge_careful.runs_without(record) else REVIEWS
            said = f"{said}\n\nThe merge is the owner's: {why}."
    return "\n\n".join((said, *after_said(found)))


def after_said(found: RowFacts) -> Lines:
    """The lines after Lem's line of why the merge is the owner's: the line that says the
    builder of his repair of the proposed tip committed nothing, with the builder's reason,
    when it did; then the lines of `merge_reasons.after`."""
    landing = found.look.record.landing
    ended = None if landing is None else owner_repair.ended(landing)
    after = merge_reasons.after(found.look)
    if ended is None or ended.ended is None:
        return after
    said = NO_COMMIT.format(what=ended.what or "", why=ended.ended.why)
    return (said, *after)


def merge_context(landing: Landing | None, said: str) -> str:
    """The pull request, and what the merge agent says of it."""
    pull = landing.pull if landing else None
    url = pull.url if pull else ""
    return f"{url}\n\n{said}" if url else said
