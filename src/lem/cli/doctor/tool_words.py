"""The words of each row of a program on PATH: its name, its need, what Lem uses it for, what
happens without it, the program the check looks for, the arguments that print its version, and
the guide to install it by.

The needs are the owner's: agterm, the mailbox chat and revmux stay required, Codex is highly
recommended, and cronn is optional, for the scheduled night and retro. Plannotator, which is
required with its Inbox, has rows of its own (`plannotator_rows`, `plannotator_words`). A
recommended tool is one Lem does not bring and a developer is better off with: its row has its
guide, and Lem installs it only on his yes. A program that Homebrew ships names its formula or
its cask, which the check's one install line takes; a recipe of the cookbook names its link,
which `/lem init` follows on the owner's `install`.
"""

import msgspec

from lem.cli.doctor.row import OPTIONAL, RECOMMENDED, REQUIRED, Need

VERSION = ("--version",)
# The guides of the recipes of the agterm cookbook that Lem needs or recommends, and never
# copies in.
COOKBOOK = "https://github.com/umputun/agterm/tree/master/cookbook/"
# The recipe of the mailbox chat: its program, its skill and its hooks.
MAILBOX_RECIPE = f"{COOKBOOK}two-agent-mailbox-chat#setup"
# The tap of agterm, revmux and cronn. Each Homebrew name below was read with `brew info` on
# 2026-11-27 (Homebrew 7.0.16); a full name in `brew install` needs no `brew trust` of its tap.
APPS = "umputun/apps/"


class Tool(msgspec.Struct, frozen=True, kw_only=True):
    """A program on PATH, and the words of its row."""

    name: str
    need: Need
    used_for: str
    without_it: str
    program: str
    probe: tuple[str, ...] = VERSION
    guide: str | None = None
    formula: str | None = None
    cask: str | None = None
    recipe: str | None = None


GIT = Tool(
    name="git",
    need=REQUIRED,
    used_for="worktrees, branches and the task state directory",
    without_it="nothing runs",
    program="git",
    formula="git",
)
REVMUX = Tool(
    name="revmux",
    need=REQUIRED,
    used_for=(
        "the review rounds before the pull request, with the project's profiles and lenses"
    ),
    without_it=(
        "only one read can review a change: a careful or large request, or one after a "
        "must-fix, needs a round at the least, and it is not proposed"
    ),
    program="revmux",
    cask=f"{APPS}revmux",
)
# The oldest revmux that sends its progress bar to the task's row in agterm's sidebar while a
# review round runs: 0.5.0 (umputun/revmux#72). `revmux --version` printed
# `revmux v0.5.0-2496893-20261211T200604` on 2026-12-12.
REVMUX_OLDEST = (0, 5, 0)
REVMUX_OLDEST_TEXT = "0.5.0"
REVMUX_TOO_OLD = (
    "an older revmux sends no progress bar, so the task's row in agterm's sidebar shows no "
    "bar while a review round runs: the owner updates revmux "
    f"(`brew upgrade --cask {APPS}revmux`)"
)
AGTERM = Tool(
    name="agterm",
    need=REQUIRED,
    used_for=(
        "a session for each task, the reviewer's pane, pages for the owner, and the "
        "companion of a plan talk"
    ),
    without_it="`/lem` stops at once: Lem runs inside agterm only",
    program="agtermctl",
    cask=f"{APPS}agterm",
)
# Required: a task lands only through a GitHub pull request, which `gh` opens and merges (the
# owner's ruling "GitHub pull requests are the one way to land").
GH = Tool(
    name="gh",
    need=REQUIRED,
    used_for=(
        "the pull request of each task, the board's look at the open ones, and the issues "
        "of a GitHub tracker"
    ),
    without_it=(
        "no task lands: `lem land propose` and the board's look at GitHub stop and say so; "
        "install the GitHub CLI and run `gh auth login`"
    ),
    program="gh",
    formula="gh",
)
# The oldest gh with `gh pr comment --attach`, which puts the picture of each pull request's
# explainer page on it: gh 2.99.0 added the flag (cli/cli's release notes of v2.99.0, 2026-09-01,
# read 2026-12-08); Lem's tests used gh 2.101.0 (2026-12-07).
GH_OLDEST = (2, 99, 0)
GH_OLDEST_TEXT = "2.99.0"
GH_TOO_OLD = (
    "an older gh has no `gh pr comment --attach`, so Lem cannot put the picture of the "
    "explainer page on a pull request and no proposal goes: the owner updates gh "
    "(`brew upgrade gh`)"
)
# The line that signs the GitHub CLI in, and what a gh that holds no login costs.
GH_LOGIN = "gh auth login"
GH_SIGNED_OUT = (
    "a gh that is not signed in opens no pull request and reads no GitHub repository, so no "
    f"task lands: the owner runs `{GH_LOGIN}`"
)
# A gh that holds a login `gh auth status` could not confirm: with no network, `gh auth status`
# says that a good token is invalid and exits 1 (gh 2.101.0, 2026-12-19).
GH_UNCONFIRMED = (
    "holds a login that `gh auth status` did not confirm (no network, or a token GitHub "
    "refused): `gh auth status` says which"
)
PLANNOTATOR_TUI = Tool(
    name="plannotator-tui",
    need=RECOMMENDED,
    used_for=(
        "the owner marks up what a pane printed, or an agent's newest reply, from two "
        "agterm chords"
    ),
    without_it="no stage needs it",
    program="plannotator-tui",
    guide=f"{COOKBOOK}annotate-in-plannotator-tui",
)
CLAUDE = Tool(
    name="claude",
    need=REQUIRED,
    used_for="the agent that runs `/lem`, and a reviewer of the same family",
    without_it="the configured Claude Code seat cannot start",
    program="claude",
    cask="claude-code",
)
CODEX = Tool(
    name="codex",
    need=RECOMMENDED,
    used_for=(
        "a reviewer of another model family, the second expert of the ladder, and half of "
        "each persona panel"
    ),
    without_it=(
        "highly recommended, since without it Claude reviews the work of Claude: the "
        "reviewer is a second Claude; an expert whose seat names codex (by default the "
        "second of seats.experts, the newest Astra of OpenAI) does not answer, so the one "
        "expert that can answer, the newest Fable of Anthropic by default, answers alone "
        "and its pick settles a decision the experts take: the pull request says that one "
        'lab settled it, or is not green for it where branch.one_lab is "owner"; a persona '
        "panel has the answers of one "
        "model family, so a split between two is not seen"
    ),
    program="codex",
    guide="https://github.com/openai/codex",
    cask="codex",
)
MAILBOX = Tool(
    name="mailbox-chat",
    need=REQUIRED,
    used_for=(
        "the wake-up of a task's idle session by the board's server (a merge, a conflict, "
        "its turn in the queue, the end of the plan limit a pane waited for) rests on its "
        "waiter, the owner's hook; and the messages between the defender and the reviewer "
        "of a plan talk"
    ),
    without_it=(
        "an idle task session never hears a merge or a conflict, and the two agents of a "
        "plan talk cannot talk without mailbox-chat.py on PATH. The owner installs "
        "agterm's two-agent mailbox chat recipe and adds the command hook "
        "`mailbox-chat.py claude-hook` with `asyncRewake: true` to SessionStart, Stop, "
        "StopFailure and UserPromptSubmit in the Claude Code user settings; the row's "
        "detail gives the block of each event that lacks it. A turn that ended on an API "
        "error runs only StopFailure, so without that entry a pane that waits for the plan "
        "limit never wakes. Leave hooks enabled."
    ),
    program="mailbox-chat.py",
    probe=(),
    guide=MAILBOX_RECIPE,
    recipe=MAILBOX_RECIPE,
)
CRONN = Tool(
    name="cronn",
    need=OPTIONAL,
    used_for=(
        "the scheduled night and retro of a repository, which `/lem init` adds on the "
        "owner's yes"
    ),
    without_it=(
        "nothing starts the night or the retro by itself: the owner types `/lem night` and "
        "`/lem retro` when he wants them. `/lem init` asks whether he wants either, and only "
        "then checks cronn: `brew install umputun/apps/cronn` installs it, and its guide "
        "https://cronn.umputun.dev says how its agent starts at login"
    ),
    program="cronn",
    probe=(),
    guide="https://cronn.umputun.dev",
    formula=f"{APPS}cronn",
)
