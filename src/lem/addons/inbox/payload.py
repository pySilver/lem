"""Prepare a message before saving it, and withdraw with its own stable key. A pending send is
retried with its first payload and key (`rules.pending`), or, after the Inbox refused one of its
attachments, without it (`refused.py`). A withdrawal that the owner's unsent pick refused goes
again as a replace on purpose under a key of its own (`replacing`), and a merge question his
pick keeps on a conflict gets the conflict's note under it (`held_note`, `unsent.py`)."""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import (
    alone_plan,
    body,
    breaker_ask,
    framed,
    note,
    refused,
    stop_parts,
    summary,
)
from lem.addons.inbox.merges import repairs
from lem.addons.inbox.messages import Payload
from lem.addons.inbox.parts import Attached, Pictures
from lem.addons.inbox.records import Entry
from lem.kernel.files import digest
from lem.model.asks.fold_charts import lifted
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.addons.inbox.records import Wait
    from lem.addons.inbox.source import RowFacts

WITHDRAWN = "This question no longer waits for the owner."
REPLACED = (
    "This question no longer applies. A newer question will follow in this thread."
)
DOOR_CLOSED = (
    "The board's door to the tailnet is closed, so this message has no link to the board: "
    "the owner opens the door with `/lem serve tailscale`."
)
# The hex digits of a digest in the key of a replace or of a held question's note (`short`).
SHORT = 12


class Material(Frozen, frozen=True, kw_only=True):
    """The plan path to attach and the lead's summary of the plan (`plan-summary.md` of the
    task's folder, which `lem task plan-waits` checked), the breaker's document, and of a merge
    the files to attach, each with what it is (the merge agent's review, an event document, the
    explainer page), the `Missing:` line of a part with no file, and the pictures of the task's
    `media/` folder to show in the text. The summary and the breaker's parts stand around the
    question (the breaker's case and the summary's first paragraph above it, the rest under it),
    each line that would open a block of the Inbox unblocked, so no text of a file adds a
    question or eats Lem's. The parts under the plan's question in a task that went alone are
    Lem's own lines from the task's record, unblocked too (`alone_plan.py`). The explainer page
    of a breaker's or a plan's stop is `page`, attached, and `opening` the lines that open the
    message: its "Explainer:" line, and its `Missing:` line when the page does not go
    (`stop_page.py`); of a merge, the line that says its attached page opens with what changed
    since his last look, and the line that says his earlier merge did not go through
    (`second_look.py`). The review's stop's message attaches the diff of the commit its round
    reviewed (`stop_diff`), whose line stands under its question (`stop_parts.py`)."""

    plan: str | None = None
    summary: str | None = None
    breaker: str | None = None
    files: tuple[Attached, ...] = ()
    missing: tuple[str, ...] = ()
    pictures: Pictures = Pictures()
    page: Attached | None = None
    opening: tuple[str, ...] = ()
    stop_report: str | None = None
    stop_diff: Attached | None = None

    def paths(self) -> tuple[str, ...]:
        """The files to attach: those that pass the Inbox's checks, as one refused file refuses
        the whole send."""
        own = tuple(filter(None, (self.page, self.stop_diff)))
        found = (one.part.path for one in (*self.files, *own))
        return tuple(path for path in found if path)

    def named(self) -> tuple[str, ...]:
        """The line above the question that names each file: attached, or missing with why, as
        the question still goes out for the merge that waits for him; then the `Missing:` line
        of each part that has no file (the explainer page that was not made)."""
        return (*map(framed.named, self.files), *self.missing)


def message(
    wait: Wait,
    found: RowFacts,
    project: str,
    link: str | None,
    written: Material,
) -> Entry:
    """Build the note or question and include the task's own board link, or, while the
    board's door to the tailnet is closed (`link` None), the line that says how to open it: the
    board's own address is the Mac's, which the owner's phone cannot open."""
    attachment = written.plan if wait.session and wait.kind == "plan" else None
    words = words_of(wait, found, written)
    key = refused.fresh(wait)
    board = DOOR_CLOSED if link is None else f"[Open the task on the board]({link})"
    payload = Payload(
        body=f"{words}\n\n{board}",
        idempotency_key=key,
        project_path=project,
        thread=wait.task,
        subject=f"{wait.task}: {wait.kind}",
        attachments=(*((attachment,) if attachment else ()), *written.paths()),
    )
    return Entry(wait=wait, key=key, payload=payload)


def words_of(wait: Wait, found: RowFacts, written: Material) -> str:
    """The lines that open it (the explainer page of a breaker or a plan, the second look of a
    merge), then the question
    with its text in the order of `asked` (around it for a breaker and a plan, above it for any
    other) and the pictures in and under it, or the note where no session answers, with the
    same parts around it; each chart of a fold at the top level, before its outermost fold,
    where the Inbox draws it (`model/asks/fold_charts.py`)."""
    question = bool(wait.session) or wait.stop_round is not None
    parts = asked(wait, found, written) if question else noted(found, written)
    shown = (*written.opening, *parts, *framed.under(written.pictures))
    return lifted("\n\n".join(part for part in shown if part))


def asked(wait: Wait, found: RowFacts, written: Material) -> tuple[str | None, ...]:
    """The case, then the question with its pairs, for a breaker and a plan, then what the
    owner reads to choose (criteria 7 and 8 of
    `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criterion 12 of
    `docs/plans/2026-12-07-explainer-at-each-approval.md`): above a breaker's question, its
    document's text before the first heading, and under it its options and its
    recommendation, then its other parts folded (`breaker_parts.py`), the question asking its
    options (`breaker_ask.py`); above a plan's, the first paragraph of the lead's summary, and
    under it the rest, then in a task that went alone the options Lem took for the owner, and
    the criteria and the other decisions folded (`alone_plan.py`). The review's stop's
    question comes first, and under it why it stopped, the run's counts, the open must-fix, the
    other reasons of its list and the line of the diff of its commit (`stop_parts.py`). A merge
    question follows the line of each file, and under it the options Lem took for the owner,
    then the criteria and the other decisions taken for him folded (`alone_plan.merged`); the
    question of what to repair, of the kind `merge`, stands alone (`merges.repairs`); any
    other question follows the line of each file."""
    places = framed.places(written.pictures)
    if wait.kind == "breaker":
        return breaker_ask.asked(found, written.breaker, places)
    said = body.question(found, places)
    stopped = stop_parts.under(found, written.stop_report, written.stop_diff)
    if stopped:
        return (said, *stopped)
    if wait.kind == "plan":
        first, rest = summary.shown(written.summary)
        return (first, said, rest, *alone_plan.parts(found))
    if wait.kind == "merge":
        return (*written.named(), said, *merged_under(found))
    return (*written.named(), said)


def merged_under(found: RowFacts) -> tuple[str, ...]:
    """The parts under a merge question (`alone_plan.merged`); none under the question of what
    to repair, of the kind `merge` too (`merges.repairs`)."""
    return () if repairs(found) else alone_plan.merged(found)


def noted(found: RowFacts, written: Material) -> tuple[str, ...]:
    """The line of each file, the note, and the pairs under it."""
    pairs = framed.places(written.pictures)
    return (*written.named(), note.note(found), pairs)


def withdrawal(entry: Entry, *, replaced: bool) -> Payload:
    """Withdraw the same question as the session that sent it."""
    message_id = entry.sent.message_id if entry.sent else ""
    said = REPLACED if replaced else WITHDRAWN
    return Payload(
        body=said,
        idempotency_key=f"{entry.key}-withdrawn",
        reply_to=message_id,
        supersedes=(message_id,),
    )


def replacing(sent: Payload, refs: tuple[str, ...]) -> Payload:
    """The withdrawal `sent` again, which replaces on purpose the questions the owner picked
    on: the same words, `reply_to` and thread, `supersedes` the refs a pick refusal gave
    (`model/asks/unsent_picks.py`), under the key of `sent` and a short digest of those refs, so
    that a pick refusal at another revision gets a key of its own."""
    key = f"{sent.idempotency_key}-{short(msgspec.json.encode(refs))}"
    return msgspec.structs.replace(sent, idempotency_key=key, supersedes=refs)


def held_note(entry: Entry, note: Payload, held: Wait) -> Payload:
    """The note `note` of the wait `held` as a reply under the question of `entry`, which the
    owner's unsent pick keeps: in its thread, with no `supersedes`, under the entry's key and
    a short digest of the held wait, so that a lost receipt gives the first message back and
    a later held wait gets its own."""
    message_id = entry.sent.message_id if entry.sent else None
    key = f"{entry.key}-held-{short(msgspec.json.encode(held))}"
    return msgspec.structs.replace(
        note, idempotency_key=key, reply_to=message_id, supersedes=()
    )


def short(body: bytes) -> str:
    """The first hex digits of the sha256 of `body`, for a key."""
    return digest(body)[:SHORT]


def answered(message_id: str, why: str) -> bool:
    """Only an Inbox refusal about this closed question counts as an answer."""
    sentence = f"supersedes {message_id}: that message has no open question"
    if not why.startswith("invalid_supersedes: "):
        return False
    return f"{sentence}." in why or f"{sentence}s." in why
