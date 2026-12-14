"""Lem's releases as GitHub's API lists them, over `httpx`, with no key: the board's look of the
hour (`board/release_look.py`) and the start of `lem update` ask it.

The list gives 100 releases a page, newest first; the ask follows the `next` link of each page's
`Link` header until a page holds a release at or below the oldest install of this Mac, or no
`next` is left, and its pages together are one look. An hourly look is far under the 60 requests
an hour that GitHub allows a client with no key. Of the list, only a published release that is
no draft and no pre-release, whose tag is `v` and a number (`v0.4.33`), is kept. A request that
fails, times out, gets a status that is no success or a body that does not read is `Unanswered`.
"""

import re
from types import MappingProxyType
from typing import TYPE_CHECKING

import httpx
import msgspec

from lem.kernel.release import numbers
from lem.model.update.news import Release

if TYPE_CHECKING:
    from collections.abc import Iterable

URL = "https://api.github.com/repos/pySilver/lem/releases?per_page=100"
# The seconds one request may take before the look is "no answer". A guess: a page of 100
# releases is a few hundred kilobytes, and the look runs off the event loop.
SECONDS = 10.0
HEADERS = MappingProxyType(
    {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "lem",
    }
)
TAG = re.compile(r"v\d+(?:\.\d+)*")


class Listed(msgspec.Struct, kw_only=True):
    """One release as GitHub's list gives it, with the keys the look reads."""

    tag_name: str
    name: str | None = None
    body: str | None = None
    draft: bool = False
    prerelease: bool = False

    @property
    def number(self) -> str:
        """Its tag with no `v`: `0.4.33`."""
        return self.tag_name.removeprefix("v")

    @property
    def tagged(self) -> bool:
        """Whether its tag is `v` and a number, as a release of Lem's is."""
        return TAG.fullmatch(self.tag_name) is not None


# The releases of one page of the list, and the address of the next page, if any.
type Page = tuple[tuple[Listed, ...], str | None]


class Unanswered(Exception):
    """GitHub gave no answer that reads; its words say why."""


def kept(page: Iterable[Listed]) -> tuple[Release, ...]:
    """The published releases of a page, no draft and no pre-release, with a tag of a number;
    a release with no title takes `Lem NUMBER`."""
    return tuple(
        Release(
            tag=one.tag_name,
            title=one.name or f"Lem {one.number}",
            body=one.body or "",
        )
        for one in page
        if one.tagged and not one.draft and not one.prerelease
    )


def reaches(page: Iterable[Listed], floor: tuple[int, ...]) -> bool:
    """Whether the page holds a release at or below the release `floor`."""
    return any(numbers(one.number) <= floor for one in page if one.tagged)


def page_of(client: httpx.Client, url: str) -> Page:
    """The releases of the page at `url` and the address of the next page, if any."""
    try:
        answer = client.get(url)
    except httpx.HTTPError as error:
        raise Unanswered(
            f"GitHub's list of releases did not answer: {error}"
        ) from error
    if not answer.is_success:
        raise Unanswered(
            f"GitHub's list of releases answered HTTP {answer.status_code}"
        )
    try:
        page = msgspec.json.decode(answer.content, type=tuple[Listed, ...])
    except msgspec.DecodeError as error:
        raise Unanswered(f"GitHub's list of releases does not read: {error}") from error
    following = answer.links.get("next", {}).get("url")
    return page, following


def listed(
    oldest: str, transport: httpx.BaseTransport | None = None
) -> tuple[Release, ...]:
    """Lem's published releases, newest first as GitHub lists them, down to the page that
    reaches the release `oldest`; `Unanswered` when a page does not come."""
    floor = numbers(oldest)
    found: list[Release] = []
    with httpx.Client(
        headers=dict(HEADERS),
        timeout=SECONDS,
        transport=transport,
        follow_redirects=True,
    ) as client:
        url: str | None = URL
        while url is not None:
            page, url = page_of(client, url)
            found.extend(kept(page))
            if reaches(page, floor):
                break
    return tuple(found)
