"""The look of the folds of an explainer page in the copy the board serves (`taskfiles.raw`;
criteria 6 and 7 of `docs/plans/2026-12-13-one-current-explainer-on-the-panel.md`).

The board's stylesheet cannot reach the page, whose frame is sandboxed and of another origin, so
the served copy carries the look of `model/task/explainer_look.py` (the folds in the story's
column, the text's whole height, a Copy button) right after the fold's end marker. A page that
Lem stores now carries the same look after that marker; its script runs once on a page, so a
second copy of it adds nothing.

Only the response changes: the stored file keeps its bytes, which the readers of the fold read
(`explainer_fold.markdown_of`, `lem task explainer --read`, "Check your read" and "what changed
since you saw it"). A page with no fold, or a fold with no text field, is served as stored.
"""

from lem.model.task import explainer_fold, explainer_look

START = explainer_fold.START.encode()
END = explainer_fold.END.encode()
OPEN = explainer_fold.OPEN.encode()
LOOK = explainer_look.LOOK.encode()


def served(body: bytes) -> bytes:
    """The explainer page `body` as the board serves it: its fold's look right after the fold's
    end marker, or the page as stored when it has no fold with a text field."""
    start = body.find(START)
    if start < 0:
        return body
    end = body.find(END, start)
    if end < 0 or body.find(OPEN, start, end) < 0:
        return body
    at = end + len(END)
    return b"".join((body[:at], LOOK, body[at:]))
