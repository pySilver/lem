"""What the `Forge` port gives back of a pull request's conversation: one comment."""

from lem.records.base import Frozen


class Comment(Frozen, frozen=True, kw_only=True):
    """A comment of a pull request's conversation as the forge gives it: its id, by which it is
    deleted, its text as written, with any HTML comment in it, and the login of the account
    that wrote it (`author`), empty when the forge names none."""

    id: int
    body: str
    author: str
