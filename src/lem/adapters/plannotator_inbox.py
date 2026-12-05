"""The Inbox of the Plannotator port, through Plannotator's own program (the plan's decision 1):
`plannotator inbox status --json` and `plannotator inbox call ACTION -`, in the main checkout,
each filed under the checkout's project.

`inbox call` starts an Inbox that the owner turned on and then stopped (Plannotator's
`apps/hook/server/index.ts`, each branch's `ensureRunning`), and `inbox status` is the one that
starts nothing (`statusCommand`). So each call of `inbox call` reads the status first, and with
no Inbox that runs it is a refusal that names the Inbox, never an empty receipt, and no call of
Lem starts an Inbox the owner stopped. `inbox status --json` exits 0, 1 or 2 with its report, and
each is a status, not a failure.
"""

import msgspec

from lem.adapters.plannotator_run import PROGRAM, PlannotatorRun, decoded, refused
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.ports.plannotator_inbox import InboxStatus, Message, Sent
from lem.ports.plannotator_list import ThreadList, ThreadRow, list_call
from lem.ports.plannotator_threads import Thread, ThreadRead

STATUS = ("inbox", "status", "--json")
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
        first, up to `limit`."""
        said = self.called("read_thread", list_call(limit, str(self.checkout)))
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
