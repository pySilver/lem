"""The comments of a pull request's conversation through `gh` (the comment methods of
`ForgeRefs`): the list, read whole through `gh api` page by page with each comment's author, a new
comment with one picture attached, the edit of one's text and the delete of one by its id, and the
login of the account gh runs as (`gh api user`).

A pull request's conversation is its issue's comments on GitHub's REST API
(`repos/OWNER/NAME/issues/N/comments`). The text goes to `gh pr comment` on its standard input,
and the picture by `--attach "PATH#ALT"`, which uploads it and appends it to the comment's end
(gh 2.101.0, `gh pr comment --help`, read 2026-12-07). A delete names the comment's id, never
`--delete-last`, which takes the last comment of the account, whoever's work it was. An edit is
`gh api --method PATCH repos/OWNER/NAME/issues/comments/ID -F body=@-`, the whole text on its
standard input: `-F` reads a value that starts with `@` from the file it names, `-` for standard
input, as a string (`gh api --help`, gh 2.101.0, read 2026-12-12).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters.forge_gh_shell import PR, Gh, Login
from lem.ports.faults import Unanswered
from lem.ports.forge_comment import Comment

if TYPE_CHECKING:
    from pathlib import Path

API = "api"


class GhComment(msgspec.Struct, frozen=True):
    """A comment as GitHub's REST API gives it, of which Lem reads its id, its text and the
    login of its author."""

    id: int
    body: str | None = None
    user: Login | None = None


class Comments(Gh):
    """The comments of a pull request's conversation."""

    def comments(self, number: int) -> tuple[Comment, ...]:
        path = f"repos/{self.named()}/issues/{number}/comments"
        said = self.said(API, path, "--paginate", "--slurp")
        pages = msgspec.json.decode(said, type=list[list[GhComment]])
        return tuple(
            Comment(
                id=found.id,
                body=found.body or "",
                author=found.user.login if found.user else "",
            )
            for page in pages
            for found in page
        )

    def comment(self, number: int, body: str, picture: Path, alt: str) -> None:
        attached = f"{picture}#{alt}"
        words = ("--body-file", "-", "--attach", attached)
        self.said(PR, "comment", str(number), *words, given=body)

    def edit_comment(self, comment_id: int, body: str) -> None:
        path = f"repos/{self.named()}/issues/comments/{comment_id}"
        self.said(API, "--method", "PATCH", path, "-F", "body=@-", given=body)

    def delete_comment(self, comment_id: int) -> None:
        path = f"repos/{self.named()}/issues/comments/{comment_id}"
        self.said(API, "--method", "DELETE", path)

    def signed_in(self) -> str:
        login = self.said(API, "user", "--jq", ".login").strip()
        if not login:
            raise Unanswered("gh", "gh api user gave no login")
        return login
