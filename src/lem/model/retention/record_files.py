"""The files of an ended task's folder that its record names and a later step reads
(`permitted.py`): each failed command's log, and each log the record cannot place once a failed
command on record names none, the review the careful merge followed, each breaker's document and
handoff, the investigation's report, the folder and attachments of each ask that still waits,
and the pictures the owner's request names.
"""

import re
from typing import TYPE_CHECKING

from lem.model.asks import made, moved
from lem.model.landing import merged_read
from lem.records.decisions import Breaker
from lem.records.journal.landing import CheckEnd
from lem.store.retention import careful_merge

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.asks import Ask
    from lem.records.journal.landing import CommandEnd
    from lem.records.landing.checks import Outcome
    from lem.records.record import Record

# The check logs, each named by its command's `output` in a check end written from 2026-11-29.
CHECKS = "checks/"
# The owner's pictures of the request, which the request's last line names
# (`app/tasks/pictures.py`, `line`), and which the Overview shows under it
# (`board/views/panel/images.py`).
MEDIA = "media/"
NAMED = r"(?<![\w/.-]){0}(?![\w/-])"


def failed_logs(record: Record) -> frozenset[str]:
    """The log of each command that failed in any run, by the journal's check ends and the
    landing's last checks: a failure wins over a pass of the same path."""
    failed = (one for one in ran_of(record) if not one.passed)
    journal = (one.output for one in failed if one.output)
    last = (one.output for one in outcomes_of(record) if not one.passed)
    return frozenset((*journal, *last))


def unplaced_logs(record: Record, files: Iterable[str]) -> frozenset[str]:
    """Each check log of `files` that no command on record names, once a command on record
    failed with no log named: a check end written before Lem kept the path of a command's
    output (21b2353bd, 2026-11-29) names none, so its failed log is one the record cannot
    place, and each such log stays (criterion 2: a failed log stays "in any run")."""
    ran = ran_of(record)
    if all(one.passed or one.output for one in ran):
        return frozenset()
    commands = (*ran, *outcomes_of(record))
    placed = {one.output for one in commands}
    return frozenset(
        path for path in files if path.startswith(CHECKS) and path not in placed
    )


def ran_of(record: Record) -> tuple[CommandEnd, ...]:
    """Each command of each check run in the journal."""
    return tuple(
        command
        for entry in record.journal
        if isinstance(entry, CheckEnd)
        for command in entry.commands
    )


def outcomes_of(record: Record) -> tuple[Outcome, ...]:
    """Each command of the landing's last checks."""
    checked = record.landing.checked if record.landing else None
    return checked.outcomes if checked else ()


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
    """The folder of each ask that still waits (`waiting_asks`), kept whole with its stored
    text and pictures (`app/asks/stored.py`, `text_of`): the owner's Inbox shows the pictures
    of a question it took by their paths in `ask/ID/media/`, and `app/asks/page_made.py` reads
    the ask's text again for a page that waits in the session."""
    folders = (one.path.rpartition("/")[0] for one in waiting_asks(record))
    return frozenset(folder for folder in folders if folder)


def ask_files(record: Record) -> frozenset[str]:
    """The stored text and the attachments of each ask that still waits (`waiting_asks`;
    `app/asks/send.py`, `message_of`)."""
    waiting = waiting_asks(record)
    return frozenset(path for one in waiting for path in (one.path, *one.attachments))


def waiting_asks(record: Record) -> tuple[Ask, ...]:
    """Each ask whose questions still wait, in the Inbox or in the session, and each ask that
    waits for its send (`model/asks/kept.unsent`): `lem ask show SLUG` sends such an ask in any
    status, and the owner may answer a question that waits long after the task went quiet, as
    an investigation's choice does (`skills/lem/stages/investigate.md`, step 4)."""
    return tuple(
        ask for ask in record.task.asks if made.waiting(ask) or moved.held_back(ask)
    )


def requested(record: Record, files: Iterable[str]) -> frozenset[str]:
    """The pictures of `MEDIA` that the owner's request names by their path."""
    ask = record.task.ask
    return frozenset(
        path for path in files if path.startswith(MEDIA) and named_in(path, ask)
    )


def named_in(path: str, text: str) -> bool:
    """Whether `text` names `path` as a whole path, not as a part of a longer one."""
    return re.search(NAMED.format(re.escape(path)), text) is not None
