"""The steps of the update of Lem to one release, from the facts of this Mac (`facts.py`): the rule
of `lem update` and of the board's overlay, which shows the same plan and confirms it by its
digest (`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`, task 2;
criteria 4, 6 and 11).

The steps come in one order, each only for an install behind the target: `brew upgrade` of the
app; then the steps of Lem's plugin in Claude Code (`claude_plan.py`); then Codex's
(`codex_plan.py`). An install the update does not take is left, with why and, where there is one,
the command that updates it by hand. With an app that is no Homebrew keg the update runs no step,
and the plan gives the commands to run by hand: the app's first, with its path and the words that
the app at that path stays first on the PATH until it is removed (`hooks/other.py`).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.model.update.claude_plan import claude_part
from lem.model.update.codex_plan import codex_part
from lem.model.update.steps import APP, Hand, Left, Step, is_behind, top_of

if TYPE_CHECKING:
    from lem.model.update.facts import App, Mac

type Steps = tuple[Step, ...]
type Hands = tuple[Hand, ...]

# The one install of Lem's app that Lem documents (`docs/install.md`).
APP_INSTALL = "brew install pySilver/tap/lem"
THE_APP = "Lem's app"
APP_STEP = Step(argv=APP, name=THE_APP, check="app")
# How many characters of the digest the board and `--plan` carry.
DIGEST = 16


class Plan(msgspec.Struct, frozen=True, kw_only=True):
    """The update to `target`: the steps it runs in their order, the installs it leaves, and,
    for an app that is no Homebrew keg, the steps for the owner to take by hand in place of
    the steps."""

    target: str
    steps: tuple[Step, ...] = ()
    left: tuple[Left, ...] = ()
    hand: tuple[Hand, ...] = ()

    @property
    def nothing(self) -> bool:
        """Whether every install the update takes is at the target: no step, by hand or not."""
        return not self.steps and not self.hand


def app_hand(app: App, target: str) -> Hand:
    """The owner's step for an app behind `target` that is no Homebrew keg."""
    path = app.command
    behind = f"{THE_APP} at {path} is {app.version}"
    said = (
        f"{behind}: the owner installs Lem {target} the way that app was installed. "
        "Homebrew's is the one install of Lem's app that Lem documents (docs/install.md); "
        f"the app at {path} stays first on the PATH until the owner removes it"
    )
    return Hand(said=said, command=APP_INSTALL)


def hand_of(step: Step) -> Hand:
    """The plugin step `step` for the owner to take by hand, in its folder."""
    return Hand(said=step.name, command=step.typed)


def by_hand(mac: Mac, target: str, plugins: Steps) -> Hands:
    """The steps for the owner to take by hand on a Mac whose app is no Homebrew keg: the
    app's when it is behind `target`, then each plugin step's."""
    rest = tuple(map(hand_of, plugins))
    if not is_behind(mac.app.version, top_of(target)):
        return rest
    return (app_hand(mac.app, target), *rest)


def plan_of(mac: Mac, target: str) -> Plan:
    """The update of the Mac of `mac` to the release `target`."""
    claude = claude_part(mac.claude, top_of(target))
    codex = codex_part(mac.codex, target)
    plugins = (*claude.steps, *codex.steps)
    left = (*claude.left, *codex.left)
    if not mac.app.keg:
        hand = by_hand(mac, target, plugins)
        return Plan(target=target, left=left, hand=hand)
    if is_behind(mac.app.version, top_of(target)):
        plugins = (APP_STEP, *plugins)
    return Plan(target=target, steps=plugins, left=left)


def digest(plan: Plan) -> str:
    """The digest of the plan's target, steps, installs left and steps by hand: what the
    owner's confirm names (`lem update --plan`)."""
    parts = (plan.target, plan.steps, plan.left, plan.hand)
    return files.digest(msgspec.json.encode(parts))[:DIGEST]
