"""The reply proof of the owner's word: his reply in the task's thread of the Inbox that picks the
act's option on the question Lem sent for this very act
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 1; criterion 4,
decisions 4 and 30).

The reply is read back from the Inbox (`plannotator_messages.Replies`), in the thread of Lem's
question (`Put`): it is a message of the person's (`author.kind == "person"`), it sent the answer
of a question block of Lem's message (state `sent`, `sent_reply_id` equal to it, as
`ports/plannotator_threads.py` reads them), that answer picks the act's option, and the Inbox
took it after the moment Lem put the act to him. For his decision on no breaker
(`Act.note_proves`), a whole sentence of the note on his answer proves the act's option beside
his picks, so his Yes to the criteria with the note "One pull request" proves his decision on the
split (`docs/plans/2026-12-12-split-refuses-after-one-pull-request.md`, task 2); a breaker, a
merge, the review's stop, `lem ask took` and a talk's question keep their picks alone. For his
No to the criteria with a note (`Act.note`), the reply proves the note in place of a pick: a
note of his answer, or his reply's own text, holds it as a sentence, or his bare No picks No
(`criteria_note`). A reply to another tip, round, act or task is in another thread or answers
another message, and its refusal names which. Beside the proof, the reply gives his own words of
what an act should do where the act takes them (`words_of`): the note on his Repair at the merge
call, or his answer to Lem's question of what to repair.
"""

from typing import TYPE_CHECKING, TypeGuard

from lem.kernel.errors import Refusal
from lem.model.asks import criteria_rule, feedback
from lem.model.owner.sentences import folded, sentence_of, sentences
from lem.records.owner_word import OwnerWord, shown

if TYPE_CHECKING:
    from lem.app.owner.word import Act
    from lem.ports.plannotator_messages import Put, Replies
    from lem.ports.plannotator_threads import Thread, ThreadAnswer, ThreadMessage


def replied_word(act: Act, reply: str, put: Put | None, port: Replies) -> OwnerWord:
    """His word that the reply `reply` proves for `act`, on Lem's question `put`."""
    return replied(act, reply, put, port)[0]


def replied(
    act: Act, reply: str, put: Put | None, port: Replies
) -> tuple[OwnerWord, tuple[ThreadAnswer, ...]]:
    """His word that the reply `reply` proves for `act`, on Lem's question `put`, and the
    answers of his that the reply sent on that question, from which `words_of` reads his own
    words."""
    word, sent, _ = read(act, reply, put, port)
    return word, sent


def read(
    act: Act, reply: str, put: Put | None, port: Replies
) -> tuple[OwnerWord, tuple[ThreadAnswer, ...], Thread]:
    """His proof and the thread it came from, so the criteria can read his other
    notes from the same call to the Inbox."""
    if put is None:
        raise refused(
            act, f"Lem's record holds no question it sent the owner for {act.what}"
        )
    thread = port.thread(put.thread_id)
    messages = {one.id: one for one in thread.messages}
    said = his_reply(act, reply, messages.get(reply))
    sent = answers(put, messages.get(put.message_id), reply)
    if not sent:
        raise refused(act, f"{reply} sends no answer of the owner's to Lem's question")
    return word_of(act, put, said, sent), sent, thread


def word_of(
    act: Act, put: Put, said: ThreadMessage, sent: tuple[ThreadAnswer, ...]
) -> OwnerWord:
    """His quote and its message. For his No to the criteria the message is his own
    words on that question and in the reply that sent the answer."""
    if act.note is None:
        picked = choice(act, said.id, sent)
        message = said.body.strip() or picked
    else:
        picked = act.note
        message = criteria_note(act, said, sent, picked)
    return OwnerWord(
        source="reply",
        quote=picked,
        message=message,
        at=said.created_at,
        thread=put.thread_id,
        reply=said.id,
    )


def words_of(act: Act, sent: tuple[ThreadAnswer, ...]) -> str | None:
    """His own words on his answers `sent`, which say what the act should do (his repair at
    the merge call, `docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task
    2): for an act with an option (`Act.pick`), the note on each answer that picks it; for one
    with none, which any answer of his carries out, each answer's words (the labels he picked,
    his own words for a choice or a question in words, his note). None when he gave no such
    words: a Repair with no note."""
    wanted = act.pick
    if wanted is None:
        parts = [part for answer in sent for part in (*picks_of(answer), answer.note)]
    else:
        parts = [answer.note for answer in sent if picks(answer, wanted)]
    kept = [part.strip() for part in parts if part]
    return "\n".join(part for part in kept if part) or None


def picks(answer: ThreadAnswer, wanted: str) -> bool:
    """Whether his answer `answer` picks the option `wanted`."""
    named = folded(wanted)
    return any(folded(pick) == named for pick in picks_of(answer))


def his_reply(act: Act, reply: str, said: ThreadMessage | None) -> ThreadMessage:
    """The message `said` of the thread of Lem's question, when it is the owner's own and came
    after Lem put the act to him."""
    if said is None:
        raise refused(
            act,
            f"{reply} is no message of the Inbox thread where Lem asked the owner about "
            f"{act.what}: a reply in another task's thread proves nothing here",
        )
    if said.author.kind != "person":
        raise refused(act, f"{reply} is an agent's message, not the owner's reply")
    if said.created_at <= act.since:
        raise refused(
            act,
            f"the owner's reply {reply} came at {shown(said.created_at)}, before Lem put "
            f"{act.what} to him at {shown(act.since)}",
        )
    return said


def answers(
    put: Put, asked: ThreadMessage | None, reply: str
) -> tuple[ThreadAnswer, ...]:
    """The answers of his that the reply `reply` sent on the question blocks of Lem's message
    `asked` (the block `put.key` alone, when it names one)."""
    blocks = () if asked is None else asked.questions
    sent = (
        block
        for block in blocks
        if block.state == "sent" and block.sent_reply_id == reply
    )
    return tuple(
        block.answer
        for block in sent
        if put.key in {None, block.key} and taken(block.answer)
    )


def taken(answer: ThreadAnswer | None) -> TypeGuard[ThreadAnswer]:
    """Whether `answer` is one he gave and did not skip."""
    return answer is not None and not answer.skipped


def choice(act: Act, reply: str, sent: tuple[ThreadAnswer, ...]) -> str:
    """The option his answers `sent` pick that the act carries out: the act's own option, or
    with none named, his one answer. For an act whose `note_proves`, a whole sentence of the
    note on an answer proves the option too, and is the quote as he wrote it. For an act that
    `reads` his words, a reply that picks no option proves the act's option as the session read
    it from his words."""
    picks = tuple(pick for answer in sent for pick in picks_of(answer))
    wanted = act.pick
    if wanted is None:
        return "; ".join(picks)
    said = (*picks, *note_of(sent, proves=act.note_proves))
    found = [pick for pick in said if folded(pick) == folded(wanted)]
    if found:
        return found[0]
    if act.reads and not any(answer.selected for answer in sent):
        return wanted
    listed = "; ".join(picks)
    raise refused(act, f"the owner's reply {reply} picks {listed!r}, not {wanted!r}")


def criteria_note(
    act: Act, said: ThreadMessage, sent: tuple[ThreadAnswer, ...], words: str
) -> str:
    """All his words on the criteria in this reply, or his bare No. Check the quote
    against each part alone before joining them for the session's read."""
    notes = [
        part
        for answer in sent
        for part in (answer.note, answer.other, answer.text)
        if part
    ]
    picks = {label for answer in sent for label in answer.selected}
    body = feedback.parts_of(said.body).rest
    if body and body not in picks:
        notes.append(body)
    for note in notes:
        if folded(note) == folded(words) or sentence_of(note, words):
            return "\n\n".join(notes)
    if (
        not notes
        and picks == {criteria_rule.PICK_NO}
        and words in {criteria_rule.BARE_NO, criteria_rule.PICK_NO}
    ):
        return words
    raise refused(
        act,
        f"the owner's reply {said.id} does not give {words!r} as his No to the criteria",
    )


def picks_of(answer: ThreadAnswer) -> tuple[str, ...]:
    """What one answer of his picks or says: the labels he picked, and his own words."""
    said = (*answer.selected, answer.other, answer.text)
    return tuple(words for words in said if words)


def note_of(sent: tuple[ThreadAnswer, ...], *, proves: bool) -> tuple[str, ...]:
    """The whole sentences of the note on each answer of his in `sent`, as he wrote them, when
    a note `proves` the act's option beside his picks (`Act.note_proves`); none otherwise. A
    sentence compares as `criteria_note` compares one (`sentence_of`): "One pull request." is
    the sentence "one pull request", and "Not one pull request" is not."""
    if not proves:
        return ()
    return tuple(
        sentence
        for answer in sent
        if answer.note
        for sentence in sentences(answer.note)
    )


def refused(act: Act, why: str) -> Refusal:
    """The refusal of a reply that proves no word of his for `act`."""
    return Refusal(
        "owner-word-reply",
        why,
        f"give the id of the owner's reply that answers Lem's question on {act.what} in the "
        f"Inbox thread of {act.task} with --reply, or a sentence he typed in this session with "
        "--typed; with neither, ask the owner and wait for his answer",
    )
