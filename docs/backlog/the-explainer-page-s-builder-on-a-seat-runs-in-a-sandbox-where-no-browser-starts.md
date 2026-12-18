---
worth: later
where: skills/lem/harness/claude-code.md
added: 2026-12-18
---
# The explainer page's builder on a seat runs in a sandbox where no browser starts

In the landing of retro-waits-for-owner-reply on 2026-12-18, `lem seat show SLUG builder` named
the seat `claude/opus:high` of `.lem/settings.local.toml`, so the explainer page's builder ran
through `lem seat run SLUG builder`, as "A seat from the settings" of the harness file says for
every builder of a seat. That worker's shell runs in a sandbox. The page's picture needs a headless
browser: Google Chrome stopped with "Failed to create socket directory", also with a throwaway
profile and another `TMPDIR`, and Playwright's `chrome-headless-shell` stopped with
"bootstrap_check_in ... Permission denied (1100)". The builder wrote no page, as step 4 of
`prompts/landing-explainer.md` says when the picture cannot be made, and the session ran
`lem land explainer SLUG --missing`.

A second try on the same seat meets the same sandbox, and the second give-up holds the task
blocked. So every landing on a seat from the settings loses its explainer page, or blocks, unless
the session starts the page's builder another way. The session took the Agent tool's `lem-builder`
for the second try (decision 13 of the task), as the harness file keeps the landing's review agent
there because a worker of `lem seat run` cannot run the review tool.
