"""The latest cumulative Codex token count per task session. Cache hits are part of input.

Count each recorded rollout once. A missing file and a damaged line are visible in the sums.
"""

from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_rollout
from lem.ports.harness import Tokens
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.ports.harness import Transcript


class Usage(Frozen, frozen=True, kw_only=True):
    """Cumulative usage. Codex includes cached input in input, and reasoning in output."""

    input_tokens: int
    output_tokens: int
    cached_input_tokens: int = 0
    cache_write_input_tokens: int = 0

    def counts(self) -> Counter[str]:
        """Lem's non-overlapping token categories."""
        return Counter(
            input=self.input_tokens
            - self.cached_input_tokens
            - self.cache_write_input_tokens,
            output=self.output_tokens,
            cache_read=self.cached_input_tokens,
            cache_write=self.cache_write_input_tokens,
        )


class Total(Frozen, frozen=True, kw_only=True):
    """Counts for the whole thread."""

    total_token_usage: Usage


class Count(Frozen, frozen=True, kw_only=True):
    """The native token_count event."""

    kind: str = msgspec.field(name="type")
    usage: Total = msgspec.field(name="info")


def read(path: Path) -> Counter[str]:
    """The newest cumulative count and the unread lines."""
    try:
        with path.open("rb") as lines:
            return counted(lines)
    except OSError:
        return Counter(missing=1)


def counted(lines: Iterable[bytes]) -> Counter[str]:
    """Preserve the latest count and the number of unreadable frames."""
    totals: Counter[str] = Counter()
    unread = 0
    for line in lines:
        row = codex_rollout.decoded(line, codex_rollout.Row)
        if row is None:
            unread += bool(line.strip())
        elif row.kind == "event_msg":
            totals = update(row, totals)
    totals["unread"] = unread
    return totals


def tokens(transcripts: tuple[Transcript, ...]) -> Tokens:
    """Sum the most recent cumulative count from each distinct recorded rollout."""
    totals: Counter[str] = Counter()
    for path in dict.fromkeys(Path(one.path) for one in transcripts):
        counts = read(path)
        totals.update(counts)
        if not counts["missing"]:
            totals["sessions"] += 1
    return Tokens(**totals)


def update(row: codex_rollout.Row, before: Counter[str]) -> Counter[str]:
    """A cumulative count replaces the prior one; any other event preserves it."""
    entry = codex_rollout.decoded(row.payload, Count)
    return (
        entry.usage.total_token_usage.counts()
        if entry and entry.kind == "token_count"
        else before
    )
