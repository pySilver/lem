"""The owner's line of one run of retention, and the server's log line of its hourly run
(`project.cmd_prune` and `serve.prune_line` on `main`): the old ended tasks deleted whole with
their lines in the two logs, those a live step still needs, and the removal of the old folders,
then the counts of the tasks, files and bytes of the cut of the young ended tasks."""

from typing import TYPE_CHECKING

from lem.kernel import clock

if TYPE_CHECKING:
    from lem.store.retention.answer import Pruned
    from lem.store.retention.files import Failed, Skipped

# Bytes in a decimal megabyte, as the line shows them.
MEGABYTE = 1_000_000


def said(run: Pruned) -> str:
    """What the run did, or would do."""
    verb = "would remove" if run.dry_run else "removed"
    delete = "would delete" if run.dry_run else "deleted"
    keep = "would keep" if run.dry_run else "kept"
    day = clock.minute(run.before)[:10]
    size = run.bytes / MEGABYTE
    return (
        f"{delete} {len(run.deleted)} ended tasks with nothing new since {day} whole, "
        f"{run.files} files, with their {run.lines} lines of settled.jsonl and "
        f"merge-line.jsonl, {keep} {len(run.needed)} such tasks whole that a live step "
        f"still needs, and {verb} {len(run.folders)} old folders and copies, "
        f"{size:.1f} MB{cut_said(run)}"
    )


def cut_said(run: Pruned) -> str:
    """What the cut of the young ended tasks did, or would do; nothing when it cut nothing."""
    cut = run.cut
    if not cut.files:
        return ""
    verb = "would remove" if run.dry_run else "removed"
    size = cut.bytes / MEGABYTE
    return (
        f"; {verb} {cut.files} files of {len(cut.tasks)} ended tasks quiet for an hour, so "
        f"that each keeps only the files a later step reads, {size:.1f} MB"
    )


def quiet(run: Pruned) -> bool:
    """Whether the run deleted, removed, skipped and failed nothing: the server logs no line
    for it. A file removed counts when it was empty too, and a task a live step keeps does
    not, so that a task kept for weeks fills no log."""
    cut = run.cut
    counts = (run.files, run.bytes, run.lines, cut.files, cut.bytes)
    lists = (run.deleted, run.folders, run.skipped, run.failed)
    return not any(counts) and not any(lists)


def logged(run: Pruned) -> str:
    """The server's log line of a run that did something: what it did, then each skip and
    each failure."""
    parts = [f"lem prune: {said(run)}"]
    parts.extend(map(skipped_line, run.skipped))
    parts.extend(map(failed_line, run.failed))
    return "; ".join(parts)


def skipped_line(skipped: Skipped) -> str:
    """One path that stayed, and why."""
    return f"skipped {skipped.path}: {skipped.why}"


def failed_line(failed: Failed) -> str:
    """One removal that failed, and the error."""
    return f"failed {failed.path}: {failed.error}"
