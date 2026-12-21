"""The Inbox of the Plannotator port, through Plannotator's own program: `plannotator inbox status
--json` and `plannotator inbox call ACTION -`, in the main checkout, each filed under the
checkout's project.

`inbox call` starts an Inbox that the owner turned on and then stopped (Plannotator's
`apps/hook/server/index.ts`, each branch's `ensureRunning`), and `inbox status` is the one that
starts nothing (`statusCommand`). So each call of `inbox call` reads the status first, and with
no Inbox that runs it is a refusal that names the Inbox, never an empty receipt, and no call of
Lem starts an Inbox the owner stopped. `inbox status --json` exits 0, 1 or 2 with its report,
and each is a status, not a failure. The list of the project's threads is a call that names no
caller, so that it holds this project's threads and no other's (`CALLER`).
"""

from dataclasses import replace
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.plannotator_run import PROGRAM, PlannotatorRun, decoded, refused
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.ports.plannotator_inbox import InboxStatus, Message, Sent
from lem.ports.plannotator_list import ThreadList, ThreadRow, list_call
from lem.ports.plannotator_threads import Thread, ThreadRead

if TYPE_CHECKING:
    from collections.abc import Mapping

STATUS = ("inbox", "status", "--json")
# The variables by which `plannotator inbox call` names its caller's session, and the folder of
# that session's project (Plannotator 0.29.23, `SESSION_VARIABLES`, `INBOX_DSH_ROOT_SESSION_ENV`
# and `INBOX_SESSION_PROJECT_ENV`, read in its program on 2026-12-07). With none of them, the
# call is "nobody in particular" (`plannotator inbox --help`), and read_thread with no id lists
# the project's threads alone: with a caller, it adds every thread of any project the owner
# tagged that session in, or sent to it, and marks only the tagged ones (`tagged_you`), a thread
# of this project too.
CALLER = frozenset(
    (
        "PLANNOTATOR_SESSION_TAG",
        "PLANNOTATOR_SESSION_PROJECT",
        "PLANNOTATOR_VIBE_SESSION",
        "T3CODE_THREAD_ID",
        "PI_SESSION_ID",
        "CODEX_THREAD_ID",
        "QWEN_CODE_SESSION_ID",
        "DSH_SESSION_ID",
        "DSH_PLANNOTATOR_SESSION_ID",
    )
)
# The variable that names a caller's session as `HOST:ID`, and the host of Claude Code in it.
TAG = "PLANNOTATOR_SESSION_TAG"
CLAUDE_CODE = "claude-code"
# The variables by which the program names a host with no session (Plannotator 0.29.47,
# `SESSIONLESS_HOSTS`, read in its program on 2026-12-20): beside a tag of another host, it
# refuses the call as `session_ambiguous`.
HOSTS = frozenset(
    (
        "CLAUDECODE",
        "OMPCODE",
        "QWEN_CODE",
        "OPENCODE",
        "VIBE_SESSION",
        "VIBE_CLI",
        "GEMINI_CLI",
        "COPILOT_CLI",
        "CURSOR_AGENT",
        "DSH_SHELL",
    )
)
# The environment of a call of the program, by each variable's name.
type Variables = dict[str, str]
# The exit statuses of `inbox status --json` that carry its report.
REPORTS = frozenset((0, 1, 2))
OPEN_INBOX = "plannotator inbox --open"
CALL = "plannotator inbox call"


class InboxCalls(PlannotatorRun):
    """The Inbox's status, a message, a thread, and the list of the project's threads."""

    def status(self) -> InboxStatus:
        """Whether the Inbox runs, with no command that can start it."""
        ran = self.ran(*STATUS)
        asked = " ".join((PROGRAM, *STATUS))
        if ran.returncode not in REPORTS:
            raise Unanswered(PROGRAM, f"{asked} exited {ran.returncode}: {ran.stderr}")
        return decoded(ran.stdout, InboxStatus, asked)

    def running(self) -> InboxStatus:
        """The status of an Inbox that runs; refused when it does not."""
        found = self.status()
        if not found.running:
            raise Refusal(
                "plannotator-no-inbox",
                f"the Plannotator Inbox does not run (its state is {found.state}), and Lem "
                "starts no Inbox the owner stopped",
                f"the owner starts it with {OPEN_INBOX}, then run this again",
            )
        return found

    def send(self, message: Message) -> Sent:
        """A message to a task's thread, filed under the checkout's project."""
        given = {**msgspec.to_builtins(message), "project_path": str(self.checkout)}
        return decoded(self.called("send_message", given), Sent, f"{CALL} send_message")

    def thread(self, thread_id: str) -> Thread:
        """The thread `thread_id` with every message: `format: "full"`, since with no format
        the Inbox gives only the newest messages in full and the older ones as lines."""
        said = self.called("read_thread", {"thread_id": thread_id, "format": "full"})
        return decoded(said, ThreadRead, f"{CALL} read_thread").thread

    def listed(self, limit: int) -> tuple[ThreadRow, ...]:
        """The checkout project's threads of any session, archived ones too, newest activity
        first, up to `limit`; a call that names no caller (`callerless`), so that no thread of
        another project comes with them."""
        alone = replace(self, environ=callerless(self.environ))
        said = alone.called("read_thread", list_call(limit, str(self.checkout)))
        return decoded(said, ThreadList, f"{CALL} read_thread").threads

    def called(self, action: str, given: dict[str, object]) -> str:
        """`plannotator inbox call ACTION -` with `given` as its JSON, once the Inbox runs."""
        return self.said(
            "inbox", "call", action, "-", given=msgspec.json.encode(given).decode()
        )

    def said(self, *args: str, given: str = "") -> str:
        """The output of `plannotator ARGS` once the Inbox runs; a failure is Plannotator's
        refusal, or `Unanswered`."""
        self.running()
        ran = self.ran(*args, given=given)
        if ran.returncode:
            raise refused(ran, " ".join((PROGRAM, *args)))
        return ran.stdout


def callerless(environ: Mapping[str, str]) -> dict[str, str]:
    """`environ` with no variable that names a caller of `plannotator inbox call` (`CALLER`)."""
    return {name: word for name, word in environ.items() if name not in CALLER}


def calling_as(environ: Mapping[str, str], session: str | None) -> Variables:
    """`environ` whose caller of `plannotator inbox call` is the session `session`, named as
    `identity.named` names it (`ID` of Claude Code, `codex:ID`), by its tag alone (`TAG`), with
    no variable of a host with no session (`HOSTS`); with None, nobody (`callerless`)."""
    alone = callerless(environ)
    if session is None:
        return alone
    tag = session if ":" in session else f"{CLAUDE_CODE}:{session}"
    kept = {name: word for name, word in alone.items() if name not in HOSTS}
    return {**kept, TAG: tag}
