# Show the board's facts as they are on this Mac

careful: no. The change alters the words of the Update overlay when a list fails, and the hour the board shows for a moment. It runs no step of the update and writes no record, so it reaches no topic of `flow.topics`: checked against "Lem changes a developer's repository without his word" (the confirm and `lem update` stay as they are) and "Lem as a plugin does not load" (no install changes).

## Acceptance criteria

Size: full, because two separate defects of the board change in two places of the code, each with its own check.

1. When Lem cannot read one of the places it checks for its installs (a Codex command that fails or gives no answer within 60 s, or a Claude Code file), and every install it did read is current, the Update panel heads "Lem cannot tell if it is up to date", names what failed, says why and what I run next, and nowhere says Lem is up to date.
   1. Lem's app and Lem's plugin in Claude Code are at 0.4.37, the newest release.
   2. `codex plugin list --json -m lem` gives no answer within 60 s.
   3. The owner clicks Update on the board.
   4. The overlay heads "Lem cannot tell if it is up to date", says that `codex plugin list --json -m lem` did not answer, and tells the owner to run that command to see why, then click Update again.
   5. When the command that failed is `codex plugin marketplace list --json`, or a command ends with an error in place of no answer, the overlay names that command, gives the error's words as the why, and tells the owner to run that command.
   6. When a file of Claude Code's does not read, the overlay names that file and why, and what the owner does next.
   - no test: the defect is a wrong line on the board, which reaches no topic of `flow.topics`; the builder shows it with isolated install data and the overlay's HTML. No picture: the builders' sandbox refuses Chromium's start (`bootstrap_check_in` denied, also through Playwright with no port) and a local port, so the overlay's bodies before and after are HTML that the board's own app gave at `GET /api/update`, one for each case of criteria 1 to 3
2. When every list of Lem's installs reads and every install is at the newest release, the overlay says "Lem is up to date": for example Lem's app and Lem's plugin in Claude Code at 0.4.37, and no Lem in Codex, or no Codex at all.
   - no test: the builder shows it with isolated install data; a break shows as a wrong line on the board. No picture: the same sandbox as criterion 1; the overlay's HTML from `GET /api/update` stands in its place
3. When an install is behind, the panel shows the update as it does today (the notes of each newer release, or the plugin installs that are behind); when another check also failed, it names that check and shows the commands for me to run myself in place of the Update button, since Lem cannot tell that its own update would reach every install.
   1. Lem's app is at 0.4.36, and the newest release is 0.4.37.
   2. The panel shows the notes of 0.4.37.
   - no test: the builder shows it with isolated install data; a break shows as a wrong line on the board. No picture: the same sandbox as criterion 1; the overlay's HTML from `GET /api/update` stands in its place
4. The board shows each moment in the local time zone of the Mac that runs the board, using the offset that zone had on that moment's own date rather than today's, and no time that Lem keeps in a record or in a file, in git or not, changes.
   1. A row is made on December 6 at 06:19 UTC, when Warsaw is at +01:00.
   2. The board is read on July 6, when Warsaw is at +02:00, on a Mac in Europe/Warsaw.
   3. The row shows 07:19, not 08:19.
   4. A row made on July 6 at 06:19 UTC and read on December 6 shows 08:19, not 07:19.
   5. On a Mac in UTC, and on a Mac at a fixed offset of +05:00, each row shows the same hour in both seasons: 06:19 in UTC, 11:19 at +05:00.
   6. Only the shown hour changes: no time that Lem keeps in a record or a file changes.
   - no test: the defect is a wrong hour on the board, which reaches no topic of `flow.topics`; the builder shows it with isolated clocks and zones. No picture: a picture shows one zone on one date, and the criterion needs both seasons in three zones; a run under `TZ` of the board's own zone path shows each hour, and the builders' sandbox refuses Chromium's start
5. Where the board lists the files a task made and when each one changed, that time follows the same local-time rule as the event times: a file changed on December 6 at 06:19 UTC shows 07:19 when read in July on a Mac in Europe/Warsaw.
   - no test: the same zone value as criterion 4 serves it; the builder shows it with an isolated clock and zone. No picture: the same reason as criterion 4

## How it works

```mermaid
flowchart TD
  A["The owner clicks Update"] --> B{"Is an install behind?"}
  B -->|"yes"| C{"Did every list read?"}
  C -->|"yes"| D["The notes and the confirm"]
  C -->|"no"| E["The notes, the failed list, and the commands by hand"]
  B -->|"no"| F{"Did every list read?"}
  F -->|"yes"| G["Lem is up to date"]
  F -->|"no"| H["The failed list, why, and what to do next"]
```

## Tasks

1. **The Update overlay names a list that did not read when no install is behind.** Serves criteria 1, 2 and 3. Today `planned` in `src/lem/app/update/offer.py` returns None when `news` finds every install current, before it reads `found.unread`, and `offered` in `src/lem/board/views/frame/update.py` turns None into `NOTHING`. Carry the refusal of an unread list to the view when there is no news (for example a result that holds only the unread refusals), and give the view a body with the head "Lem cannot tell if it is up to date", the refusal's `why` and its `fix`, no confirm, and no sentence that says Lem is current. The fix of an unread Codex list names the command that failed: today `codex_part` in `src/lem/app/update/installs.py` always names `codex plugin list --json -m lem`, also when `codex plugin marketplace list --json` failed (criterion 1, step 5). A Claude Code file that does not read (`claude_facts.Unread`, which names the file) gives its own why and a next step that fits a file (criterion 1, step 6). Keep the case of a behind install as it is (`by_hand` with the unread words), and keep `lem update`'s own use of `planned` (`src/lem/cli/update/attempt.py`) and the other importers (`src/lem/board/acts/update.py`, `src/lem/addons/inbox/stop_parts.py`, `src/lem/app/landing/owner_repair.py`) right: read each before you change the return type. Files: `src/lem/app/update/offer.py`, `src/lem/board/views/frame/update.py`, maybe `src/lem/board/inputs/update.py` and `src/lem/board/templates/update_body.html`. The isolated data uses a Homebrew keg app: an app that is no keg takes `by_hand` before the unread check (`src/lem/board/views/frame/update.py:57-58`). Show each case of criteria 1 to 3 with isolated install data: render the body from built `Gathered` and `Release` values (no `codex` and no `claude` program runs, and nothing touches the owner's installs), and take one screenshot of the overlay of criterion 1 before and after, from a board served from the worktree with a fake `codex` on a `PATH` of the task directory, or say why no picture could be taken. No tester: no criterion takes a test.
2. **The board reads moments in the Mac's local zone, with each moment's own offset.** Serves criteria 4 and 5. Today `asking` in `src/lem/board/pages/viewer.py` takes `clock.now().astimezone().tzinfo`, a fixed offset of the request's moment, as `world.Clock.zone`, and every `stamp`, `fixed`, `ticks` and date of the views converts with it. Give the board the Mac's real zone, one whose offset follows each moment's date (the `TZ` of the server's environment or `/etc/localtime` as a `zoneinfo.ZoneInfo`, or a `tzinfo` that asks the system for each moment), and fall back to UTC only when no zone reads. Keep the views' signatures: they take a `tzinfo`. Show it with isolated clocks: a check run in the task directory, under `TZ=Europe/Warsaw`, `TZ=UTC` and a fixed offset, with moments of December 6 and July 6 at 06:19 UTC read on the other date, through the code path the board uses (`asking`'s zone into `clock.stamp`), and the file time of `src/lem/board/views/artifacts/meta.py` the same way. Change no clock of the machine. Files: `src/lem/board/pages/viewer.py`, maybe a helper in `src/lem/kernel/clock.py`. No tester: no criterion takes a test.
3. **Remove both backlog items** on the branch, with `git rm`: `docs/backlog/the-overlay-says-lem-is-up-to-date-when-only-lem-in-codex-is-behind-and-the.md` and `docs/backlog/a-page-made-before-a-change-of-summer-time-shows-one-hour-off.md`. The builder of task 2 does it in its last commit, once tasks 1 and 2 are shown.

## Decisions

- No new tests: both defects are wrong words or hours on the board, which reach no topic of `flow.topics` and not the two-release rule, so rule 2 of the tester's rules gives them no test. Each builder shows its criteria with isolated data and writes the evidence into its report.
- No documentation task: no page of `docs/`, `README.md` or the landing page names the overlay's "up to date" line or the board's time zone (a search for "up to date", "local time" and "time zone" in `docs/*.md` and `README.md` found none).

## What it will not verify

- A real Codex list that times out on the owner's Mac: the ask forbids a touch of his installs, so a fake `codex` in the task directory stands in.
- A change of the system clock: the zones are set by `TZ` in a process of the check alone.
