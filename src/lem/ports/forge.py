"""The `Forge` port: the pull requests of the repository on GitHub.

`merge` pins only the head: a retarget after the read is a race no client can close, so the
caller checks the destination `pull` reports after every merge. An update
with no title changes the body alone, so that a title the owner gave on the forge stays, and
gives the pull request as the forge holds it after the edit. A create or an update gives the
pull request each label of `labels`, which the forge makes on the repository first, its color
and description set again, and an update removes no label. `at_call` runs once, after every read
the merge needs and right before the request that merges, so that what it records (the count of
the merge line) stands for a request that went. A ref is deleted by its full name, only at the
commit named. Lem attaches the explainer picture to a comment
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
    """Before `lem task again` closes a pull request, `unqueue` turns off auto-merge and removes
    its queue entry where present. Read both back through `pull`, since close alone promises
    neither. Post where the work goes on before the close, or pass None if a cut run posted it.
    A request no longer open gives `Unanswered` without a comment.
    """

    def unqueue(self, number: int) -> None: ...
    def close_pull(self, number: int, comment: str | None) -> None: ...


class ForgeDrafts(Protocol):
    """Start a draft for the independent review and mark it ready after that review."""

    def draft_pull(self, head: str, base: str, title: str, body: str) -> Pull: ...
    def ready_pull(self, number: int) -> Pull: ...


class ForgePulls(ForgeEnds, ForgeDrafts, Protocol):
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
    """Delete a task branch with a lease. List every open pull request on a base or fault, never
    give just one page. List comments in forge order, post one with a picture and its `alt`
    text, and edit or delete by id. `signed_in` gives the author to look for.
    """

    def delete_ref(self, name: str, expect: Sha) -> bool: ...
    def pulls_into(self, branch: str) -> tuple[Pull, ...]: ...
    def comments(self, number: int) -> tuple[Comment, ...]: ...
    def comment(self, number: int, body: str, picture: Path, alt: str) -> None: ...
    def edit_comment(self, comment_id: int, body: str) -> None: ...
    def delete_comment(self, comment_id: int) -> None: ...
    def signed_in(self) -> str: ...


class Forge(ForgePulls, ForgeRefs, Protocol):
    """The whole port."""
