"""What the update reads after a step that exited 0, before it calls the step done
(`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`, question 4).

An exit of 0 does not show that an install moved: `brew upgrade` fetches the tap only when its
last fetch is 5 minutes old or more, and never with `HOMEBREW_NO_AUTO_UPDATE` set, and then says
the old release is installed and exits 0 (`/opt/homebrew/Library/Homebrew/utils/auto-update.sh`,
`auto-update`, read 2026-12-13). So after each install command the update reads that install's
release again (the app's in `opt/lem` of the keg's prefix, a Claude install's in Claude Code's
list, Codex's in its list), and a step that left it at another release than the target, older or
newer, is failed with words. After the marketplace's update it reads the release the marketplace
names (`market.py`): one that is not the target stops the update before any plugin changes. The
marketplace commands of Codex use their exit alone.
"""

from typing import TYPE_CHECKING

from lem.app.update import claude_facts, codex_facts, installs, market

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.model.update.steps import Step

BREW_FIX = "the owner runs `brew update`, then the update again"


def still(step: Step, found: str | None, target: str) -> str | None:
    """The words of a step that left its install at `found`, not at `target`; None when it is
    at the target."""
    if found == target:
        return None
    said = found or "of no release Lem reads"
    words = f"`{step.line}` ended, and {step.name} is still {said}, not {target}"
    if step.check == "app":
        return f"{words}: {BREW_FIX}"
    return words


def market_words(found: str | None, target: str) -> str | None:
    """The words of a marketplace that names `found`, not the tag of `target`; None when it
    names that tag."""
    if found == f"v{target}":
        return None
    said = found or "no release"
    return (
        f"Lem's marketplace in Claude Code names {said}, not v{target}: the release of Lem "
        f"{target} is still being published, and the owner runs the update again later; no "
        "plugin changed"
    )


def failure(
    step: Step, target: str, environ: Mapping[str, str], package: Path
) -> str | None:
    """Why the step `step`, which exited 0, did not bring its install to `target`; None when
    it did, or when its exit alone counts."""
    match step.check:
        case "app":
            return still(step, installs.app_now(package), target)
        case "market":
            return market_words(market.market_ref(environ), target)
        case "claude":
            found = claude_facts.now(environ, step.scope or "", step.folder)
            return still(step, found, target)
        case "codex":
            return still(step, codex_facts.now(environ), target)
        case _:
            return None
