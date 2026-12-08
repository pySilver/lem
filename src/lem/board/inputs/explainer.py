"""A task's explainer pages on the board (task 6 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): a row of the list Explainers on its
Overview, and the view that shows one page over the whole board, at the address the questions and
the Inbox messages link to (`model/task/explainer_address.py`)."""

from lem.board.inputs.parts import Input, When
from lem.board.inputs.text import Href, Plain


class Explainer(Input, frozen=True, kw_only=True):
    """A row of the list: the page's title, what it is for (`interview`, `criteria`,
    `question`, `safety stop`, `plan`, `merge`), the address of its view over the board, and
    when its file changed."""

    title: Plain
    kind: Plain
    href: Href
    at: When


class ExplainerView(Input, frozen=True, kw_only=True):
    """The view of one page over the whole board: its title and what it is for, the task's
    title, the page's absolute path on the machine that serves it, the address of the page in
    its sandboxed frame, the way back to the task's panel, and the board's assets."""

    title: Plain
    kind: Plain
    task: Plain
    path: Plain
    frame: Href
    back: Href
    assets: Href
