"""The Codex program as a seat, its skills, and its connection to Plannotator. Lem's plugin in
Codex is `codex_plugin.py`."""

import shlex
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_inventory
from lem.cli.doctor import brew, plannotator_words, skill_words, tool_words
from lem.cli.doctor.row import REQUIRED, Need, Row
from lem.cli.doctor.tools import tool_row
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

# The line that installs Codex, by its cask.
INSTALL = f"{brew.CASKS} codex"
# The name of the Inbox's MCP server in Codex, and the line that registers it, as
# `plannotator inbox --help` gives it for Codex (0.29.29, read 2026-12-12), with the program
# that the row finds first on the PATH.
INBOX_SERVER = "plannotator-inbox"
CONNECT = "codex mcp add {server} -- {program} inbox mcp"


def program(look: Look, need: Need = REQUIRED) -> Row:
    """Codex as a configured seat."""
    row = tool_row(look, tool_words.CODEX)
    return msgspec.structs.replace(
        row,
        need=need,
        used_for="the Codex seats of this project",
        without_it=(
            "a Codex seat cannot start: the owner installs Codex with the line of this row, "
            "or names another agent for each Codex seat in the settings"
        ),
        line=None if row.found else INSTALL,
    )


def inbox(look: Look, *, running: bool) -> Row:
    """Only contact an Inbox that already runs. Ask for its tools, with no message. A Codex
    that lacks them gets the line that connects the Inbox to it; an Inbox that does not run is
    the Inbox's own row, whose line opens it."""
    detail = "the Plannotator Inbox does not run"
    linked = False
    lacking = False
    if running:
        try:
            linked = codex_inventory.inbox(look.folder, look.environ)
        except Refusal as refused:
            detail = refused.why
        else:
            lacking = not linked
            detail = (
                "send_message and read_thread available"
                if linked
                else "missing Inbox tools"
            )
    row = Row(
        name="Plannotator Inbox for Codex",
        need=REQUIRED,
        found=linked,
        detail=detail,
        used_for="ask a question and read the owner's reply through this Codex connection",
        without_it="the owner connects Plannotator Inbox to Codex and starts a fresh session",
        guide="https://plannotator.ai/inbox/",
    )
    if not lacking:
        return row
    program = (
        look.which(plannotator_words.PROGRAM.name) or plannotator_words.PROGRAM.name
    )
    return msgspec.structs.replace(
        row,
        without_it=(
            "the owner connects Plannotator Inbox to Codex with the line of this row and "
            "starts a fresh session"
        ),
        line=CONNECT.format(server=INBOX_SERVER, program=shlex.quote(str(program))),
    )


def skill(look: Look, name: str, need: Need) -> Row:
    """Only Codex's own enabled inventory can prove that the configured lead can load a skill:
    one of that name, or one a plugin of Codex carries. A skill that is missing gets the line
    that installs it in Codex, where Lem knows one."""
    folder = codex_inventory.folder_of(look.codex_skills, name)
    if name == plannotator_words.SKILL_NAME:
        return msgspec.structs.replace(
            plannotator_words.EXPLAINER,
            found=folder is not None,
            detail=folder,
            without_it=plannotator_words.ADD_IT_CODEX,
            line=None if folder else plannotator_words.ADD_SKILL_CODEX,
        )
    words = skill_words.BY_NAME.get(name)
    line = words.codex_line if words else None
    row = Row(
        name=f"{name} skill",
        need=need,
        found=folder is not None,
        detail=folder,
        used_for=f"load the {name} instructions in the Codex session",
        without_it=f"the owner installs or enables the {name} skill in Codex",
        guide=words.codex_guide if words else None,
    )
    if folder is not None or line is None:
        return row
    return msgspec.structs.replace(
        row,
        without_it=(
            f"the owner installs the {name} skill in Codex with the line of this row, or "
            "turns it on in Codex where it is installed and off"
        ),
        line=line,
    )
