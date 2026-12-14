"""The `Forge` port: the pull requests of the repository on GitHub (the design's part 4).

`merge` pins only the head: a retarget after the read is a race no client can close, so the
caller checks the destination `pull` reports after every merge (`landing.md` H 2). An update with
no title changes the body alone, so that a title the owner gave on the forge stays, and gives
the pull request as the forge holds it after the edit. A create or an update gives the pull
request each label of `labels`, which the forge makes on the repository first, its color and
description set again, and an update removes no label. `at_call` runs once, after every read the
merge needs and right before the request that merges, so that what it records (the count of the
merge line) stands for a request that went. A ref is deleted by its full name, only
at the commit named. A comment of a pull request's conversation goes with one picture attached,
and is listed with its author, its text edited and deleted by its id, beside the login of the
account the forge runs as: the picture of the pull request's explainer page
(`app/landing/propose_picture.py`). An edit sets the comment's whole text, which holds the
uploaded picture too, so its caller gives back the picture's part as it read it. The one comment
of text only is the one a close posts (`ForgeEnds`).
"""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.landing.autonomous import Label
    from lem.ports.forge_comment import Comment
    from lem.ports.forge_facts import (
        MergeMethod,
        MergeOutcome,
        MergeText,
        Pull,
        Repo,
    )
    from lem.records.base import Sha


class ForgeEnds(Protocol):
    """The end of a pull request with no merge, which a start again takes (`lem task again`):
    its removal from the merge queue (`unqueue`: its auto-merge turned off and its entry in
    the merge queue removed, each only where the forge shows it), which its caller reads back
    through `pull`, since a close alone is not documented to take a request out of the queue;
    and its close with a comment of text only, which names where the work goes on, the comment
    first; with no comment (None) the close posts none, for a run again whose comment a cut run
    posted already. The close of a request that is not open is `Unanswered`, with no comment
    posted."""

    def unqueue(self, number: int) -> None: ...
    def close_pull(self, number: int, comment: str | None) -> None: ...


class ForgePulls(ForgeEnds, Protocol):
    """The pull requests, and the merge; and their end with no merge (`ForgeEnds`)."""

    def repo(self) -> Repo: ...
    def find_pulls(self, head: str, base: str | None) -> tuple[Pull, ...]: ...
    def open_pull(
        self,
        head: str,
        base: str,
        title: str,
        body: str,
        *,
        labels: tuple[Label, ...] = (),
    ) -> Pull: ...
    def update_pull(
        self,
        number: int,
        title: str | None,
        body: str,
        *,
        labels: tuple[Label, ...] = (),
    ) -> Pull: ...
    def pull(self, number: int) -> Pull: ...
    def merge(
        self,
        number: int,
        expected_head: Sha,
        method: MergeMethod,
        text: MergeText,
        *,
        at_call: Callable[[], None],
    ) -> MergeOutcome: ...


class ForgeRefs(Protocol):
    """The forge beside a pull request's own fields: the delete of a task branch's copy, with a
    lease; every open pull request whose base is a branch, each one or a fault, never a page of
    them; and the comments of a pull request's conversation: each one, in the order the forge
    gives them, a new one with its text and one picture whose alternative text is `alt`, the
    edit of one's whole text by its id, which posts no new comment, the delete of one by its
    id, and the login of the account the forge runs as (`signed_in`), the author of each
    comment Lem posts."""

    def delete_ref(self, name: str, expect: Sha) -> bool: ...
    def pulls_into(self, branch: str) -> tuple[Pull, ...]: ...
    def comments(self, number: int) -> tuple[Comment, ...]: ...
    def comment(self, number: int, body: str, picture: Path, alt: str) -> None: ...
    def edit_comment(self, comment_id: int, body: str) -> None: ...
    def delete_comment(self, comment_id: int) -> None: ...
    def signed_in(self) -> str: ...


class Forge(ForgePulls, ForgeRefs, Protocol):
    """The whole port."""
