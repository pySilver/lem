"""The one message of a repository's review or of the scan's home thread. It answers the last
message by `reply_to`, so even an archived thread keeps its questions and the Inbox accepts their
replacements.

Each chosen finding gets a Keep or Drop question. Its prompt holds the date, so an old card says
which review replaced it. A repeated finding links its old question by `Replaces: MESSAGE/KEY`,
and the first new question links the other old ones. A scan says `NAME in REPOSITORY` throughout:
names alone can coincide.

The message links the told files and the explainer it attaches. It carries the retro's count,
alone when the choice stands. A withdrawal names the old message in `supersedes`, which closes its
cards.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import review_carried, review_sent
from lem.addons.proposals.review_place import words_of
from lem.kernel.errors import Fault
from lem.ports.plannotator_inbox import Message

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.review_due import Text

# The two choices of each question, and the line that closes a block; the Inbox gives back the
# bare label before the dash.
CHOICES = """- [ ] Keep — Lem writes it as a backlog item, which the owner starts as a task
- [ ] Drop — Lem writes the owner's no in the day's record, and the judge refutes the same \
change when it comes back
:::"""


def findings_of(count: int) -> str:
    """`1 finding` or `N findings`."""
    return "1 finding" if count == 1 else f"{count} findings"


def reply_of(entries: review_sent.Entries) -> str | None:
    """The message of the newest entry of the thread that went, which the next one answers."""
    went = [one for one in entries.entries if one.message is not None]
    if not went:
        return None
    return max(went, key=lambda one: one.number).message


def keys_of(current: review_sent.Entry) -> dict[str, str]:
    """The `MESSAGE/KEY` id of each question of the review `current`, by its finding as its
    page names it (`review_sent.Asking.shown`)."""
    return {
        one.shown: f"{current.message}/{one.key}"
        for one in current.findings
        if one.key is not None
    }


def replaced_of(
    current: review_sent.Entry | None, asked: tuple[str, ...]
) -> dict[str, tuple[str, ...]]:
    """The `MESSAGE/KEY` ids each question of a review that asks `asked`, its findings as its
    page names them, replaces: the old question of its finding when the current review
    `current` asked it, and for the first question also each other question of `current`."""
    if current is None or current.message is None or not asked:
        return {}
    keys = keys_of(current)
    replaced: dict[str, tuple[str, ...]] = {
        name: (keys[name],) for name in asked if name in keys
    }
    first = replaced.get(asked[0], ())
    replaced[asked[0]] = (*first, *others_of(keys, asked))
    return replaced


def others_of(
    keys: dict[str, str],
    asked: tuple[str, ...],
) -> tuple[str, ...]:
    """The ids of `keys` whose findings are not among `asked`."""
    return tuple(key for name, key in keys.items() if name not in asked)


def prompt_of(
    day: str,
    text: Text,
    replaces: tuple[str, ...],
    label: str | None = None,
) -> str:
    """The block's first lines: its prompt with the review's day `day`, and the label `label`
    of a question of the scan's review after it, and the line of the ids it replaces when it
    replaces any."""
    move = text.move.strip().rstrip(".")
    asks = f'keep or drop "{move}"?'
    if label is not None:
        asks = f"{label}, {asks}"
    prompt = f":::question\nThe review of {day}: {asks}"
    if not replaces:
        return prompt
    ids = ", ".join(replaces)
    return f"{prompt}\nReplaces: {ids}"


def block_of(
    day: str,
    text: Text,
    asking: review_sent.Asking,
    replaced: dict[str, tuple[str, ...]],
    named: dict[str, Path],
) -> str:
    """The question block of the finding `text`, which the question `asking` asks: its prompt
    with the review's day `day`, the ids it replaces of `replaced`, the judge's harm and why,
    the line that says it came back when it did, its place, its run's record of `named`, and
    Keep or Drop; `replaced` and `named` by the finding as its page names it."""
    shown = asking.shown
    where = " ".join(text.where.split())
    parts = [
        prompt_of(day, text, replaced.get(shown, ()), asking.label),
        f"{shown}, harm {text.harm} of 5: {text.why}",
    ]
    if text.came_back is not None:
        parts.append(text.came_back)
    parts.append(f"Area: `{text.area}`. Where it would change: {where}.")
    told = named.get(shown)
    if told is not None:
        link = review_carried.link_of(told)
        parts.append(f"Its run's record: {link}.")
    parts.append(CHOICES)
    return "\n\n".join(parts)


def passed_of(entry: review_sent.Entry, explainer: str) -> str:
    """The review's first words: whose findings `entry` asks, what the owner's Keep and Drop
    do, and its explainer page `explainer`."""
    words = words_of(entry.thread_name)
    asked = findings_of(len(entry.findings))
    page = review_carried.link_of(explainer)
    return (
        f"The judge passed these {asked} {words.passed}; the owner keeps or drops each. A "
        f"kept finding becomes {words.kept}, which the owner starts as a task; a dropped one "
        f"leaves the review. The explainer page {page} shows them."
    )


def opening_of(
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    explainer: str,
    carried: review_carried.Carried,
) -> str:
    """The words above the questions of the review `entry`: the review it replaces, what it
    asks, its explainer and the record of each run."""
    parts = (passed_of(entry, explainer), carried.records)
    opening = " ".join(part for part in parts if part)
    current = entries.current
    if current is None:
        return opening
    return f"This review replaces the review of {current.day}.\n\n{opening}"


def message_of(
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    subject: str,
    parts: tuple[str, ...],
    attached: tuple[str, ...],
) -> Message:
    """The message of `entry` in its review thread under its key, its body the parts `parts`
    that have words, answering the newest message of `entries` that went."""
    return Message(
        thread=entry.thread_name,
        body="\n\n".join(part for part in parts if part),
        subject=subject,
        reply_to=reply_of(entries),
        attachments=attached,
        idempotency_key=entry.key,
    )


def blocks_of(
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    texts: tuple[Text, ...],
    carried: review_carried.Carried,
) -> tuple[str, ...]:
    """The question block of each finding of the review `entry`, `texts` in its order."""
    replaced = replaced_of(entries.current, entry.shown)
    day = entry.day.isoformat()
    pairs = zip(texts, entry.findings, strict=True)
    return tuple(
        block_of(day, text, asking, replaced, carried.named) for text, asking in pairs
    )


def review_of(
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    texts: tuple[Text, ...],
    carried: review_carried.Carried,
    explainer: str,
) -> Message:
    """The review `entry` of the findings `texts`, in the order of its questions, with the
    explainer page `explainer` and the told files and count `carried`."""
    opening = opening_of(entries, entry, explainer, carried)
    blocks = blocks_of(entries, entry, texts, carried)
    parts = (opening, *blocks, carried.count)
    subject = f"The review of {entry.day}: {findings_of(len(texts))} to keep or drop"
    attached = (explainer, *carried.attached)
    return message_of(entries, entry, subject, parts, attached)


def count_of(
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    carried: review_carried.Carried,
) -> Message:
    """The count `entry` alone, with no question: the choice of the review did not change."""
    said = "No question of the review changed, so this message asks nothing."
    parts = (said, carried.records, carried.count)
    subject = f"The review of {entry.day}: the retro's count, {carried.numbers}"
    return message_of(entries, entry, subject, parts, carried.attached)


def withdraw_of(
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    carried: review_carried.Carried,
) -> Message:
    """The withdrawal `entry` of the current review's open questions, with the retro's count
    when its told files carry one."""
    current = entries.current
    if current is None or current.message is None:
        raise Fault(
            f"the review's withdrawal {entry.number} has no current review to end"
        )
    said = (
        f"No finding of the review of {current.day} is open any more, so its questions no "
        "longer apply and wait for no answer."
    )
    parts = (said, carried.records, carried.count)
    subject = f"The review of {entry.day}: no finding is open"
    message = message_of(entries, entry, subject, parts, carried.attached)
    return msgspec.structs.replace(message, supersedes=(current.message,))
