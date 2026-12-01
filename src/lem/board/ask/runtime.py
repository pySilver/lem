"""A saved card's page as the board serves it: with the question runtime of this Lem in place of
the one the page was saved with.

A session of the release before saved its cards with a runtime whose Submit posts the answer to
the board; the board's policy now refuses that request, so such a card showed a failed answer.
After the digest check of the saved page (`saved.html`), the board puts the current `ask.js`,
which on the board takes no answer, in the place of the page's last script, and its hash in the
place of the old one's among the page's trusted hashes (`scripts.marker`), so that the content
policy lets it run. Only a page whose last script is a runtime of a release before (RUNTIMES, by
its hash) and that trusts it is changed: a page that `lem ask` built with this runtime, or with
any other last script, is served as it is.
"""

from lem.app.asking.scripts import hashed
from lem.kernel import paths

RUNTIME = "skills/lem-ask/runtime/ask.js"
# The hash of each runtime of a release before whose Submit posts to the board: `ask.js` of
# Lem 0.4.5 and of 0.4.6, the same bytes (read from the tags on 2026-12-01). A page whose last
# script is another one is served as it is.
RUNTIMES = frozenset(("'sha256-kinkGBc02Pn9Jb/MTWlzPlA35tLJKZ0TvfHeSrza2FA='",))
OPEN = b"<script>"
TAIL = b"</script></body></html>"


def served(body: bytes) -> bytes:
    """The saved page `body` of a card, with this Lem's runtime in the place of its own."""
    start = runtime_start(body)
    if start is None:
        return body
    runtime = (paths.root() / RUNTIME).read_bytes()
    saved = body[start : -len(TAIL)]
    head = swapped(body[:start], saved, runtime)
    return body if head is None else b"".join((head, runtime, TAIL))


def runtime_start(body: bytes) -> int | None:
    """Where the text of the page's last script starts, when the page ends with it."""
    if not body.endswith(TAIL):
        return None
    start = body.rfind(OPEN, 0, len(body) - len(TAIL))
    return None if start < 0 else start + len(OPEN)


def swapped(head: bytes, saved: bytes, runtime: bytes) -> bytes | None:
    """The page's `head` up to its last script `saved`, with the hash of `runtime` in the place
    of the hash of `saved`; None when `saved` is no runtime of a release before, or the page
    does not trust it."""
    known = hashed(saved)
    old = known.encode("ascii")
    if known not in RUNTIMES or old not in head:
        return None
    return head.replace(old, hashed(runtime).encode("ascii"), 1)
