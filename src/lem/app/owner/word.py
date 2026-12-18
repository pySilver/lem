"""The proof of the owner's word on a command in his name: does this proof hold for this act of
this task, since this moment (`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`,
task 1; criteria 2 to 5, decisions 4, 5, 24, 28 and 30).

A command that acts in his name (his merge, his answer to the review's stop, his decision on a
breaker, his yes or No to the criteria, his answer to a question of the talk, his repair at the
merge call) gives one of two
proofs, and the call names the act (`Act`): its task, its kind, the moment Lem put it to him, the
option it carries out, and the act in a refusal's words.

- `--typed SENTENCE`: one whole sentence of a message he typed in the Claude Code session that
  runs the command (`word_typed.py`).
- `--reply ID`: his reply in the task's thread of the Inbox that picks the act's option on the
  question Lem sent for this very act (`word_reply.py`); the command line finds that question
  (`Given.put`), from the board's record of the Inbox for a merge, the review's stop and a
  breaker (`addons/inbox/asked_for.py`), and from the receipt of the ask for the criteria and a
  talk's question.

His yes or his No to the criteria takes a third proof, `--source page`: his answer on Lem's page
of the criteria, which `lem ask page` read in Lem's own process and kept on the page
(`word_page.py`; decisions 39 and 40).

The check returns his word to keep (`records.owner_word.OwnerWord`), or refuses with what it
searched; for his repair at the merge call, it gives his own words of what to repair beside it
(`heard_words`). A call with no proof is refused with both proofs named, and the session asks him
when it has neither (criterion 1).
"""

from typing import TYPE_CHECKING, Literal

from lem.app.asks import inbox
from lem.app.owner import word_reply, word_typed
from lem.app.owner.word_page import Paged, page_word
from lem.kernel.errors import Refusal
from lem.ports.plannotator_messages import Put
from lem.records.base import Frozen, Moment, Slug
from lem.records.owner_word import OwnerWord, shown
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.plannotator_messages import Replies

# The acts in his name: his merge, his answer to the review's stop, his decision on a breaker,
# his yes or No to the criteria, his answer to a question of the talk, and his repair at the
# merge call (`lem land repair`). Only a merge takes a standing word, typed in a session that
# holds no task (criterion 5, decision 5): a repair takes its moment in every session.
type Kind = Literal["merge", "stop", "breaker", "criteria", "question", "repair"]


class Act(Frozen, frozen=True, kw_only=True):
    """One act in the owner's name: its task, its kind, the moment Lem put it to him (the
    proposal or a later refusal or intent of a merge, or his Repair of the proposed tip and its
    end with no commit, the stop, the breaker, the newest ask),
    the act in a refusal's words (`the merge of fix-the-login at 4f2a91c`), the option of
    Lem's question that the act carries out (`Merge`; None where any answer of his is the
    act's), whether a reply of his own words with no pick proves the session's reading of
    them as that option (`reads`: his answer to a talk's question, which `ask-owner` lets the
    session read from his words), and whether a whole sentence of the note on his answer
    proves the option beside his picks (`note_proves`: only his decision on no breaker,
    `lem decisions log --by owner`, whose act `decisions.owner_word.act_of` marks, so that his
    Yes to the criteria with the note "One pull request" proves his decision on the split;
    `docs/plans/2026-12-12-split-refuses-after-one-pull-request.md`, task 2), and whether the
    act needs a session that holds its task (`held`: his yes or No to the criteria and his
    answer to a question of the talk, which `asked` marks, and a decision of the interview that
    `lem decisions log --task-session` marks; `docs/plans/2026-12-17-codex-here-interview.md`,
    task 2), and the session that sent the ask his answer is to (`sender`, as
    `app/sessions/identity.py` names it: `asked.question` puts the sender of the ask's receipt;
    None for every other act, and for an ask Lem's server sent or that has no receipt). A
    brainstorm's companion proves an answer only to an ask it sent itself
    (`docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md`, task 1, the join). The marks
    are the call's own values, and no record keeps them."""

    task: Slug
    kind: Kind
    since: Moment
    what: str
    pick: str | None = None
    reads: bool = False
    # The words a criteria change attributes to the owner in his Inbox reply.
    note: str | None = None
    note_proves: bool = False
    held: bool = False
    sender: str | None = None


class Heard(Frozen, frozen=True, kw_only=True):
    """His word for an act, and his own words of what the act should do (`words`): the whole
    message of a typed word, the note on his answer that picks the act's option, or his answer
    to a question with no options; None when his reply gives no such words."""

    word: OwnerWord
    words: str | None = None


class Given(Frozen, frozen=True, kw_only=True):
    """The proof a call gives: a sentence he typed, the id of his reply, or his answer on
    Lem's page of the criteria (`page`); with a reply, the question Lem sent for the act, None
    when it sent none."""

    typed: str | None = None
    reply: str | None = None
    put: Put | None = None
    page: Paged | None = None


def heard(
    act: Act,
    given: Given,
    *,
    folder: Path,
    environ: Mapping[str, str],
    replies: Replies | None = None,
) -> OwnerWord:
    """The owner's word that `given` proves for `act`, read from the workspace `folder` is in;
    `replies` is the Inbox to read his reply from, the workspace's own by default. Refused when
    the call gives no proof, both, or one that does not hold."""
    if given.typed is not None and given.reply is not None:
        raise Refusal(
            "owner-word-two",
            f"{act.what} gives two proofs of the owner's word, --typed and --reply",
            "give one: the sentence he typed with --typed, or the id of his reply with --reply",
        )
    if given.page is not None:
        return page_word(act, given.page)
    if given.typed is not None:
        state = places.workspace(folder).state
        return word_typed.typed_word(act, given.typed, state=state, environ=environ)
    if given.reply is not None:
        port = replies or inbox.bound(folder, environ)
        return word_reply.replied_word(act, given.reply, given.put, port)
    raise missing(act)


def heard_words(
    act: Act,
    given: Given,
    *,
    folder: Path,
    environ: Mapping[str, str],
    replies: Replies | None = None,
) -> Heard:
    """The owner's word that `given` proves for `act`, as `heard` checks it, with his own
    words of what the act should do beside it (`Heard.words`): his repair at the merge call,
    whose builder's job is his words and no agent's
    (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 2)."""
    if given.reply is None or given.typed is not None or given.page is not None:
        found = heard(act, given, folder=folder, environ=environ, replies=replies)
        return Heard(
            word=found, words=found.message if found.source == "typed" else None
        )
    port = replies or inbox.bound(folder, environ)
    found, sent = word_reply.replied(act, given.reply, given.put, port)
    return Heard(word=found, words=word_reply.words_of(act, sent))


def missing(act: Act) -> Refusal:
    """The refusal of a call in his name that gives no proof of his word."""
    return Refusal(
        "owner-word-missing",
        f"{act.what} acts in the owner's name and gives no proof of his word: it needs a "
        "sentence he typed or his reply",
        f"give one whole sentence of a message the owner typed in this session after "
        f"{shown(act.since)} with --typed SENTENCE, or the id of his reply on Lem's question "
        f"in the Inbox thread of {act.task} with --reply ID (the one proof of a merge from a "
        "session of no task that Lem did not mark as such when it started); with neither, ask "
        "the owner and wait for his answer",
    )
