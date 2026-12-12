"""The rows of the agents and the terminal: agterm with its skill, and Claude Code with Lem's
builder, tester, writer and the persona of the panel.

A row that only a machine with its tool needs comes only with that tool: no agterm skill without
agterm, no agent of Lem's without Claude Code.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_installs, claude_launch
from lem.adapters.claude_checkouts import roots
from lem.cli.doctor import tool_words
from lem.cli.doctor.row import REQUIRED, Row
from lem.cli.doctor.skills import HOMES, SKILL
from lem.cli.doctor.tools import tool_row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

# Where a project keeps its own agents, which Claude Code takes before the plugin's.
OWN = Path(".claude") / "agents"
# Where Lem's plugin keeps its agents.
PLUGIN = Path("agents")


class Agent(msgspec.Struct, frozen=True, kw_only=True):
    """One of Lem's agents in Claude Code: its name, its role in a sentence, what Lem uses it
    for, and whether a project's own file of it takes the place of the plugin's.

    The persona agent is the plugin's alone: the panel calls it by `lem:lem-persona`, so a
    project's own file is never what the panel gets, and its row does not count one."""

    name: str
    role: str
    used_for: str
    project_may_own: bool = True

    @property
    def file_name(self) -> str:
        """The name of its file, in a project's own agents or in the plugin's."""
        return f"{self.name}.md"

    @property
    def fix(self) -> str:
        """What the owner does when Claude Code does not have it: the install, and the update
        of an old plugin in the scope it was installed in, since an update in one scope leaves an
        install in the other as it was."""
        own = (
            ""
            if self.project_may_own
            else f" A project's own .claude/agents/{self.file_name} does not count, since "
            f"Lem calls lem:{self.name} only."
        )
        return (
            f"Claude Code has no agent {self.name} and Lem starts no {self.role}; install Lem's "
            "plugin in this repository: `claude plugin marketplace add pySilver/lem --scope "
            "project`, then `claude plugin install lem@lem --scope project`; a plugin of a "
            "release with no such agent takes `claude plugin marketplace update lem`, then "
            "`claude plugin update lem@lem --scope project` for an install in this repository, "
            "or `claude plugin update lem@lem --scope user` for an install in every "
            f"repository.{own} A session that loaded the plugin by a flag (`claude --plugin-dir "
            f"DIR`) has the {self.role} as lem:{self.name} all the same: this check finds such "
            "a plugin only through CLAUDE_PLUGIN_ROOT, and this command did not get it"
        )


BUILDER = Agent(
    name="lem-builder",
    role="builder",
    used_for="the builder Lem starts for each task of a plan in Claude Code",
)
TESTER = Agent(
    name="lem-tester",
    role="tester",
    used_for=(
        "the tester Lem starts in Claude Code to write the tests of a plan's criteria on the "
        "standard track"
    ),
)
WRITER = Agent(
    name="lem-writer",
    role="writer",
    used_for=(
        "the writer Lem starts in Claude Code to bring the documents a plan reaches in line on "
        "the standard track"
    ),
)
PERSONA = Agent(
    name="lem-persona",
    role="persona of the panel",
    used_for=(
        "the agent the persona panel starts in Claude Code for each persona, with no "
        "instruction file and only the tool that reads a file"
    ),
    project_may_own=False,
)


def agterm_rows(look: Look) -> tuple[Row, ...]:
    """agterm, whether this is one of its sessions, and its skill."""
    session = bool(look.environ.get("AGTERM_SESSION_ID"))
    row = msgspec.structs.replace(tool_row(look, tool_words.AGTERM), in_session=session)
    if not row.found:
        return (row,)
    homes = [look.home / home / "agterm" for home in HOMES]
    held = [str(home) for home in homes if (home / SKILL).is_file()]
    skill = Row(
        name="agterm skill",
        need=REQUIRED,
        found=bool(held),
        detail=", ".join(held) or None,
        used_for="how an agent drives agterm: overlays, sessions, panes",
        without_it=(
            "an agent has agterm and does not know its commands; install it from agterm's "
            "Help menu"
        ),
    )
    return (row, skill)


def own_agent(agent: Agent, found: tuple[Path, ...]) -> str | None:
    """A project's own file of `agent`: this checkout's, or the main checkout's when git does
    not track it."""
    for root in found:
        if (root / OWN / agent.file_name).is_file():
            return str(root / OWN / agent.file_name)
    return None


def agent_at(look: Look, found: tuple[Path, ...], agent: Agent) -> str | None:
    """Where Claude Code finds `agent`: a project's own, the plugin installed for the user or
    this repository, or a plugin a flag loaded for this session, which is in no list and names
    its folder in CLAUDE_PLUGIN_ROOT. An install counts only when its folder holds the agent's
    file, since a release before the agent has the plugin's name and not the agent. A project's
    own file counts only for an agent a project may own."""
    own = own_agent(agent, found) if agent.project_may_own else None
    if own is not None:
        return own
    reached = claude_installs.reaching(claude_installs.installs(look.home), found)
    lems = [
        install.key
        for install in reached
        if install.name == "lem"
        and install.folder
        and (Path(install.folder) / PLUGIN / agent.file_name).is_file()
    ]
    if lems:
        return f"lem:{agent.name}, from the plugin {lems[0]}"
    session = look.environ.get("CLAUDE_PLUGIN_ROOT", "").strip()
    if session and (Path(session) / PLUGIN / agent.file_name).is_file():
        return f"lem:{agent.name}, from the plugin loaded for this session ({session})"
    return None


def agent_row(look: Look, found: tuple[Path, ...], agent: Agent) -> Row:
    """The required row of `agent`."""
    place = agent_at(look, found, agent)
    return Row(
        name=f"{agent.name} agent",
        need=REQUIRED,
        found=place is not None,
        detail=place,
        used_for=agent.used_for,
        without_it=agent.fix,
    )


def claude_dated(look: Look, row: Row) -> Row:
    """`row` of a Claude Code found, failed when its release is older than the first that takes
    the flags of a task's launch line, or names none, with the update line as its fix. It names
    no cask, so the report's `brew install --cask` line leaves it out: the update line covers
    the cask and the native install alike, where that line would put a second Claude Code
    beside a native one."""
    refused = claude_launch.floor_refusal(look.environ)
    if refused is None:
        return row
    return msgspec.structs.replace(
        row, found=False, detail=refused.why, without_it=refused.fix, cask=None
    )


def claude_rows(look: Look) -> tuple[Row, ...]:
    """Claude Code, whether it takes the flags of a task's launch line, and Lem's builder,
    tester, writer and persona agent in it."""
    row = tool_row(look, tool_words.CLAUDE)
    if not row.found:
        return (row,)
    found = roots(look.folder)
    rows = (
        agent_row(look, found, agent) for agent in (BUILDER, TESTER, WRITER, PERSONA)
    )
    return (claude_dated(look, row), *rows)
