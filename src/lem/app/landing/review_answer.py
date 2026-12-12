"""Read the review agent's answer once and publish the exact bytes Lem accepts.

The early read's answer is never a review's record: it holds the key `early` with its run id
(`model/landing/early.py`), which the record's form does not list, and a file with that key is
refused as `early-answer` before the decode, wherever it lies, so that each pull request rests on
a review written after its checks passed. The proof's check is no guard here: it passes an answer
for an empty proof (`model/landing/green_proof.py`)."""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import review_files
from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.model.landing.early import EARLY
from lem.model.landing.review_said import Said

if TYPE_CHECKING:
    from pathlib import Path

FORM = (
    "write the record as prompts/review.md, step 8, says: attempt, tip, kind, answered, bar "
    "and must when some source answered, and of ran, left_out, silent, proof, must_fix, "
    "should, nit, outside, should_items, careful and careful_why what applies"
)
type Answer = tuple[Said, bytes]


def decoded(body: bytes) -> Answer:
    """Decode the answer and keep the bytes that the decoder read."""
    return msgspec.json.decode(body, type=Said), body


def said(path: Path) -> Answer:
    """The review agent's record and its bytes; bad JSON is refused with its form, and the
    early read's answer as no review's record."""
    try:
        body = path.read_bytes()
    except OSError as error:
        raise unread(path, error) from error
    refused = early_answer(path, body)
    if refused is not None:
        raise refused
    try:
        return decoded(body)
    except msgspec.DecodeError as error:
        raise unread(path, error) from error


def unread(path: Path, error: Exception) -> Refusal:
    """The refusal of a file that is not the review's record."""
    return Refusal("review-file", f"{path} is not the review's record: {error}", FORM)


def early_answer(path: Path, body: bytes) -> Refusal | None:
    """The refusal of the early read's answer, an object that holds the key `early`; None for
    any other body, whose decode then judges it."""
    try:
        keys = msgspec.json.decode(body, type=dict[str, msgspec.Raw])
    except msgspec.DecodeError:
        return None
    if EARLY not in keys:
        return None
    return Refusal(
        "early-answer",
        f"{path} is the early read's answer (it holds the key `{EARLY}`), which no review's "
        "record stands in for: the review after the checks writes its own",
        "the review after the checks reads the early answer and writes the record as "
        "prompts/review.md, step 8, says, at the path `lem land read SLUG` names",
    )


def active(folder: Path, slug: str, given: str) -> Answer:
    """Read the submitted answer, which must be the agent's own file."""
    path = review_files.task_file(given, folder)
    archived = review_files.landing_before(folder, path, slug)
    if archived is not None:
        raise archived
    kept = review_files.looks_of(folder / review_files.ACCEPTED, path)
    if any(answer.is_relative_to(root) for root, answer in kept):
        raise Refusal(
            "kept-review",
            f"{path} is a review Lem accepted already",
            f"lem land read {slug} names the review whose answer the agent submits",
        )
    return said(path)


def published(folder: Path, body: bytes) -> str:
    """Publish the accepted bytes at a path of their own, relative to the task's folder."""
    named = review_files.accepted_name(body)
    files.publish(folder / named, body)
    return named
