# Lem takes the explainer page's picture itself

careful: yes, because Lem itself starts a browser on the developer's Mac, and a defect there reaches the topic "Lem writes over something of the developer's: a file in his home" (his Chrome profile, his login keychain), which task 1 reaches.

## Acceptance criteria

Size: full, because the picture moves from the page's builder into `lem land explainer`, which starts a browser on the developer's Mac, and the standing texts of the page job change with it.

1. The page's picture is made on the first try on every builder seat, one the developer chose or Lem's default: the page's builder starts no browser, and Lem takes the picture of the page in a window of 1440 by 900 when the session hands the page in; the picture shows on the pull request as a comment, as today, and adds no file to the diff.
   1. The developer's settings name the builder seat `claude/opus:high`, so the page's builder runs where no browser starts.
   2. The builder writes the page and its Markdown version, and no picture.
   3. The session hands the page in.
   4. Lem keeps the page and its picture, and the landing goes on to its pull request, whose comment shows the picture.
   5. One page builder ran for that commit.
2. The picture leaves nothing of the developer's changed: Lem starts the browser that `lem doctor` names in its row `browser` with no window and with a throwaway profile that it deletes afterwards, so the developer sees no keychain prompt, his own browser (open or not), its profile and his keychain do not change, and no browser process of the picture stays after it.
3. When the browser is missing, does not start, or does not end within its time limit, Lem keeps no page and says what went wrong: the cause, the browser's own words when it ran, and `lem doctor`, whose row `browser` names the browser it found or the line to install one. The landing then takes today's path for a page that cannot be made: the page is tried once more, and a second failure stops the task with that reason; after the developer puts the browser right, his go on takes the landing on, since each pull request has its page.

## How it works

```mermaid
flowchart TD
  A["The page's builder writes the page and its Markdown version"] --> B["The session runs lem land explainer --made"]
  B --> C{"Lem takes the picture of the page"}
  C -->|"the picture reads as a PNG"| D["Lem keeps the page and its picture, and propose comes next"]
  C -->|"no browser, or it does not start or end in time"| E["Lem keeps no page and names the cause and lem doctor"]
  E --> F{"The first failure of this page?"}
  F -->|"yes"| A
  F -->|"no"| G["The task stops with that reason until the developer says go on"]
```

## Tasks

1. **Lem takes the picture in `--made`.** Criteria 1, 2 and 3. Tests after: the shape of the
   browser's call (where it is found, how it is stopped) decides where its tests belong.
   - `src/lem/app/landing/explainer_made.py`: `made` takes the picture of the folded page with
     the browser, and no longer needs a picture among the drafts. A picture a builder of an
     older standing text still wrote to the draft's path is no input: the picture is always of
     the page Lem keeps.
   - The browser's call, in an adapter of its own beside `seat_process.py` (the app layer may
     not import `lem.cli`): the program the row `browser` of `lem doctor` finds
     (`src/lem/cli/doctor/browser.py`, `programs`), so the finder moves to a layer both can
     import and the doctor's row reads it from there; the call of
     `skills/lem/harness/claude-code/take-screenshot.md` (`--headless=new`,
     `--use-mock-keychain`, a throwaway `--user-data-dir`, `--hide-scrollbars`,
     `--window-size=1440,900`, `--force-device-scale-factor=2`, `--screenshot=PATH`, the
     page's `file://` address), no `--virtual-time-budget`; a time limit, after which the
     process group is stopped; the profile removed in every end.
   - The refusal `explainer-picture` with the cause (no browser found, the browser did not
     start, it did not end within the limit, or its file does not read as a PNG), the
     browser's last words when it ran, and the fix (`lem doctor`, row `browser`), before any
     write, so a failed picture keeps no page (`made` writes nothing before both are ready, as
     today). The give-ups after it stay as they are (`explainer_end.py`).
   - `src/lem/app/landing/explainer_told.py` and `explainer_said.py`: the `why` of the
     builder's `Next` no longer says that the builder writes the picture; the `--made` command
     it prints still runs. Keep `--picture` an option the command takes, with no effect on what
     Lem keeps, so that a line an older session copied still runs (no record changes form).
   - The case that proves it: a unit case of `made` with a stand-in for the browser's call
     (criterion 1: the page and a PNG beside it, no picture in the drafts); a contract case of
     the browser's call on a page file when a browser is on the machine, skipped with the
     doctor's reason when none is (criterion 2: the profile folder gone, no child left;
     criterion 3: a program that does not start, and one that does not end in time, each a
     refusal with no page kept).
2. **The standing texts and the item.** The writer. The documents the change makes false:
   - `skills/lem/prompts/landing-explainer.md`: step 3 (the builder takes the picture), the
     paragraph's "three paths ... and its picture", step 4's "or its picture cannot be made",
     and "A page after a repair"'s "Take a new picture (step 3)": the builder writes the page
     and its Markdown version, and Lem takes the picture at `--made`.
   - `skills/lem/stages/land.md`, step 6: the builder writes the page and its Markdown
     version; Lem takes the picture when the session runs `--made`.
   - `agents/lem-builder.md` line 35, where it names the writes of the explainer page, when it
     names the picture.
   - `skills/lem/harness/claude-code/take-screenshot.md`: the explainer page's picture is Lem's
     own (`lem land explainer --made`); `take-screenshot` stays for a picture of the product.
   - The docs pages of `docs/` that say the builder takes the page's picture, or that name the
     row `browser` of `lem doctor` for it, found with `grep -rn -i "picture\|browser" docs/*.md`.
   - Remove the backlog item
     `docs/backlog/the-explainer-page-s-builder-on-a-seat-runs-in-a-sandbox-where-no-browser-starts.md`,
     which this task holds.
   - File one backlog item for the neighbor this task leaves (below): a builder on a seat
     cannot take a picture of the product, since the sandbox of `lem seat run` refuses a local
     port and Chromium's Mach port (PR 432, decision 4).

## Decisions

- **Lem takes the picture; no builder needs a browser for the page.** The ask asked for the
  page job to start where a browser can start, at its source, in one place. Three ways were
  priced:
  - *Start the page's builder on the Agent tool* (what three sessions did by hand: PR 424
    decision 4, PR 432, PR 434): one sentence of `harness/claude-code.md`, but it reaches only
    sessions in Claude Code; a Codex session starts every worker with `lem seat run`
    (`harness/codex.md`, "spawn-builder"), and it drops the seat the developer chose for the
    page's builder.
  - *Open the sandbox of `lem seat run` for a browser*: it widens the reach of every builder of
    a seat, which the topic "A builder or a lead works outside its brief" guards, to save one
    picture.
  - *Lem takes the picture at `--made`* (chosen): the picture is of a page Lem keeps, at a
    fixed size, so it is Lem's own act; the command runs in the session, outside every worker's
    sandbox, in both harnesses; and the builder loses one step, the slowest of the job's
    failures. It adds no command, no setting and no tool: the browser is the one the doctor
    already requires for this picture.
- **A failed picture keeps the give-up path of today** (first give-up leaves the page due, the
  second blocks the task), so the landing's steps and records do not change.

## Not verified

- The time a picture takes inside `--made` on other machines: one call on 2026-12-08 took 1.5 s
  (`take-screenshot.md`); the time limit is a guess, set well above it.
- A page whose drawing needs time after its load: the builder's page is a file with no event
  stream, which the call of `take-screenshot.md` takes.

## Out of scope

- A picture of the product by a builder on a seat (PR 432's overlay): the sandbox refuses a local
  port as well as the browser; task 2 files it as a backlog item.
- Astra's trial of one page author after the review (the talk of 2026-12-18, Q10).
