"""A project's default Claude workers keep their instructions, model and effort.

`lem seat run` starts a default Claude worker itself only for a Codex lead, on the default seat
with the model and the effort the project's file names, and refuses a file with a field it
cannot apply (`selection`); a Codex lead's `lem seat show` gives that same seat. A Claude Code
lead's `lem seat show` names the model and the effort of the agent file its Agent tool starts
for a default worker (`definition`, `named`), and refuses nothing there, since that tool takes
every field of the file.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import frontmatter
from msgspec.structs import replace

from lem.adapters.claude_checkouts import roots
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.settings.places import DEFAULT

if TYPE_CHECKING:
    from lem.ports.harness import Seat


PROJECT = Path(".claude/agents")
WORKERS = frozenset(("builder", "tester", "writer"))


def own(tree: Path, role: str, agent: str | None, source: str) -> Path | None:
    """An explicit seat takes precedence. The default uses the same local agent Claude discovers."""
    if role not in WORKERS or agent != "claude" or source != DEFAULT:
        return None
    filename = f"lem-{role}.md"
    candidates = (folder / PROJECT / filename for folder in roots(tree))
    return next((path for path in candidates if path.is_file()), None)


def selection(path: Path | None, seat: Seat) -> Seat:
    """Apply the two model options a local builder definition supplies."""
    if path is None:
        return seat
    post = frontmatter.loads(path.read_text(encoding="utf-8"))
    unsupported = set(post.metadata).difference(
        {"name", "description", "model", "effort"}
    )
    if unsupported:
        names = ", ".join(sorted(unsupported))
        raise Refusal(
            "builder-definition",
            f"the project agent {path.stem} uses unsupported fields: {names}",
            f"the owner checks the agent restrictions in {path} before this seat runs",
        )
    model = post.get("model", seat.model)
    effort = post.get("effort", seat.effort)
    if not (model is None or isinstance(model, str)) or not (
        effort is None or isinstance(effort, str)
    ):
        raise Refusal(
            "builder-definition",
            f"invalid model or effort in {path}",
            "the owner checks the agent definition",
        )
    return replace(seat, model=None if model == "inherit" else model, effort=effort)


def definition(tree: Path, role: str) -> Path:
    """The agent file Claude Code's Agent tool starts for a default worker of `role`: the
    project's own `.claude/agents/lem-ROLE.md`, else the plugin's `agents/lem-ROLE.md`."""
    found = own(tree, role, "claude", DEFAULT)
    return found or paths.root() / "agents" / f"lem-{role}.md"


def named(path: Path) -> tuple[str | None, str | None]:
    """The model and the effort the agent file names, each None where the file names none as
    text; every other field is the Agent tool's, and refused by none here."""
    metadata = frontmatter.loads(path.read_text(encoding="utf-8")).metadata
    model, effort = metadata.get("model"), metadata.get("effort")
    return (
        model if isinstance(model, str) else None,
        effort if isinstance(effort, str) else None,
    )
