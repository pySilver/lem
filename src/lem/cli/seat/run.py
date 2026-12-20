"""`lem seat run`: one seat's agent on a brief, in the task's worktree.

The seat is the one `lem seat show SLUG ROLE` prints; an investigator and a scout sit on the
builder's seat, since each is a builder. A builder, a tester, a writer and an investigator get
their standing rules before the brief (`agents/lem-ROLE.md`, the builder's for an investigator,
or the project's own `.claude/agents/lem-ROLE.md` while the seat is Lem's default) and write
within their reach in the task's worktree (`adapters/seat_profile.py`); a scout gets the
builder's rules and reads, in the main checkout, before the task has a worktree; a planner, a
reviewer and a merge agent only read, the merge agent with a shell for its read-only commands.
Each reader also reads the main checkout, which holds the task's folder, and Lem's root, which
holds its standing text, and writes neither (`seat_command.Access`). The agent runs once, with
no terminal, and its last text is the reply (`adapters/seat_process.py`), which goes into the
report file `--report` names, inside the task's folder, unless the agent wrote that file in its
run.
"""

import os
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Literal

import click
import msgspec

from lem.adapters import builder_definition, seat_process, seat_profile, seat_reply
from lem.adapters.seat_command import Access
from lem.app.sessions import here, seating, seats
from lem.cli import place
from lem.cli.words import choice
from lem.hooks import probe
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.ports.harness import Seat

type Role = Literal[
    "builder",
    "tester",
    "writer",
    "investigator",
    "scout",
    "planner",
    "reviewer",
    "merger",
]
# How a role's agent reaches the task (`shape_of`).
type Shape = Literal["worker", "reader", "shell"]


# The role that reads in the main checkout before the task's worktree is made.
SCOUT = "scout"
# The roles that write within their reach; a role whose seat is one of them takes that seat's
# standing rules before the brief.
WORKERS = frozenset(("builder", "tester", "writer", "investigator"))


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem seat run`."""

    slug: str
    role: Role
    brief: str
    report: str | None = None
    probe: str | None = None


def seat_role(role: Role) -> seating.Role:
    """The seat a role sits on: the builder's for an investigator and a scout, which are
    builders."""
    if role in {"investigator", "scout"}:
        return "builder"
    return role


def prompt_of(call: Call, task: Path, tree: Path, own: Path | None = None) -> str:
    """Only a brief belonging to the addressed task can go to the child: in its folder, or in
    its worktree; a scout's, which runs in the main checkout, in its folder only."""
    path = brief_file(call.brief)
    roots = (task,) if call.role == SCOUT else (task, tree)
    if not any(path.is_relative_to(root.resolve()) for root in roots):
        raise Refusal(
            "seat-brief",
            "the brief is outside the task",
            "put the owner's brief in the task folder or its worktree",
        )
    body = path.read_text(encoding="utf-8")
    if seat_role(call.role) in WORKERS:
        name = f"lem-{seat_role(call.role)}.md"
        rules = own or paths.root() / "agents" / name
        body = f"{rules.read_text(encoding='utf-8')}\n\n{body}"
    return body


def brief_file(brief: str) -> Path:
    """The brief's file, resolved; refused when it is no file."""
    path = Path(brief).resolve()
    if not path.is_file():
        raise Refusal(
            "seat-brief",
            f"the brief {brief} is no file",
            "write the brief in the task folder and name its path",
        )
    return path


def report_file(report: str | None, task: Path) -> Path | None:
    """The report file, resolved; refused outside the task's folder."""
    if report is None:
        return None
    path = Path(report).resolve()
    if not path.is_relative_to(task.resolve()):
        raise Refusal(
            "seat-report",
            f"the report {report} is outside the task's folder",
            "name a report file in the task's folder, as lem task dir SLUG prints it",
        )
    return path


def where_of(bound: here.Here, call: Call) -> Path:
    """The folder the agent runs in: the task's worktree, or the main checkout for a scout,
    which reads before the worktree is made."""
    if call.role == SCOUT:
        return bound.where.checkout
    tree = bound.worktree(call.slug)
    if tree is None:
        raise Refusal(
            "seat-worktree",
            "the task has no worktree",
            "open the task's worktree before its seat",
        )
    return tree


def shape_of(role: Role) -> Shape:
    """How a role's agent reaches the task: a worker writes within its reach, a merge agent
    reads with a shell, and every other role reads."""
    if role == "merger":
        return "shell"
    return "worker" if role in WORKERS else "reader"


def probe_of(call: Call, tree: Path) -> str | None:
    """Only a tester may take one probe of its task, prepared by the lead."""
    if call.probe is None:
        return None
    folder = probe.detached(str(tree), call.probe)
    if call.role != "tester" or folder is None:
        raise Refusal(
            "seat-probe",
            f"only the tester can use a detached probe of {call.slug}",
            f"give the tester the name from lem probe add {call.slug}",
        )
    return folder


def access_of(call: Call, tree: Path, task: Path) -> Access:
    """A worker's reach in the task's worktree, with the folders of its branch's ref made. A
    reader's read of the main checkout and of Lem's root (`read_of`); for a merge agent, a shell
    in the worktree too, which it reads and does not write, nor the worktree's git folders nor
    the folders it reads."""
    folder = probe_of(call, tree)
    shape = shape_of(call.role)
    if shape == "shell":
        return Access(
            read=read_of(task),
            shell=str(tree.resolve()),
            git=seat_profile.git_folders(tree, os.environ),
        )
    if shape == "reader":
        return Access(read=read_of(task))
    reach = seat_profile.reach_of(tree, task, os.environ)
    worker = msgspec.structs.replace(reach, probe=folder)
    return Access(reach=seat_profile.prepared(worker))


def read_of(task: Path) -> tuple[str, str]:
    """What a reader's brief names outside its working directory: the main checkout, which
    holds the task's folder (`CHECKOUT/.lem/state/tasks/SLUG`, `places.task_folder`), the
    project's own agent files and the shared experts' folder; and Lem's root, which holds the
    reader's standing text and the files it names, by the name of Homebrew's `opt` link where
    one holds it (`paths.lasting`), as a brief names it."""
    folder = task.resolve()
    checkout = folder.parents[len(places.STATE.parts) + 1]
    return str(checkout), str(paths.lasting(paths.root()))


type State = tuple[int, int, bytes] | None


def state_of(report: Path | None) -> State:
    """The report file's time, size and words, or None when there is none: what tells a report
    the agent wrote in its run from one that a run before left."""
    if report is None or not report.is_file():
        return None
    found = report.stat()
    return found.st_mtime_ns, found.st_size, report.read_bytes()


def reported(
    report: Path | None, start: Callable[[], seat_reply.Reply]
) -> seat_reply.Reply:
    """Run the agent with `start`, and write its reply into the report file unless the agent
    wrote that file in this run: the restart of a refused reply on the same report records the
    fresh reply, not the one before."""
    before = state_of(report)
    reply = start()
    after = state_of(report)
    written = after is not None and after != before and after[1] > 0
    if report is not None and not written:
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(reply.text, encoding="utf-8")
    return reply


def seat_of(bound: here.Here, call: Call, tree: Path) -> tuple[Seat, Path | None]:
    """The seat the role sits on, and the project's own agent file of a default Claude worker,
    whose model and effort that seat takes."""
    role = seat_role(call.role)
    configured = seats.shown(bound, call.slug, role)
    own = builder_definition.own(tree, role, configured.agent, configured.source)
    return builder_definition.selection(own, configured.selected()), own


def run(call: Call) -> seat_reply.Reply:
    """A reviewer, a merger and a scout read. A worker writes within its reach."""
    bound = here.local(place.folder())
    task = bound.folder(call.slug)
    report_file(call.report, task)
    tree = where_of(bound, call)
    seat, own = seat_of(bound, call, tree)
    return reported(
        report_file(call.report, task),
        partial(
            seat_process.run,
            seat,
            tree,
            prompt_of(call, task, tree, own),
            access=access_of(call, tree, task),
            slug=call.slug,
        ),
    )


COMMAND = click.Command(
    "run",
    params=[
        click.Argument(["slug"]),
        click.Argument(["role"], type=choice(Role)),
        click.Option(["--brief"], required=True),
        click.Option(["--report"]),
        click.Option(["--probe"], help="Let the tester edit this task's named probe."),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Run the configured seat in the task's worktree; the reply goes into the report file "
        "unless the agent wrote it in its run."
    ),
)
