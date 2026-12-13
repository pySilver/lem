"""The findings called under the bar that Jev reads before the review: the items the branch
adds with `worth: no`, as the tip has them, which `propose` also takes as `facts.under`
(`propose_seen.py`; `docs/plans/2026-12-06-jev-worth-before-the-last-review.md`, task 2,
criterion 4), and each line under a heading "Seen, not filed" of the task's report, at any
level, that carries `under:`, which a builder or the polish pass gave in place of an item
(`docs/plans/2026-12-13-under-bar-defects-get-no-file.md`, task 2). The fast track writes that
heading as `## Seen, not filed`, and a polish pass often as `### Seen, not filed` under a heading
of its own, so the level does not count.

`lem land read` asks before it publishes the brief, with the reads, the cache and the send rule
of `propose` (`app/landing/propose_jev.py`). An item or a line that Jev reads as over the bar
stops the read once, and an item again while it gives no reason
(`model/landing/jev_stops.py`): its change of `worth`, or the item filed for a line, is then a
commit the review reads, and no commit for it comes after the last review. A line of the report
is parsed as `propose` parses a line of the notes (`propose_jev.line_asked`), so its key is the
one `propose` finds when the session copies the line word for word into the notes, and Jev is
not asked again. The same lines go into the review's facts (`review_facts.gathered`), so that
the review files no second finding for a defect a builder already saw.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import backlog, propose_items, propose_jev
from lem.kernel.errors import Refusal
from lem.model.landing import jev_stops, propose_lines, propose_notes
from lem.model.landing.propose_jev import Asked, item_asked, line_asked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.items import BacklogItem
    from lem.ports.git import Git


def under_of(
    git: Git, where: Path, tip: str, added: propose_items.Heads
) -> tuple[BacklogItem, ...]:
    """Each of the items the branch adds that says `worth: no`, as the tip has it."""
    found = (
        backlog.read_at(git, where, tip, filing.path)
        for filing in added
        if filing.worth == "no"
    )
    return tuple(filter(None, found))


def under(context: Context, commits: propose_items.Span) -> tuple[BacklogItem, ...]:
    """Each item the branch adds between the two commits with `worth: no`."""
    git, where = context.ports.git, context.worktree
    changed = git.diff_stat(where, *commits).paths
    added = propose_items.added(git, where, commits, changed)
    return under_of(git, where, commits[1], added)


def fenced(slug: str, said: Refusal) -> Refusal:
    """The refusal of a report whose code block never closes, which names the report."""
    return Refusal(
        "report-fence",
        said.why.replace(propose_notes.WHERE, f"the task's {jev_stops.REPORT}"),
        f"close the fence in {jev_stops.REPORT} of the task's folder, then lem land read "
        f"{slug} again",
    )


def seen_entries(folder: Path, slug: str) -> tuple[propose_lines.Entry, ...]:
    """Each entry under a heading "Seen, not filed" of the task's report, at any level, that
    carries `under:`, as its lines; none when the report is not there."""
    path = folder / jev_stops.REPORT
    if not path.is_file():
        return ()
    title = propose_lines.SEEN.removeprefix(propose_notes.HEADING).strip()
    parts = propose_notes.titled(path.read_text(encoding="utf-8"), title)
    if isinstance(parts, Refusal):
        raise fenced(slug, parts)
    found = (entry for part in parts for entry in propose_lines.entries(part.lines))
    return tuple(entry for entry in found if line_asked(entry) is not None)


def seen_lines(context: Context) -> tuple[str, ...]:
    """The text of each line of the report under "Seen, not filed" that carries `under:`, as
    the review is told of it."""
    entries = seen_entries(context.folder, context.record.task.slug)
    return tuple("\n".join(entry).strip() for entry in entries)


def line_of(entry: propose_lines.Entry) -> Asked | None:
    """A line of the report called under the bar, its label naming the report."""
    found = line_asked(entry)
    if found is None:
        return None
    return replace(found, label=f"{jev_stops.LINE}{found.label}")


def asked(context: Context, commits: propose_items.Span) -> Context:
    """The context with Jev's read of each item and each line of the report kept, or the
    read's refusal."""
    filings = tuple(map(item_asked, under(context, commits)))
    entries = seen_entries(context.folder, context.record.task.slug)
    lines = tuple(filter(None, map(line_of, entries)))
    return propose_jev.before_review(context, (*filings, *lines))
