"""The independent read of the run that passed. Take its two files together, once, for
the review of this change. A missing, stale or incomplete pair leaves the whole review to
the agent. With proof to judge, the agent gets the source paths. With none, Lem can record
the answer and copy the report itself.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import review_answer, review_brief, review_changes, trim_carry
from lem.kernel import files
from lem.model.landing import early, early_evidence, early_report, early_taken, review
from lem.model.landing.review_said import Said
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.review_due import Facts
    from lem.records.landing.checks import Checked

# Step 8 of prompts/review.md. Only these two lists may be left out of an answered read.
REQUIRED = frozenset(Said.__struct_encode_fields__) - {"should_items", "out_of_reach"}
type Fields = dict[str, msgspec.Raw]


class Pair(Frozen, frozen=True, kw_only=True):
    """The source for the brief, the decoded formal bytes and the early report as written."""

    source: early_taken.Early
    answer: review_answer.Answer
    report: str

    def marked(self) -> bytes:
        """Name the source of the copy above the complete report."""
        by = ", ".join(self.answer[0].answered)
        run = self.source.run
        return f"Early review by {by} for run {run}\n\n{self.report}".encode()


def taken(context: Context, brief: review_brief.Brief, facts: Facts) -> Pair | None:
    """Only a review of the change on the fast track can take an early read."""
    if early.track(context.record) or brief.resolution or brief.later_run:
        return None
    checked = (context.record.landing or Landing()).checked
    run = early_taken.run_of(checked, context.world.tip)
    if checked is None or not run:
        return None
    try:
        pair = read_of(context, brief, checked, run)
    except OSError, UnicodeDecodeError, msgspec.DecodeError:
        return None
    if pair is None or linked(context.folder / brief.record):
        return None
    refused = review.refused(
        context.record, context.world, pair.answer[0], facts, early=True
    )
    return None if refused else pair


def read_of(
    context: Context, brief: review_brief.Brief, checked: Checked, run: str
) -> Pair | None:
    """Check all the briefs of this run, even when the session took its line twice."""
    # A proof brief can name the source again. Only the automatic copy writes the
    # reviewer's files, so it must stop once the reviewer has the assignment.
    if not brief.inputs.proof and review_changes.assigned(
        context.record, brief.attempt
    ):
        return None
    if not review_changes.current_run(context.record, run):
        return None
    path = context.folder / early.ANSWER.format(run)
    asked = early_taken.Begun(
        task=brief.task,
        small=True,
        run=run,
        tip=checked.tip,
        base=checked.base,
        attempt=brief.attempt,
        floor=brief.floor,
        inputs=early_taken.Inputs(range=brief.inputs.range, topics=brief.inputs.topics),
    )
    begun = tuple(
        msgspec.json.decode(one.read_bytes(), type=early_taken.Begun)
        for one in path.parent.glob("read-*.json")
    )
    if not early_taken.counts(asked, begun):
        return None
    source = early_taken.Early(
        answer=str(path), run=run, tip=checked.tip, base=checked.base
    )
    return paired(context, path, source, brief.inputs)


def formal(body: bytes, run: str) -> review_answer.Answer | None:
    """Remove only the verified run key. Keep explicit zeros and empty lists that a
    second encoding of Said would omit, and decode the bytes the record will cite."""
    fields = msgspec.json.decode(body, type=Fields)
    marker = fields.pop(early.EARLY, None)
    if marker is None or msgspec.json.decode(marker, type=str) != run:
        return None
    if not REQUIRED.issubset(fields):
        return None
    return review_answer.decoded(msgspec.json.encode(fields))


def paired(
    context: Context,
    path: Path,
    source: early_taken.Early,
    inputs: review_brief.Inputs,
) -> Pair | None:
    """Take an answered read with an empty proof and its own complete report."""
    answer = formal(path.read_bytes(), source.run)
    if answer is None:
        return None
    said = answer[0]
    if not said.answered or said.proof or said.outside == 0:
        return None
    answered = {name.strip() for name in said.answered}
    if any(one.name.strip() in answered for one in said.silent):
        return None
    report = path.with_suffix(".md").read_bytes().decode("utf-8")
    change = early_report.Change(
        span=inputs.range,
        repairs=inputs.repairs,
        added=added_by(context, inputs.range, said),
    )
    if not early_report.matches(report, source, change, said, context.record):
        return None
    return Pair(source=source, answer=answer, report=report)


def added_by(context: Context, span: str, said: Said) -> early_evidence.Added:
    """Each test out of reach that the branch adds (step 7 of prompts/review.md), read only in
    the files git names as changed: a path outside the repository or a folder is none of them,
    so git never reads it. When the range takes a test of the base away (a move of its file, a
    rename, a deletion), none counts: a test at a new place may be that test."""
    if not said.out_of_reach:
        return frozenset()
    since, _, until = span.partition("..")
    texts = changed_texts(context, (since, until))
    if any(early_evidence.loses(*pair) for pair in texts.values()):
        return frozenset()
    named = ((early_evidence.plain(test.path), test.test) for test in said.out_of_reach)
    return frozenset(one for one in named if adds_in(texts, one))


def changed_texts(context: Context, ends: tuple[str, str]) -> early_evidence.Texts:
    """Each path the range changes, a move as its two paths, with its file at both ends."""
    git, where = context.ports.git, context.worktree
    return {
        path: trim_carry.shown(git, where, ends, path)
        for path in git.changed_paths(where, *ends)
    }


def adds_in(texts: early_evidence.Texts, named: tuple[str, str]) -> bool:
    """The test's file is one the range changes, and it adds the test there."""
    path, test = named
    pair = texts.get(path)
    return pair is not None and early_evidence.adds(*pair, test)


def linked(path: Path) -> bool:
    """The readers of a recorded review take only ordinary files (review_files.report)."""
    return (
        path.parent.is_symlink()
        or path.is_symlink()
        or path.with_suffix(".md").is_symlink()
    )


def published(folder: Path, number: int, body: bytes, report: bytes) -> None:
    """Write both files of the due attempt before the record cites the accepted bytes.
    A retry may find a partial copy from a different run at the same attempt number."""
    path = folder / review_brief.RECORD.format(number)
    path.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(path.with_suffix(".md"), report)
    files.write_whole(path, body)
