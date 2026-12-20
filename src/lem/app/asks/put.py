"""`lem ask put SLUG --file FILE`: an ask checked, written once into the task's folder and its
record, and put in its one place (`model/asks/place.py`). Refuse an autonomous ask before the
check. Check the Markdown and kind (`checked.py`). An explainer makes a page. Check the mockup
and its form before the write. The next version waits for his answer on the one before: its put
is refused while that one still waits (`mockup_checks.read_first`).

In a talk a line waits in the task's session alone: it is recorded with its place, nothing
sends it, and no Inbox need run; the session says its question in the terminal. A talk's page
shows the Inbox thread over the session. A move carries open questions there while the owner is
away. Other asks go only to the thread. Check the place again under the lock (`recorded.py`).
Store the text and key before the session sends so another sender can retry.
"""

from typing import TYPE_CHECKING

from lem.app.asks import checked, mockup_checks, recorded, send
from lem.app.asks import inbox as inboxes
from lem.app.tasks import release
from lem.kernel import clock
from lem.model.asks import kind, made, mockup_end, place
from lem.records.asks import Kind
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.asks.reading import Parsed
    from lem.ports.plannotator import Inbox
    from lem.records.asks import Ask


# What the session says of a page that waits in the session (the criteria's of a talk, or the
# ask of a change after his typed help): where its page opens.
PAGE = "A page over the session: lem ask page {0} {1}"
# What the session says of a talk's page: the thread's link, and the command that shows that
# thread over the session.
AT_MAC = (
    "The questions wait in the task's Inbox thread ({2}); show it over the session: "
    "lem ask page {0} {1}"
)
# What the session says of every other ask of the Inbox: its questions, the thread's link, and
# that his words typed in the session answer too, the one exception.
INBOX = "{0} Answer in the Inbox ({1}), or type your answer here."
# What it says of a version of the mockup outside a talk, which he answers only on its card
# (`model/asks/mockup_end.py`): its question and the thread's link alone.
CARD = "{0} Answer on its card in the Inbox ({1})."


class Put(Frozen, frozen=True, kw_only=True):
    """What the command says: the ask's id and kind, the thread's link, the stored file, the
    line the session says in the terminal, and each effect an older ask owes that did not run
    and stays due."""

    ask: str
    kind: Kind
    thread: str
    path: str
    say: str
    due: tuple[str, ...] = ()


def questions_of(ask: Ask) -> str:
    """The ask's questions as one line says them: its one prompt, or each prompt by its
    number, never its title alone."""
    if len(ask.questions) == 1:
        return ask.questions[0].prompt
    numbered = (f"Q{one.number}. {one.prompt}" for one in ask.questions)
    return " ".join(numbered)


def said(slug: str, ask: Ask) -> str:
    """The line the session says in the terminal: in the session, a line's question, or where
    its page opens (the criteria's page); for a talk's page in the Inbox, the thread's link and
    the command that shows it over the session, and none of its questions; for a version of the
    mockup, its question and the thread's link, where he answers only on its card; for every
    other ask, the questions, the thread's link, and that the owner may type his answer here."""
    if ask.place == place.IN_SESSION:
        if ask.kind == "line":
            return ask.questions[0].prompt
        return PAGE.format(slug, ask.id)
    link = ask.receipt.url if ask.receipt else ""
    if ask.at_mac:
        return AT_MAC.format(slug, ask.id, link)
    asked = questions_of(ask)
    line = CARD if mockup_end.is_version(ask) else INBOX
    return line.format(asked, link)


def kind_of(parsed: Parsed, asked: recorded.Asked) -> Kind:
    """The kind of the ask of the checked file `parsed`: a page when it names an explainer,
    else the file's kind (`kind.asked_kind`)."""
    return kind.asked_kind(parsed, explainer=asked.explainer.name)


def put(folder: Path, slug: str, asked: recorded.Asked, inbox: Inbox) -> Put:
    """Check the ask, write it in its place, and send it as the session when its place is the
    Inbox, which must run then, before anything is written; refused in a task that runs without
    the owner, a night's too, which asks him nothing, for a version of the mockup that its
    one check refuses, and for the next version while the version before waits for the
    owner's answer (`mockup_checks.read_first`)."""
    workspace = places.workspace(folder)
    text = checked.text_of(asked.path)
    record = release.checked(workspace.state, slug)
    talk = place.talk_asked(record.task)
    parsed = checked.checked(record, asked.path, text, asked.replaces)
    version_checked(places.task_folder(workspace.state, slug), slug, (asked, parsed))
    if place.ask_place_of(talk=talk, kind=kind_of(parsed, asked)) == place.IN_INBOX:
        inboxes.running(inbox, talk=talk)
    if asked.mockup is not None:
        mockup_checks.read_first(record.task)
    return put_in_place(workspace, slug, asked, text, inbox)


def version_checked(
    folder: Path, slug: str, given: tuple[recorded.Asked, Parsed]
) -> None:
    """Refuse the ask of a version of the mockup, `given` with its checked file, whose version
    the one check of a version refuses, or whose file is not of the version's one form, before
    anything is written (`mockup_checks.py`); an ask of no version passes."""
    asked, parsed = given
    if asked.mockup is None:
        return
    mockup_checks.checked(folder, slug, asked.mockup)
    mockup_checks.asked(parsed, asked.path)


def put_in_place(
    workspace: places.Workspace,
    slug: str,
    asked: recorded.Asked,
    text: str,
    inbox: Inbox,
) -> Put:
    """Write the checked ask `text` in its place, which its write reads, and send it to the
    Inbox `inbox` as the session when that is its place; what the command says of it."""
    where = (workspace.state, slug)
    done = recorded.written(*where, asked, text, inbox)
    if done.ask.place == place.IN_SESSION:
        return put_of(where, done.ask)
    sender = made.sender_of(asked.claude)
    ask = send.sent(inbox, where, done.ask, sender, clock.now())
    return put_of(where, ask)


def put_of(where: tuple[Path, str], ask: Ask) -> Put:
    """What the command says of the ask on record in the task `where` names (its state folder
    and its slug)."""
    state, slug = where
    folder = places.task_folder(state, slug)
    return Put(
        ask=ask.id,
        kind=ask.kind,
        thread=ask.receipt.url if ask.receipt else "",
        path=str(folder / ask.path),
        say=said(slug, ask),
    )
