---
worth: later
where: skills/lem/harness/claude-code/take-screenshot.md
added: 2026-12-19
---
# A product picture by take-screenshot turns off the developer's Chrome crash uploads

A builder takes a before or after picture of the product with Google Chrome by the call of take-screenshot.md on a Mac whose Chrome sends crash reports; the throwaway --user-data-dir does not move Chrome's crash database, so Chrome writes ~/Library/Application Support/Google/Chrome/Crashpad/settings.dat with uploads off (a probe turned options 1 into 0); his Chrome sends no crash report until it sets its consent again, while his profile and keychain do not change.

Seen outside the change by review round 1 of task page-builder-starts-its-browser (2026-12-19); the base commit has it.
