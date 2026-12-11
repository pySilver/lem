"""The names of the docs that the cases of `tests/unit/guides/` share: the folder, the nav, the
install lines and where each thing happens."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
CONFIG = tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))
NAV = [next(iter(entry.values())) for entry in CONFIG["project"]["nav"]]
INSTALL = (
    "brew install pySilver/tap/lem",
    "claude plugin marketplace add pySilver/lem --scope project",
    "claude plugin install lem@lem --scope project",
)
# Where each thing happens, in the owner's words (2026-12-05), on the landing page
# (tests/unit/guides/test_home.py).
WHERE = (
    "Plannotator is where you answer, Lem's board is where you look, "
    "and the terminal is where you talk."
)
PLANNOTATOR = "https://plannotator.ai"


def text_of(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")
