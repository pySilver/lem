"""The parts of `lem doctor` that look for a program, an agent or a skill, in the order the
owner reads them."""

from functools import partial
from typing import TYPE_CHECKING

from lem.cli.doctor import (
    agents,
    browser,
    claude_logins,
    claude_seats,
    codex_login,
    gh_rows,
    skill_words,
    tool_words,
)
from lem.cli.doctor.explainer import explainer_row
from lem.cli.doctor.jev_row import jev_row
from lem.cli.doctor.mailbox import mailbox_row
from lem.cli.doctor.plannotator_rows import plannotator_rows
from lem.cli.doctor.plannotator_words import EXPLAINER
from lem.cli.doctor.row import OPTIONAL, REQUIRED
from lem.cli.doctor.skills import skill_row
from lem.cli.doctor.tools import cronn_row, python_row, revmux_row, tool_row

if TYPE_CHECKING:
    from lem.cli.doctor.row import Part


def tooled(tool: tool_words.Tool) -> Part:
    """The part of one program on PATH."""
    return (tool.name, tool.need, partial(tool_row, tool=tool))


def skilled(skill: skill_words.Skill) -> Part:
    """The part of one skill."""
    return (f"{skill.name} skill", skill.need, partial(skill_row, skill=skill))


TOOL_PARTS: tuple[Part, ...] = (
    ("python3", REQUIRED, python_row),
    tooled(tool_words.GIT),
    (tool_words.REVMUX.name, tool_words.REVMUX.need, revmux_row),
    skilled(skill_words.REVMUX),
    ("agterm", REQUIRED, agents.agterm_rows),
    ("gh", REQUIRED, gh_rows.gh_row),
    skilled(skill_words.BACKLOG),
    tooled(tool_words.PLANNOTATOR_TUI),
    ("plannotator", REQUIRED, plannotator_rows),
    (EXPLAINER.name, EXPLAINER.need, explainer_row),
    (browser.NAME, REQUIRED, browser.browser_row),
    ("Jev key", OPTIONAL, jev_row),
    tooled(tool_words.CODEX),
    (
        codex_login.NAME,
        tool_words.CODEX.need,
        partial(codex_login.login_rows, need=tool_words.CODEX.need),
    ),
    ("claude", REQUIRED, claude_seats.session_rows),
    (claude_logins.NAME, REQUIRED, claude_logins.role_rows),
    (tool_words.MAILBOX.name, tool_words.MAILBOX.need, mailbox_row),
    skilled(skill_words.MAILBOX),
    ("cronn", OPTIONAL, cronn_row),
)
