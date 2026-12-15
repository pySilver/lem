"""The one check of a version of the mockup, before an ask shows it to the owner: the version's ask
(`lem ask put --file FILE --mockup NAME`) and the criteria's ask that shows the approved version
(`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, "The rules two tasks share").

A version is a file at the top of the task's folder, `mockup-N.html`, N from 1, of the one form of
`model/task/mockups.py` (`NAMED`). It is no explainer page: its name is no kind of
`model/task/explainers.py`. The check refuses a name of another form, a file that is not there, a
file past the size a review opens by itself (`explainers.LIMIT`, the one limit of each document of
a review), and a file that does not say "Mockup, not the product", the mark that tells the owner
it is no picture of the built change.
Each refusal's code is named here once, and a refused version leaves nothing written.

The ask of a version also has one form (`model/asks/mockup_end.py`, `FORM`), whose three answers
its reading takes: a file of another form is refused before anything is written (`asked`).

The ask of the next version waits for the owner's words on the version before (`read_first`;
"His answer on a version, way by way" of the plan, row E): it is refused while that version still
waits for his answer (`mockup-waits`), so that no old version's question stays answerable beside
the next one, and while a reply of his with his own words after it was listed for it and no take
read it (`mockup-reply-unread`, `late_listed.version_words`), so that his notes there reach the
next version.
"""

from typing import TYPE_CHECKING

from lem.app.asks import replies
from lem.kernel.errors import Refusal
from lem.model.asks import made, mockup_end
from lem.model.task import explainers, mockups

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.asks.reading import Parsed
    from lem.ports.plannotator import Inbox
    from lem.records.task import Task

MARK = "Mockup, not the product"
NAME_CODE = "mockup-name"
MISSING_CODE = "mockup-missing"
LARGE_CODE = "mockup-too-large"
UNMARKED_CODE = "mockup-unmarked"
FORM_CODE = "mockup-ask"
FIX = (
    "make the version as `mockup-N.html` at the top of the task's folder, N the next number "
    "the folder does not hold, with made-up data and the words "
    f'"{MARK}" on the page, at most {explainers.LIMIT:,} bytes; then put the ask again'
)
FORM_FIX = (
    'write the ask with one `:::question` block, "Is the mockup right?", whose options are '
    "`Change it`, `It is right` and `Cancel the task`; then put the ask again"
)


def fault_of(folder: Path, name: str) -> tuple[str, str] | None:
    """The code and the why of the first fault of the version `name` in the task's `folder`,
    or None when it may be shown."""
    if mockups.NAMED.fullmatch(name) is None:
        return (
            NAME_CODE,
            "is no name `mockup-N.html` of a file at the top of the task's folder",
        )
    path = folder / name
    if not path.is_file():
        return MISSING_CODE, f"is not in the task's folder ({path})"
    body = path.read_bytes()
    if len(body) > explainers.LIMIT:
        return (
            LARGE_CODE,
            f"is {len(body):,} bytes, past the {explainers.LIMIT:,} a review opens",
        )
    if MARK.encode() not in body:
        return UNMARKED_CODE, f'does not say "{MARK}"'
    return None


def checked(folder: Path, slug: str, name: str) -> Path:
    """The path of the version `name` in the task's `folder`, once it may be shown to the owner;
    refused, with its own code, when its name is of another form, its file is not there, it
    is past `explainers.LIMIT` bytes, or it does not say `MARK`."""
    fault = fault_of(folder, name)
    if fault is not None:
        code, why = fault
        raise Refusal(code, f"the version {name!r} of {slug} {why}", FIX)
    return folder / name


def asked(parsed: Parsed, path: Path) -> None:
    """Refuse the ask of a version, the file `path` of the parts `parsed`, when it is not of
    the one form whose three answers its reading takes (`mockup_end.FORM`)."""
    fault = mockup_end.form_fault(parsed)
    if fault is not None:
        raise Refusal(FORM_CODE, f"{path} lacks: {fault}", FORM_FIX)


def read_first(task: Task, inbox: Inbox) -> None:
    """Refuse the ask of the next version of the mockup of `task` while the version before
    still waits for the owner's answer, or while his reply with his own words after its answer
    was listed for it and no take read it, with the reply's id and the steps that take it."""
    before = next(
        (ask for ask in reversed(task.asks) if mockup_end.is_version(ask)), None
    )
    if before is None:
        return
    slug = task.slug
    if made.waiting(before):
        raise Refusal(
            "mockup-waits",
            f"the version {before.mockup} of {slug} still waits for the owner's answer (the "
            f"ask {before.id}), and its question would stay answerable beside the next one",
            f"take his answer first (lem ask show {slug} lists his replies), or close its ask "
            f'with lem ask close {slug} {before.id} --why "WHY"; then put the ask again',
        )
    if before.receipt is None:
        return
    found = replies.unhandled(inbox, (before,), task.heard)
    if found:
        listed = ", ".join(one.id for one in found)
        raise Refusal(
            "mockup-reply-unread",
            f"the owner wrote on the version {before.mockup} of {slug} after Lem took its "
            f"answer, in {listed}, and no take read it",
            f"take it with lem ask took {slug} --inbox {found[0].id}, write his words into "
            "interview-notes.md and into the next version, then put the ask again",
        )
