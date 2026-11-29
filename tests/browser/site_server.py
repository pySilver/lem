"""The built public site on a loopback server, as GitHub Pages serves it, for the site's tests.

The server writes no line for a request, so a failing test shows its own output and not a line
for each file a page loaded.
"""

from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# The connections that may wait for the server. With the five of Python's default, a page that
# asks for its files at once had some of them dropped (the bundle that wraps each table, the night
# mark), and the settings page's table ran past the edge of a phone (2026-11-27).
WAITING = 128


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args: object, **details: object) -> None:
        """The site's tests write no access log."""


class Server(ThreadingHTTPServer):
    request_queue_size = WAITING


@contextmanager
def served(root: Path) -> Iterator[str]:
    """The address of `root` on a loopback port, until the block ends."""
    server = Server(("127.0.0.1", 0), partial(Quiet, directory=str(root)))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/"
    finally:
        server.shutdown()
        server.server_close()
