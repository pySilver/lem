"""The address of a task's Inbox thread shown alone over the task's session, and what agterm
loads of it (`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`, task 2; criteria 2, 3
and 8).

The thread alone is the Inbox's own address with `?thread-tab=ID#thread=ID` (Plannotator's
`packages/inbox/threadTab.ts`, from its release 0.29.18; loaded alone in an agterm overlay on
0.29.27, `investigation.md` of the task, "Later facts"). agterm loads plain http only from a local
host: `localhost`, a `.local` host or an IP literal (agterm's reference, `session overlay open
--url`); any other http host fails on App Transport Security, as `plannotator.localhost` did on
2026-12-10. A page is pinned to its origin: a move to another path of the same origin (his click on
the Inbox link at its top left, which drops `thread-tab`) is no failure, and a move to another
origin is (question 9 of the plan talk).
"""

import ipaddress
from urllib.parse import quote, urlsplit, urlunsplit

# The words of a thread's address: the tab of the thread alone, and the thread it opens.
TAB = "thread-tab"
THREAD = "thread"
# The hosts agterm loads over plain http, beside an IP literal: `localhost` and `.local` hosts.
LOCAL = "localhost"
LOCAL_SUFFIX = ".local"
# The port of a scheme that names none.
PORTS = (("http", 80), ("https", 443))

type Origin = tuple[str, str, int | None]


def address_of(base: str, thread_id: str) -> str:
    """The thread `thread_id` alone, at the Inbox's address `base`."""
    parts = urlsplit(base)
    named = quote(thread_id, safe="")
    return urlunsplit(
        (
            parts.scheme,
            parts.netloc,
            parts.path or "/",
            f"{TAB}={named}",
            f"{THREAD}={named}",
        )
    )


def ip_literal(host: str) -> bool:
    """Whether `host` is an IP address."""
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def blocked(address: str) -> bool:
    """Whether agterm refuses to load `address`: plain http to a host that is not local."""
    parts = urlsplit(address)
    if parts.scheme != "http":
        return False
    host = (parts.hostname or "").lower()
    if host == LOCAL or host.endswith(LOCAL_SUFFIX):
        return False
    return not ip_literal(host)


def origin(address: str) -> Origin:
    """The scheme, host and port of `address`, its scheme's port when it names none."""
    parts = urlsplit(address)
    scheme = parts.scheme.lower()
    port = parts.port or dict(PORTS).get(scheme)
    return scheme, (parts.hostname or "").lower(), port


def elsewhere(opened: str, shown: str | None) -> str | None:
    """The origin the page shows now, when it is another than the one of the address it
    opened, as `SCHEME://HOST:PORT`; None on the same origin, or while it shows no web address
    (none yet, or `about:blank`)."""
    if not shown or urlsplit(shown).scheme not in dict(PORTS):
        return None
    if origin(shown) == origin(opened):
        return None
    scheme, host, port = origin(shown)
    return f"{scheme}://{host}:{port}"
