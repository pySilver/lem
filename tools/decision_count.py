"""The count of the questions of a repository's tasks: a tool run by hand, which asserts nothing.

    .venv/bin/python -I tools/question_count.py [--state .lem/state] [--days 14]

It reads `questions.jsonl` of the state folder (`src/lem/records/counted.py`), the lines of the
last `--days` days, and prints: how many questions reached the owner, for each kind, with how
many ended, the median and the longest wait of those; how many a pick by time took; and how many
decisions a level of the ladder settled without him, for each level. A question is its task and
its id: the lines of one question (a wait that his park put aside and gave back, a card read
again) count once, and its wait is that of its last end. A line that does not decode is
skipped, and counted at the end. Which of the questions a coordinator could have answered is a
reader's judgment, beside the owner's rulings: the lines hold the words for it.
"""

import argparse
import statistics
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path

import msgspec

from lem.records.counted import Asked, Ended, Line, Settled

COUNT = "questions.jsonl"
MINUTE = 60
HOUR = 3600


def lines_of(path: Path, since: datetime) -> tuple[list[Line], int]:
    """The lines of the file from `since` on, and the number of lines that did not decode."""
    decoder = msgspec.json.Decoder(Line)
    found: list[Line] = []
    skipped = 0
    for raw in path.read_bytes().split(b"\n"):
        if not raw.strip():
            continue
        try:
            line = decoder.decode(raw)
        except msgspec.DecodeError:
            skipped += 1
            continue
        if line.at >= since:
            found.append(line)
    return found, skipped


def waited(seconds: float) -> str:
    """A wait in minutes, or in hours and minutes."""
    whole = round(seconds)
    if whole < HOUR:
        return f"{whole // MINUTE} min"
    return f"{whole // HOUR} h {whole % HOUR // MINUTE:02d} min"


def waits_line(waits: list[int]) -> str:
    """The median and the longest of `waits`, or a dash."""
    if not waits:
        return "-"
    return f"median {waited(statistics.median(waits))}, longest {waited(max(waits))}"


def report(found: list[Line]) -> list[str]:
    """The printed lines of the count of `found`."""
    kinds: dict[tuple[str, str], str] = {}
    ends: dict[tuple[str, str], Ended] = {}
    for line in found:
        if isinstance(line, Asked | Ended):
            kinds[line.task, line.id] = line.on
        if isinstance(line, Ended):
            ends[line.task, line.id] = line
    by_kind: defaultdict[str, list[tuple[str, str]]] = defaultdict(list)
    for key, kind in kinds.items():
        by_kind[kind].append(key)
    said = [f"Questions that reached the owner: {len(kinds)}"]
    for kind, keys in sorted(by_kind.items()):
        done = [ends[key].waited for key in keys if key in ends]
        said.append(
            f"  {kind:<10} {len(keys):>4} asked, {len(done):>4} ended, wait: "
            f"{waits_line(done)}"
        )
    every = [one.waited for one in ends.values()]
    taken = sum(one.how == "taken" for one in ends.values())
    said.extend((f"All that ended: {waits_line(every)}", f"Taken by time: {taken}"))
    levels = Counter(line.by for line in found if isinstance(line, Settled))
    said.append(f"Decisions settled without the owner: {levels.total()}")
    said.extend(f"  {level:<10} {count:>4}" for level, count in sorted(levels.items()))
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
    if not path.is_file():
        print("No file: no question was counted in this state folder.")
        return
    found, skipped = lines_of(path, since)
    print("\n".join(report(found)))
    print(f"Lines skipped (not readable): {skipped}")


if __name__ == "__main__":
    main()
