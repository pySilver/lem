"""The words of each row of a skill an agent loads by name: what Lem uses it for, what happens
without it, its need and the guide to install it by.

The recipe of the agterm cookbook that Lem needs (the backlog) is required, and it has the
guide the developer installs it by. A required skill with a recipe names it, and `/lem
init` follows it on the owner's `install`. A skill a task's session on Codex loads has the line
that installs it in Codex, beside the words for Claude Code.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor.row import REQUIRED, Need
from lem.cli.doctor.tool_words import COOKBOOK, MAILBOX_RECIPE

if TYPE_CHECKING:
    from collections.abc import Mapping

# How revmux's README installs its skill for Claude Code (revmux 0.2.7, read on 2026-11-27).
REVMUX_SKILLS = "https://github.com/umputun/revmux#agent-skills"
# How revmux's Codex README installs its plugin, which carries the skill (revmux 0.6.0, its
# plugins/codex/README.md, read on 2026-12-11).
REVMUX_CODEX_GUIDE = (
    "https://github.com/umputun/revmux/tree/master/plugins/codex#install"
)
REVMUX_CODEX = (
    "codex plugin marketplace add umputun/revmux && codex plugin add revmux@revmux"
)
# The backlog recipe's guide copies its SKILL.md into Claude Code's folder of skills; Codex reads
# a user's skills in ~/.agents/skills (codex-rs/ext/skills/src/host_roots.rs, read on
# 2026-12-11), so the same copy goes there.
BACKLOG_CODEX = (
    "mkdir -p ~/.agents/skills/backlog && curl -fsSL "
    "https://raw.githubusercontent.com/umputun/agterm/master/cookbook/backlog-picker/SKILL.md "
    "-o ~/.agents/skills/backlog/SKILL.md"
)
# The mailbox recipe's README copies its SKILL-codex.md to ~/.codex/skills/mailbox-chat/SKILL.md
# (step 2 of its Setup, last changed 2026-11-29, read on 2026-12-11); the copy goes to
# ~/.agents/skills, as for the backlog, since Codex's source calls ~/.codex/skills deprecated.
MAILBOX_CODEX = (
    "mkdir -p ~/.agents/skills/mailbox-chat && curl -fsSL "
    "https://raw.githubusercontent.com/umputun/agterm/master/cookbook/two-agent-mailbox-chat/"
    "SKILL-codex.md -o ~/.agents/skills/mailbox-chat/SKILL.md"
)


class Skill(msgspec.Struct, frozen=True, kw_only=True):
    """A skill, and the words of its row."""

    name: str
    used_for: str
    without_it: str
    need: Need = REQUIRED
    guide: str | None = None
    recipe: str | None = None
    codex_line: str | None = None
    codex_guide: str | None = None


REVMUX = Skill(
    name="revmux",
    used_for=(
        "how an agent runs a review round: it writes the round's context and reads the "
        "findings back"
    ),
    without_it=(
        "an agent has the review tool and no instructions for it; revmux's README installs "
        "its skill as a plugin of Claude Code: `claude plugin marketplace add umputun/revmux`, "
        "then `claude plugin install revmux@revmux`"
    ),
    guide=REVMUX_SKILLS,
    recipe=REVMUX_SKILLS,
    codex_line=REVMUX_CODEX,
    codex_guide=REVMUX_CODEX_GUIDE,
)
BACKLOG = Skill(
    name="backlog",
    used_for=(
        "the owner's own view of the backlog items in docs/backlog/, and the picker that "
        "adds and opens them"
    ),
    without_it=(
        "the owner has no tool of his own for the backlog; install the recipe from its "
        "guide, for the user (~/.claude/skills/backlog) or for this repository "
        "(.claude/skills/backlog)"
    ),
    guide=f"{COOKBOOK}backlog-picker",
    recipe=f"{COOKBOOK}backlog-picker",
    codex_line=BACKLOG_CODEX,
    codex_guide=f"{COOKBOOK}backlog-picker",
)
MAILBOX = Skill(
    name="mailbox-chat",
    used_for="how an agent sends to the other pane and reads what comes back",
    without_it=(
        "an agent has the command and no instructions for it; the same recipe of agterm's "
        "cookbook installs the skill"
    ),
    recipe=MAILBOX_RECIPE,
    codex_line=MAILBOX_CODEX,
    codex_guide=MAILBOX_RECIPE,
)
# Each skill by its name, for the row of a task's session on Codex.
BY_NAME: Mapping[str, Skill] = MappingProxyType(
    {skill.name: skill for skill in (REVMUX, BACKLOG, MAILBOX)}
)
