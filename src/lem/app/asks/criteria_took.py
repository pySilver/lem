"""What Lem does with the owner's answer to the criteria's ask, by the criteria's rule.

The ask keeps no answer of its own: its answer is the wait's question's. Approve or Yes with no
note runs `lem criteria approve` with the wait's question and the mark the ask shows; No with no
note records his No with the words "No, with no note" on the standard track, checked against the
mark the ask shows as his yes is, and on the fast track records nothing (the session asks him in
the thread what the criterion should say); a note is printed for the session's read, which runs
one of the two commands, each with that mark; a closed page, or no pick and no note, is neither.
The session's read of a note, a direction or his No, is its judgment: Lem records what the
session's command says. A page's pick and notes are kept on that page in the write of its end
(`Page.said`), and are the proof of his word that the session's command takes with `--source
page` (`app/owner/word_page.py`).
"""

from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import criteria_read, page_took
from lem.app.asks.took_out import CriteriaTook, Took, words_of
from lem.app.criteria import answer_no, answer_yes, approve
from lem.model.asks import criteria_rule
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import PageEnd
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Ask, CriteriaWait, Source

SAID_NO = "no"
BEFORE_YES = (
    "Tell the owner once that his page note came first. "
    "Explain how it affects his later Yes in the Inbox. "
)
READ = (
    "the owner {said}; read the owner's notes on this question across the session, pages "
    "and Inbox before deciding what changes. Say in the thread how you read each note: "
    "one that names a criterion or the set's scope is the owner's No (lem criteria change "
    '{slug} --typed --words "HIS NOTE" --question {question} --source {came} --shown {shown}'
    "{after_no}); one that only gives a direction goes into directions.md, and is his yes only "
    "with his Yes, or his Approve with no pick of No (lem criteria approve {slug} --shown {shown} "
    "--question {question} --source {came}{after_yes}); with his No it is his No with that "
    "note, then lem criteria change {slug} --unchanged; with no pick and no Approve the "
    "criteria still wait for his Yes; {proof}"
)
# The proof of the owner's word that the commands of `READ` take: the end of his No's command,
# the end of his yes's command, and the words that say what the proof is; for a note from the
# Inbox, and for one from a page.
INBOX_PROOF = (
    " --reply ID",
    " --reply ID",
    (
        "ID is the id of the owner's reply that sent the pick on this question. For No, "
        "quote a note or sentence from that answer or reply, or No for a bare No. "
        "Read the other replies too"
    ),
)
PAGE_PROOF = (
    "",
    "",
    (
        "the proof of the owner's word is his answer on this page, which Lem kept: HIS NOTE of "
        "his No is one whole sentence of a note he wrote on the page, as he wrote it, and his "
        "yes is his pick of Yes, or his Approve with no pick"
    ),
)
SAYS = MappingProxyType(
    {
        "none": "no answer: the criteria still wait for the owner's yes",
        SAID_NO: (
            "the owner said No with no note here. Check board_answer.recover in lem task "
            "show {slug} first. Only if the change is still unclear, ask the owner in "
            "the thread as a :::question-text"
        ),
        "fast": (
            "the owner said No with no words: ask him in the thread what the criterion should "
            "say"
        ),
    }
)


@dataclass(frozen=True, kw_only=True, slots=True)
class Answered:
    """His answer as the rule read it: the reading, the option he picked, and whether he
    pressed Approve."""

    reading: criteria_rule.Reading
    pick: str | None
    approved: bool

    @property
    def said(self) -> str:
        """His pick and his Approve, in the words of the line `READ`."""
        picked = f"picked {self.pick}" if self.pick else "picked no option"
        pressed = ", and pressed Approve" if self.approved else ""
        return picked + pressed


@dataclass(frozen=True, kw_only=True, slots=True)
class Where:
    """The task whose criteria the owner answered, and the port the answer's effects run on."""

    folder: Path
    slug: str
    plannotator: Plannotator


def yes_taken(
    where: Where, wait: CriteriaWait, answer: Answered, came: Source
) -> CriteriaTook:
    """His yes, through `lem criteria approve` with the wait's question."""
    asked = approve.Asked(by="owner", shown=wait.shown)
    given = (wait.question, came)
    said = answer_yes.taken(where.folder, where.slug, asked, given, where.plannotator)
    line = "the owner's yes is on record" if said.recorded else "his yes was on record"
    return CriteriaTook(
        question=wait.question,
        reading="yes",
        pick=answer.pick,
        approved=answer.approved,
        approval=said.approval,
        recorded=said.recorded,
        say=line,
    )


def no_taken(
    where: Where, wait: CriteriaWait, answer: Answered, came: Source
) -> CriteriaTook:
    """His No with no note, through `lem criteria change --typed` with the wait's question and
    the mark the ask shows."""
    given = (wait.question, came, wait.shown)
    answer_no.taken(
        where.folder, where.slug, criteria_rule.BARE_NO, given, where.plannotator
    )
    return CriteriaTook(
        question=wait.question,
        reading=SAID_NO,
        pick=answer.pick,
        approved=answer.approved,
        recorded=True,
        say=SAYS[SAID_NO].format(slug=where.slug),
    )


def read_of(where: Where, wait: CriteriaWait, answer: Answered, came: Source) -> str:
    """The line `READ` for his answer `answer`, which came from `came`, with the proof of his
    word that each of its commands takes."""
    after_no, after_yes, proof = INBOX_PROOF if came == "inbox" else PAGE_PROOF
    return READ.format(
        said=answer.said,
        slug=where.slug,
        question=wait.question,
        shown=wait.shown,
        came=came,
        after_no=after_no,
        after_yes=after_yes,
        proof=proof,
    )


def acted(where: Where, ask: Ask, answer: Answered, came: Source) -> CriteriaTook:
    """Do what the rule says with his answer `answer` to the criteria's ask `ask`."""
    wait = ask.criteria
    if wait is None:
        raise ValueError(ask.id)
    reading = answer.reading
    if reading == "yes":
        return yes_taken(where, wait, answer, came)
    if reading == SAID_NO and ask.kind == "page":
        return no_taken(where, wait, answer, came)
    words = SAYS["fast"] if reading == SAID_NO else SAYS.get(reading)
    said = words or read_of(where, wait, answer, came)
    return CriteriaTook(
        question=wait.question,
        reading=reading,
        pick=answer.pick,
        approved=answer.approved,
        say=said,
    )


def took(
    where: Where,
    ask: Ask,
    read: criteria_read.Read,
    came: Source,
    *,
    before_yes: bool = False,
) -> Took:
    """Take his answer `read` to the criteria's ask, which came from `came`, with each Inbox
    reply that carries a note of his."""
    pick, notes, approved = read
    answer = Answered(
        reading=criteria_rule.reading(pick, words_of(notes), approved=approved),
        pick=pick,
        approved=approved,
    )
    said = acted(where, ask, answer, came)
    if before_yes:
        said = replace(said, say=BEFORE_YES + said.say)
    return Took(
        task=where.slug,
        notes=notes,
        criteria=replace(
            said, replies=tuple(dict.fromkeys(one.reply for one in notes if one.reply))
        ),
    )


def from_page(
    folder: Path, slug: str, given: tuple[Ask, PageEnd], plannotator: Plannotator
) -> Took:
    """His answer on the criteria's page whose end `given` names: the page's end written as
    answered with what it ended with (`Page.said`, the proof of his word that the session's
    command reads), then taken by the criteria's rule."""
    ask, asked = given
    read = criteria_read.of_page(ask, asked)
    state = places.workspace(folder).state
    page_took.criteria_ended((state, slug), asked, criteria_read.kept_of(read))
    where = Where(folder=folder, slug=slug, plannotator=plannotator)
    return took(where, ask, read, "page")
