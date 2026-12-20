---
name: verify
description: Verify a change to Lem through its CLI, board or published output in a disposable checkout.
---

Use the project's Python from the checkout. Run `bash scripts/check.sh` first. Use a fresh
temporary folder for test data. Use the fixtures in `tests/fakes` for the forge and owner.
Keep live task records and personal configuration outside the case.

- CLI: run `.venv/bin/python -I -B -m lem version`. Run the journey file for the changed
  command with `.venv/bin/python -I -B tests --level journeys PATH`. Check the success and
  the refusal that would have let the defect through.
- Board: run `.venv/bin/playwright install --only-shell chromium`, then
  `.venv/bin/python -I -B tests --level browser PATH` on the changed screen.
- Guides: run `.venv/bin/zensical build --clean --strict`. Check the page in the built site
  at 375, 390, 430, 768 and 1440 pixels.

Use the real entry point for the changed path. Report the exact revision, result, failed or
skipped cases and any step that still needs a real service. Stop the processes you started
and remove only the temporary files you made.
