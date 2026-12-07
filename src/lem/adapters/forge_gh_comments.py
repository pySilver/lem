"""The comments of a pull request's conversation through `gh` (`ForgeComments`): the list, read
whole through `gh api` page by page, a new comment with one picture attached, and the delete of one
by its id.

A pull request's conversation is its issue's comments on GitHub's REST API
(`repos/OWNER/NAME/issues/N/comments`). The text goes to `gh pr comment` on its standard input,
and the picture by `--attach "PATH#ALT"`, which uploads it and appends it to the comment's end
(gh 2.101.0, `gh pr comment --help`, read 2026-12-07). A delete names the comment's id, never
`--delete-last`, which takes the last comment of the account, whoever's work it was.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters.forge_gh_shell import PR, Gh
from lem.ports.forge_comment import Comment

if TYPE_CHECKING:
    from pathlib import Path


class GhComment(msgspec.Struct, frozen=True):
    """A comment as GitHub's REST API gives it, of which Lem reads its id and its text."""

    id: int
    body: str | None = None


class Comments(Gh):
    """The comments of a pull request's conversation."""

    def comments(self, number: int) -> tuple[Comment, ...]:
        path = f"repos/{self.named()}/issues/{number}/comments"
        said = self.said("api", path, "--paginate", "--slurp")
        pages = msgspec.json.decode(said, type=list[list[GhComment]])
        return tuple(
            Comment(id=found.id, body=found.body or "")
            for page in pages
            for found in page
        )

    def comment(self, number: int, body: str, picture: Path, alt: str) -> None:
        attached = f"{picture}#{alt}"
        words = ("--body-file", "-", "--attach", attached)
        self.said(PR, "comment", str(number), *words, given=body)

    def delete_comment(self, comment_id: int) -> None:
        path = f"repos/{self.named()}/issues/comments/{comment_id}"
        self.said("api", "--method", "DELETE", path)
