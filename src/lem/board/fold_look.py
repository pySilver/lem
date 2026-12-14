"""The look of the folds of an explainer page in the copy the board serves (`taskfiles.raw`;
criteria 6 and 7 of `docs/plans/2026-12-13-one-current-explainer-on-the-panel.md`, task 2 of
`docs/plans/2026-12-14-explainer-boxes-keep-column-width.md`).

The board's stylesheet cannot reach the page, whose frame is sandboxed and of another origin, so
the look of the folds (`model/task/explainer_look.py`: the folds in the story's column, the
text's whole height, a Copy button) has to be in the page. A page that Lem stores carries it in a
block of its own right after the fold's end marker, and the board serves that page as stored, so
the look comes once. A page stored before that block existed has a fold with a text field and no
block: the board adds the block where `explainer_fold.folded` writes it now, so the old page
shows the same look and the same Copy button.

Only the response changes: the stored file keeps its bytes, which the readers of the fold read
(`explainer_fold.markdown_of`, `lem task explainer --read`, "Check your read" and "what changed
since you saw it"). A page with no fold, or a fold with no text field, is served as stored.
"""

from lem.model.task import explainer_fold, explainer_look

START = explainer_fold.START.encode()
END = explainer_fold.END.encode()
OPEN = explainer_fold.OPEN.encode()
BLOCK = explainer_look.BLOCK.encode()
BLOCK_START = explainer_look.START.encode()
LINE_END = b"\n"


def served(body: bytes) -> bytes:
    """The explainer page `body` as the board serves it: with the look's block right after the
    fold's end marker when its fold has a text field and no block follows it, else as stored."""
    start = body.find(START)
    if start < 0:
        return body
    end = body.find(END, start)
    if end < 0 or body.find(OPEN, start, end) < 0:
        return body
    at = end + len(END)
    rest = body[at:].removeprefix(LINE_END)
    if rest.startswith(BLOCK_START):
        return body
    return b"".join((body[:at], LINE_END, BLOCK, rest))
