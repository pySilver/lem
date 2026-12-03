"""The words of Plannotator's rows: its program, its Inbox, the Inbox's Board, and the skill
`plannotator-visual-explainer`.

Plannotator, its Inbox and its Board are required (the owner's ruling of 2026-12-03); the skill is
recommended, since only the page of a merge that comes to the owner uses it. Each row's fix
names the same commands as `docs/install.md`: the install line of Plannotator's own install
script, `plannotator update`, a bare `plannotator inbox`, which opens the Inbox's window and turns
it on (`plannotator inbox --help`, 0.29.17), the Inbox's Settings, Capabilities for the Board, and
the install of the skill with the link that Claude Code reads.
"""

from lem.adapters.plannotator_run import INSTALL
from lem.cli.doctor.row import RECOMMENDED, REQUIRED, Row

# The release Lem's tests used on 2026-12-03: an older one fails the row, and this one or any
# newer passes.
TESTED = (0, 29, 17)
TESTED_TEXT = "0.29.17"
UPDATE = "plannotator update"
START = "plannotator inbox"
SKILL_NAME = "plannotator-visual-explainer"
# The install of the skill that Plannotator's install script names. The skills tool (1.9.1, its
# docs/commands.md) keeps a skill installed with `--global` in ~/.agents/skills, and links it
# into ~/.claude/skills only when the owner picks Claude Code among its agents.
ADD_SKILL = "npx skills add backnotprop/plannotator/apps/skills/extra --global"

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
BOARD = Row(
    name="Plannotator Board",
    need=REQUIRED,
    found=False,
    detail=None,
    used_for=(
        "the Board of the Plannotator Inbox, the cards of work of each project: Plannotator's "
        "Board, not Lem's board"
    ),
    without_it=(
        "the Inbox shows no cards: the owner turns the Board on in the Inbox, in Settings, "
        "Capabilities"
    ),
    guide="https://plannotator.ai/docs/reference/inbox/",
)
EXPLAINER = Row(
    name=f"{SKILL_NAME} skill",
    need=RECOMMENDED,
    found=False,
    detail=None,
    used_for="the page of a merge that comes to the owner, which shows the change in pictures",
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
    "Claude Code does not load the skill: the first line installs it into ~/.agents/skills, and "
    "links it for Claude Code only when the owner picks Claude Code; when this row still fails "
    "after it, the second line links it into Claude Code's skills folder"
)
