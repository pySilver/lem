"""A task's explainer pages on the board (task 6 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): a row of the list Explainers on its
Overview, and the view that shows one page over the whole board, at the address the questions and
the Inbox messages link to (`model/task/explainer_address.py`). The Overview shows one current
page and folds the others (`docs/plans/2026-12-13-one-current-explainer-on-the-panel.md`)."""

from lem.board.inputs.parts import Input, When
from lem.board.inputs.text import Href, Plain


class Explainer(Input, frozen=True, kw_only=True):
    """A row of the list: the page's title, what it is for (`interview`, `criteria`,
    `changed criterion`, `question`, `safety stop`, `plan`, `merge`), the address of its view
    over the board, and when it was made, else when its file changed; on the Overview, for a
    merge page, its commit (the first 9 characters of its tip) and its round (`round 2`) when
    its record names one."""

    title: Plain
    kind: Plain
    href: Href
    at: When
    commit: Plain | None = None
    round: Plain | None = None


class Explainers(Input, frozen=True, kw_only=True):
    """The card Explainers on a task's Overview: the one page it shows, its label (`last
    proposal` while a new round runs with no page yet, else none), and every other page of the
    task, newest first, in a closed fold."""

    current: Explainer
    label: Plain | None = None
    earlier: tuple[Explainer, ...] = ()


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
