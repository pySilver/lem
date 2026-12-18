"""The words of Plannotator's rows. Lem needs the program, its Inbox and
`plannotator-visual-explainer` for approvals and pull requests. Only the owner's phone needs the
tailnet address.

The fixes follow `docs/install.md` for the agent of the task's session. A bare `plannotator
inbox` opens the window and turns the Inbox on (`plannotator inbox --help`, 0.29.17).
`plannotator inbox --tailscale` gives it a tailnet address.

An address agterm cannot load, such as plain HTTP to a host that is not local
(`plannotator.localhost` from `urlHost` in the owner's Plannotator config), still takes every
question. Give the fix in words (`BLOCKED`), fail nothing and leave Plannotator's files to the
owner.
"""

from lem.adapters.claude_skill import EXPLAINER
from lem.adapters.plannotator_run import INSTALL
from lem.cli.doctor.row import RECOMMENDED, REQUIRED, Row

# The release that showed a talk's page, the task's Inbox thread alone, in an agterm overlay on
# 2026-12-11 (`state: loaded`, agterm 0.46.1; Plannotator shows a thread alone from 0.29.18): an
# older one fails the row, and this one or any newer passes.
TESTED = (0, 29, 27)
TESTED_TEXT = "0.29.27"
UPDATE = "plannotator update"
START = "plannotator inbox"
SKILL_NAME = EXPLAINER
# The install of the skill from the folder Plannotator's install script names, for Claude Code
# alone, with nothing asked: the skills tool (1.10.1, its docs/commands.md and docs/agents.md,
# read 2026-12-07) keeps a skill installed with `--global` in ~/.agents/skills, and `--agent
# claude-code` links it into ~/.claude/skills, where Claude Code reads it.
ADD_SKILL = (
    "npx skills add backnotprop/plannotator/apps/skills/extra --global --agent claude-code "
    f"--skill {SKILL_NAME} --yes"
)
# The same install for Codex: Plannotator's install script gives `npx skills add
# backnotprop/plannotator/apps/skills/extra --global`, which asks for the agents (its install.sh,
# read 2026-12-11), and the skills tool keeps a skill of `--agent codex` with `--global`
# in ~/.agents/skills, where Codex reads it (1.10.1, its docs/agents.md, read 2026-12-11).
ADD_SKILL_CODEX = (
    "npx skills add backnotprop/plannotator/apps/skills/extra --global --agent codex "
    f"--skill {SKILL_NAME} --yes"
)

PROGRAM = Row(
    name="plannotator",
    need=REQUIRED,
    found=False,
    detail=None,
    used_for=(
        "Plannotator's program: the Plannotator Inbox and its Board, and the pages where the "
        "owner marks up plans and code reviews"
    ),
    without_it=(
        "nothing reaches the Plannotator Inbox or its Board: the owner installs Plannotator "
        f"with `{INSTALL}`, then opens the Inbox one time with `{START}`"
    ),
    guide="https://plannotator.ai",
    line=INSTALL,
)
TOO_OLD = (
    "an older release may print what Lem does not read: the owner updates it with "
    f"`{UPDATE}`"
)
INBOX = Row(
    name="Plannotator Inbox",
    need=REQUIRED,
    found=False,
    detail=None,
    used_for=(
        "the Plannotator Inbox: one window on this Mac where an agent leaves the owner its "
        "messages and questions, and his answer, from his phone too, goes back to the task's "
        "session"
    ),
    without_it=(
        "what waits for the owner does not reach the Inbox, and Lem starts no Inbox he "
        f"stopped: the owner starts it with `{START}`, which opens its window and turns it on"
    ),
    guide="https://plannotator.ai/inbox/",
    line=START,
)
BLOCKED = (
    "a talk's page of questions does not show over the task's session, and the owner answers "
    "it in the Inbox or types his answer in the session, but a version of the mockup only on "
    "its card in the Inbox: agterm loads plain http only from localhost, a .local host or an "
    "IP address. The owner removes `urlHost` from his "
    "Plannotator config, then restarts the Inbox (`plannotator inbox restart`)"
)
TAILNET = Row(
    name="Plannotator Inbox on the tailnet",
    need=RECOMMENDED,
    found=False,
    detail=None,
    used_for=(
        "the address of the Plannotator Inbox on the owner's tailnet, where his phone reads "
        "and answers a task's questions away from the Mac"
    ),
    without_it=(
        "a question still goes to the Inbox, but the owner's phone cannot reach it unless he "
        "set up Cloudflare Access for it: the owner turns on the Inbox's tailnet address in "
        f"its Settings, or runs `{START} --tailscale`"
    ),
    guide="https://plannotator.ai/inbox/",
)
EXPLAINER = Row(
    name=f"{SKILL_NAME} skill",
    need=REQUIRED,
    found=False,
    detail=None,
    used_for=(
        "the explainer pages of the criteria, a changed criterion, a breaker and each pull "
        "request"
    ),
    without_it=None,
    guide=(
        "https://github.com/backnotprop/plannotator/tree/main/apps/skills/extra/"
        f"{SKILL_NAME}"
    ),
)
LINK_IT = (
    "Claude Code does not load the skill: the first line links it into Claude Code's skills "
    "folder, and the second line removes that link"
)
ADD_IT = (
    "Claude Code does not load the skill, and a task stops before each page that needs it: the "
    "line installs it into ~/.agents/skills and links it into ~/.claude/skills, where Claude "
    "Code reads it"
)
ADD_IT_CODEX = (
    "Codex does not load the skill, and a task stops before each page that needs it: the "
    "owner installs it with the line of this row into ~/.agents/skills, where Codex reads it, "
    "or turns it on in Codex where it is installed and off"
)
