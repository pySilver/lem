"""The Inbox: whether it runs (`plannotator inbox status --json`), its switches
(`plannotator inbox capability`), and a message to a task's thread with its receipt
(`plannotator inbox call send_message`).

`inbox status --json` prints every key, `null` where it has no value, and exits 0 when the Inbox
runs, 1 when it is stopped or never started, and 2 when it does not answer (Plannotator's
`apps/hook/server/inbox-command.ts`, `statusCommand`). A message's receipt is the structured
result of `send_message` (`packages/server/inbox-mcp.ts`).
"""

from lem.records.base import Frozen


class InboxStatus(Frozen, frozen=True, kw_only=True):
    """Whether the Inbox runs: its state (`running`, `stopped`, `never_started`,
    `not_answering`), its address, its address on the owner's tailnet (`tailnet_url`, which
    only an Inbox that runs and is published over the tailnet has) and its version, each `None`
    when it has none."""

    state: str
    running: bool
    url: str | None
    tailnet_url: str | None
    version: str | None


class Switch(Frozen, frozen=True, kw_only=True):
    """One capability of the Inbox, on or off."""

    on: bool


class Switches(Frozen, frozen=True, kw_only=True):
    """The capabilities Lem reads: the Board."""

    board: Switch


class Capabilities(Frozen, frozen=True, kw_only=True):
    """What `plannotator inbox capability` prints: a line for a person, and the switches."""

    text: str
    capabilities: Switches


class Message(Frozen, frozen=True, kw_only=True):
    """A message to a task's thread. `thread` is the thread's name, never a message id, and
    every message carries it; a reply also names the message it answers in `reply_to`. The key
    makes a second send of the same message change nothing: the Inbox returns the first one
    (`plannotator inbox --help`, `idempotency_key`). `supersedes` withdraws earlier questions
    of the thread, each `MESSAGE` or `MESSAGE/KEY`; `attachments` are files shown beside the
    message, each by its absolute path."""

    thread: str
    body: str
    subject: str | None = None
    reply_to: str | None = None
    supersedes: tuple[str, ...] = ()
    attachments: tuple[str, ...] = ()
    idempotency_key: str | None = None


class Asked(Frozen, frozen=True, kw_only=True):
    """One question block of a message as the Inbox took it: its key in the message, and its
    prompt."""

    key: str
    prompt: str


class Sent(Frozen, frozen=True, kw_only=True):
    """A message's receipt: its id, its thread's id, whether it started the thread, the
    thread's address in the Inbox, each question block of the message in its order, and
    whether the Inbox returned a message it took before with the same idempotency key
    (`replayed`)."""

    message_id: str
    thread_id: str
    new_thread: bool
    url: str
    questions: tuple[Asked, ...]
    replayed: bool
