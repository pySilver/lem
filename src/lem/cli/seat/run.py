"""`lem seat run`: one seat's agent on a brief, in the task's worktree.

    lem seat run SLUG ROLE --brief FILE

The seat is the one `lem seat show SLUG ROLE` prints. A builder, a tester and a writer get their
role's standing rules before the brief (`agents/lem-ROLE.md`, or the project's own
`.claude/agents/lem-ROLE.md` while the seat is Lem's default) and may write in the worktree; a
planner, a reviewer and a merge agent only read. The agent runs once, with no terminal, and its
last text is the reply (`adapters/seat_process.py`).
"""

from pathlib import Path
from typing import Literal

import click
import msgspec

from lem.adapters import builder_definition, seat_process, seat_reply
from lem.adapters.seat_command import Access
from lem.app.sessions import here, seats
from lem.cli import place
from lem.cli.words import choice
from lem.kernel import paths
from lem.kernel.errors import Refusal

type Role = Literal["builder", "tester", "writer", "planner", "reviewer", "merger"]


WORKERS = frozenset(("builder", "tester", "writer"))


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem seat run`."""

    slug: str
    role: Role
    brief: str


def prompt_of(call: Call, task: Path, tree: Path, own: Path | None = None) -> str:
    """Only a brief belonging to the addressed task can go to the child."""
    path = brief_file(call.brief)
    if not path.is_relative_to(task.resolve()) and not path.is_relative_to(
        tree.resolve()
    ):
        raise Refusal(
            "seat-brief",
            "the brief is outside the task",
            "put the owner's brief in the task folder or its worktree",
        )
    body = path.read_text(encoding="utf-8")
    if call.role in WORKERS:
        rules = own or paths.root() / "agents" / f"lem-{call.role}.md"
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


def run(call: Call) -> seat_reply.Reply:
    """A reviewer and a merger read. A builder can change its task's worktree."""
    bound = here.local(place.folder())
    configured = seats.shown(bound, call.slug, call.role)
    tree = bound.worktree(call.slug)
    if tree is None:
        raise Refusal(
            "seat-worktree",
            "the task has no worktree",
            "open the task's worktree before its seat",
        )
    own = builder_definition.own(tree, call.role, configured.agent, configured.source)
    seat = builder_definition.selection(own, configured.selected())
    return seat_process.run(
        seat,
        tree,
        prompt_of(call, bound.folder(call.slug), tree, own),
        access=Access(write=call.role in WORKERS),
    )


COMMAND = click.Command(
    "run",
    params=[
        click.Argument(["slug"]),
        click.Argument(["role"], type=choice(Role)),
        click.Option(["--brief"], required=True),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Run the configured seat in the task's worktree.",
)
