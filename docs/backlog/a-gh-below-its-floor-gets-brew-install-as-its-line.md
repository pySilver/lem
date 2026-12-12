---
worth: no
where: src/lem/cli/doctor/gh_rows.py:gh_dated
added: 2026-12-12
---
# A gh below its floor gets brew install as its line

`lem doctor` with gh 2.98.0 installed fails the gh row as older than 2.99.0, and `gh_dated` keeps
the row's formula, so the report's install line offers `brew install gh` for a gh that is
installed. A builder of task standing-texts-in-the-system-prompt read `brew upgrade gh` as the line
that helps (2026-12-11).

Decided against: `brew install` upgrades an installed formula that is outdated unless
`HOMEBREW_NO_INSTALL_UPGRADE` is set (`man brew`, Homebrew 7.0.21, 2026-12-12), and the row's own
text names `brew upgrade gh` (`GH_TOO_OLD` in `src/lem/cli/doctor/tool_words.py`)
