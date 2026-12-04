"""The count of the decisions taken without the owner: a tool run by hand, which asserts nothing.

    .venv/bin/python -I tools/decision_count.py [--state .lem/state] [--days 14]

It reads `settled.jsonl` of the state folder (`src/lem/records/counted.py`), the lines whose
moment is in the last `--days` days, and prints how many decisions each level took without the
owner, how many of them were picks by time (only lines of Lem 0.4.19 carry one: the pick by
time is gone), and under the question gate what each of its
decisions cited, equal citations counted together: a ruling or an earlier answer that settles
many questions is the signal for the decision about a coordinator. A line that does not decode,
or whose moment is after now, is skipped and counted. The questions that reached the owner are
not in this file; the last line says where they are.
"""

import argparse
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path

import msgspec

from lem.records.counted import Settled
from lem.store.count import COUNT

GATE = "gate"
WHERE = (
    "The questions that reached the owner are not counted here: each is in its task's record "
    "until retention folds the task (after state.keep_days days with nothing new), and in the "
    "task's Inbox thread when it waited longer than one look."
)


def lines_of(path: Path, since: datetime, now: datetime) -> tuple[list[Settled], int]:
    """The lines from `since` to `now`, and the number of lines skipped: one that does not
    decode, or one after `now`."""
    decoder = msgspec.json.Decoder(Settled)
    found: list[Settled] = []
    skipped = 0
    for raw in path.read_bytes().split(b"\n"):
        if not raw.strip():
            continue
        try:
            line = decoder.decode(raw)
        except msgspec.DecodeError:
            skipped += 1
            continue
        if line.at > now:
            skipped += 1
        elif line.at >= since:
            found.append(line)
    return found, skipped


def report(found: list[Settled]) -> list[str]:
    """The printed lines of the count of `found`."""
    levels = Counter(line.by for line in found)
    cites = Counter(line.why for line in found if line.by == GATE)
    said = [f"Decisions settled without the owner: {levels.total()}"]
    for level, number in sorted(levels.items()):
        said.append(f"  {level:<10} {number:>4}")
        if level == GATE:
            ordered = sorted(cites.items(), key=lambda pair: (-pair[1], pair[0]))
            said.extend(f"    {times:>4}  {why}" for why, times in ordered)
    picks = sum(line.waited is not None for line in found)
    said.append(f"Picks by time: {picks}")
    return said


def main() -> None:
    """Print the count of the state folder's file for the days asked."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", type=Path, default=Path(".lem/state"))
    parser.add_argument("--days", type=int, default=14)
    given = parser.parse_args()
    path = given.state / COUNT
    now = datetime.now(UTC)
    since = now - timedelta(days=given.days)
    print(
        f"{path}, {since:%Y-%m-%d %H:%M} to {now:%Y-%m-%d %H:%M} UTC ({given.days} days)"
    )
    if path.is_file():
        found, skipped = lines_of(path, since, now)
        print("\n".join(report(found)))
        print(f"Lines skipped (not readable, or after now): {skipped}")
    else:
        print("No file: no decision was counted in this state folder.")
    print(WHERE)


if __name__ == "__main__":
    main()
