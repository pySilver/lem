"""The files of an ended task's folder that its record names and a later step reads
(`permitted.py`): each failed command's log, the review the careful merge followed, each
breaker's document and handoff, the investigation's report, each unsent ask's folder and
attachments, and the pictures the owner's request names.
"""

import re
from typing import TYPE_CHECKING

from lem.model.asks.kept import unsent
from lem.model.landing import merged_read
from lem.records.decisions import Breaker
from lem.records.journal.landing import CheckEnd
from lem.store.retention import careful_merge

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.record import Record

# The owner's pictures of the request, which the request's last line names
# (`app/tasks/pictures.py`, `line`), and which the Overview shows under it
# (`board/views/panel/images.py`).
MEDIA = "media/"
NAMED = r"(?<![\w/.-]){0}(?![\w/-])"


def failed_logs(record: Record) -> frozenset[str]:
    """The log of each command that failed in any run, by the journal's check ends and the
    landing's last checks: a failure wins over a pass of the same path."""
    ran = (
        command
        for entry in record.journal
        if isinstance(entry, CheckEnd)
        for command in entry.commands
    )
    journal = (one.output for one in ran if not one.passed and one.output)
    checked = record.landing.checked if record.landing else None
    outcomes = checked.outcomes if checked else ()
    last = (one.output for one in outcomes if not one.passed)
    return frozenset((*journal, *last))


def followed_review(record: Record) -> frozenset[str]:
    """The review file of the read that the merge agent's merge of a careful change followed,
    which the Overview shows (`board/views/panel/merged.py`); none for any other landing."""
    landing = record.landing
    if landing is None or not careful_merge.merged_careful(record):
        return frozenset()
    read = merged_read.followed(landing)
    review = read.review if read else None
    return frozenset((review,)) if review else frozenset()


def breaker_files(record: Record) -> frozenset[str]:
    """Each breaker's document and handoff, which the tab Criteria links
    (`board/views/criteria/links.py`)."""
    stops = (one for one in record.task.decisions if isinstance(one, Breaker))
    return frozenset(path for one in stops for path in (one.document, one.handoff))


def report_of(record: Record) -> frozenset[str]:
    """The investigation's report, which the Overview names (`board/views/panel/now.py`) and
    the next task of an investigation copies (`skills/lem/stages/investigate.md`)."""
    found = record.task.investigation
    report = found.report if found else None
    return frozenset((report,)) if report else frozenset()


def ask_folders(record: Record) -> frozenset[str]:
    """The folder of each ask that waits for its send, kept whole with its stored text and
    pictures (`app/asks/stored.py`, `text_of`): `lem ask show SLUG` sends such an ask in any
    status."""
    folders = (one.path.rpartition("/")[0] for one in unsent(record))
    return frozenset(folder for folder in folders if folder)


def ask_files(record: Record) -> frozenset[str]:
    """The stored text and the attachments of each ask that waits for its send
    (`app/asks/send.py`, `message_of`)."""
    waiting = unsent(record)
    return frozenset(path for one in waiting for path in (one.path, *one.attachments))


def requested(record: Record, files: Iterable[str]) -> frozenset[str]:
    """The pictures of `MEDIA` that the owner's request names by their path."""
    ask = record.task.ask
    return frozenset(
        path for path in files if path.startswith(MEDIA) and named_in(path, ask)
    )


def named_in(path: str, text: str) -> bool:
    """Whether `text` names `path` as a whole path, not as a part of a longer one."""
    return re.search(NAMED.format(re.escape(path)), text) is not None
