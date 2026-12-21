# Show the latest answer of the Update overlay, and every list that did not read

careful: no. The read of the request called it careful in doubt, because the overlay installs Lem on the owner's confirm; the code shows that no task reaches that install: the confirm still posts the release and the digest of the body it shows, and `lem update --to NUMBER --plan DIGEST` refuses a plan that changed since (`bound` in `src/lem/cli/update/attempt.py`, which `update_start.command` in `src/lem/board/acts/update_start.py` starts), and no task changes either of them; the rest is which reply the overlay shows and the words of a list that did not read.

## Acceptance criteria

Size: full, because two defects of the Update overlay change in two places of the code, the board's script and the server's body.

1. When the owner closes the Update overlay and opens it again, the overlay shows only the answer to his last open: a late answer or error from an earlier open changes nothing on screen, also the steps of an update he already started.
   1. Lem's app is at 0.4.37, and the newest release is 0.4.38.
   2. The owner clicks Update, and the board is slow to check where Lem is installed.
   3. He closes the overlay and clicks Update again.
   4. The second open's answer comes first: "Lem 0.4.38 is ready", with the button "Update to 0.4.38".
   5. The first open's answer then comes: the same "Lem 0.4.38 is ready", or the error "The board did not answer: the server answered 500".
   6. The overlay still shows the answer of the second open, with its button.
   7. In another run, he clicks "Update to 0.4.38" before the first open's answer comes; when it comes, the overlay still shows the steps of the update.
   - no test: a stale answer shows wrong words in the overlay, and a stale button is refused loud by `lem update` with `update-changed`, so no topic of `flow.topics` breaks silently; the builder shows each case with the real controller, two replies it holds back, and a stand-in page, in the task directory; pictures in the task directory's `media/`: `c1-before.png` and `c1-after.png` (the late answer of the first open, on the base and on the branch), and `c1-visit-before.png` and `c1-visit-after.png` (the same after a visit to another page of the board between the two opens)
2. Nothing installs until the owner clicks "Update to NUMBER", and the click installs only the release and the commands the overlay showed him: when either changed since, nothing installs, and the overlay says that the update did not run because it changed, and shows the update as it is now, with its own button.
   1. The overlay shows "Update to 0.4.38" with three commands.
   2. Before the owner clicks, he installs Lem in Codex in a terminal, so a fourth command becomes due.
   3. He clicks "Update to 0.4.38".
   4. Nothing installs, and the overlay says "The update did not run", with the release and the plan the update now takes, and shows the update with its four commands and a new button "Update to 0.4.38".
   - no test: the change leaves the confirm's POST and the recheck of `lem update` (`bound` in `src/lem/cli/update/attempt.py`) as they are; the builder of task 1 shows that the confirm still posts the release and the digest of the body in view
3. When an update is due and Lem cannot check some of the places where it is installed (Claude Code's file of installed plugins, Codex's plugin list, or both), the overlay names each check that failed, with its own reason and its own next step, shows the commands to run by hand, and shows no button "Update to NUMBER"; with one failed check, it names that one check and its next step.
   1. Lem's app is at 0.4.36, and the newest release is 0.4.37.
   2. Lem cannot read Claude Code's file of installed plugins, and `codex plugin list --json -m lem` gives no answer within 60 s.
   3. The owner clicks Update.
   4. The overlay shows the notes of 0.4.37, then one line for the Claude Code file and one line for the Codex list, each with what failed and what he does next.
   5. Under them it shows the commands to run by hand, and no button "Update to 0.4.37".
   6. When Lem's app is not installed with Homebrew, the overlay names both failed checks in the same way, above the steps to update such an app by hand.
   - no test: a missing list shows wrong words in the overlay and installs nothing, since no button shows while a list did not read, so no topic of `flow.topics` breaks silently; the builder shows each case with the body that the board's own code renders from stand-in installs; pictures in the task directory's `media/`: `c3-keg-before.png` and `c3-keg-after.png` (an app installed with Homebrew), and `c3-no-keg-before.png` and `c3-no-keg-after.png` (an app outside Homebrew)
4. When Lem can check every place where it is installed, the overlay shows: with an update due, the notes and the button "Update to NUMBER", or the steps by hand for an app outside Homebrew; with none due, "Lem is up to date". A Mac with no Codex has no Codex list to check, and that is no failed check.
   - no test: the change keeps behavior; the suite holds it, and the builder of task 2 shows the three bodies with stand-in installs; pictures in the task directory's `media/`, each the same before and after: `c4-keg-*.png` (the button), `c4-no-keg-*.png` (the steps by hand), `c4-current-*.png` (Lem is up to date) and `c4-no-codex-*.png` (no Codex, no failed check)
5. When another update, such as one started with `lem update` in a terminal, replaces the update this overlay started and showed, the overlay stops showing it, never shows the other update's steps or result as its own, starts nothing, says that it cannot show how its own update ended, and tells the owner that the board's notice shows where each install stands now; only while his own update has not yet shown any steps does the overlay keep saying "The update starts."
   1. On his phone, the owner clicks "Update to 0.4.38", and the overlay shows the steps of that update, A.
   2. The phone sleeps, and A ends.
   3. The owner runs `lem update` in a terminal, and its update B replaces A.
   4. The phone wakes, and the overlay asks the board how the update goes.
   5. The overlay says that another update replaced the one it showed, that it cannot show how that one ended, and that the board's notice shows where each install stands now; it does not say "The update starts." again.
   6. He closes the overlay: when an update is still due, the notice has its Update button, and a click on it shows the update as it is now, with its own button; when none is due, the notice offers no update.
   - no test: a wrong line in the overlay, and the overlay starts no step from it, so no topic of `flow.topics` breaks silently; the builder of task 1 shows the case, the first read before the record names the update, and a kept update the record no longer names, with the real controller and stand-in replies of the state; pictures in the task directory's `media/`: `c5-before.png` and `c5-after.png`, and `c5-visit-before.png` and `c5-visit-after.png` (a visit to another page of the board while the overlay follows the update)

## How it works

```mermaid
flowchart TD
  A["The owner clicks Update"] --> B["The overlay reads what the update takes"]
  B --> C{"Is it the latest open, with no update started since?"}
  C -->|"no"| D["The answer changes nothing"]
  C -->|"yes"| E{"Did every list read?"}
  E -->|"yes"| F["The notes and the button, or Lem is up to date"]
  E -->|"no"| G["Each list that did not read, its reason and its next step, and the steps by hand"]
```

## Tasks

1. **Only the latest read writes the overlay.** Serves criteria 1 and 2. In `tools/board-kit/controllers/update.js`, `load` writes the body when its `fetch` ends, whatever opened since: `open` calls `load` again when no attempt is followed, and the reply of the earlier call can end last. Give each read a number that `load`, `confirm` and the take-over of a kept attempt (`resume`) move on, and let a reply, its error too, write the body only while its number is still the newest; an earlier read may also be aborted, but the check of the number is the rule. Keep the fields that `confirm` posts. It sends `data-update-to` and `data-update-plan` of the body in view, and the `update-changed` path reads the body again with its note. Also serves criterion 5: today `show` draws "The update starts." at each read whose record names another attempt than the followed one (`run.attempt !== this.attempt`), so a later run of `lem update` in a terminal holds the overlay there. Mark when the overlay first sees its own attempt in the record; a later read whose record names another attempt (or none) clears the followed attempt and its kept copy (`forget`), keeps no reload due, and says that another update took the place of the one it showed, that it cannot show how that one ended (its record is gone), and that the board's notice shows where each install stands now, never the other run's steps or end. Keep the case before the first sight as it is: `held` in `src/lem/cli/update/command.py` writes the id into the lock, writes the record, then prints the id. A second call (`another`) can read the id from the lock and print it before `held` writes the record. Keep the kept attempt that the record no longer names after a full load (`restored`), the id `unknown`, the advice of an ended run and `load`'s words as they are. Rebuild `skills/lem/assets/vendor/board-app.js` with the command of `[built]` in `.lem/settings.toml`. Show each case of criterion 1 (a later success, a later error, a later answer after the confirm) and the confirm's POST of criterion 2 with the real controller module, a stand-in `fetch` whose two replies the check releases in the order it chooses, and a stand-in overlay page, all in the task directory; nothing on this machine's installs and no board of the owner's is touched. Files: `tools/board-kit/controllers/update.js`, `skills/lem/assets/vendor/board-app.js`. No tester: no criterion takes a test.
2. **Every list that did not read shows, also with an install behind.** Serves criteria 3 and 4. Today `planned` in `src/lem/app/update/offer.py` keeps only `found.unread[0]` in `Offer.unread`, `ready` in `src/lem/board/views/frame/update.py` writes that one refusal into the words over the steps by hand, and an app that is no keg takes `by_hand` with `NO_KEG` before the unread check, so no list shows there at all. Carry every refusal in the offer (`Offer` is built in memory and written to no record), and give the body of an install behind the same list of unread lists that `Unknown` uses (`unread_of`, `body.unread`, the `up-unread` list of `src/lem/board/templates/update_body.html`), above the steps by hand, for a keg app and for an app outside Homebrew, with no confirm while a list did not read. Keep the body of every case where all lists read. Read each user of `Offer.unread` and `planned` before the change (`src/lem/cli/update/attempt.py` refuses before it plans, on the first list that did not read; leave that as it is). Show criteria 3 and 4, a Mac with no `codex` program among them (`codex_of` in `src/lem/app/update/codex_facts.py` gives None there, and no failed check), with the HTML that `GET /api/update`'s code renders from built `Gathered` and `Release` values, no `codex` and no `claude` program run, in the task directory. Files: `src/lem/app/update/offer.py`, `src/lem/board/views/frame/update.py`, maybe `src/lem/board/inputs/update.py` and the template. No tester: no criterion takes a test.
3. **Remove the three backlog items** on the branch, with `git rm`: `docs/backlog/an-earlier-update-request-can-replace-the-answer-of-a-later-one.md`, `docs/backlog/the-overlay-names-only-the-first-list-that-did-not-read-when-an-install-is.md` and `docs/backlog/a-later-attempt-replaces-the-record-that-the-panel-follows.md`. The builder of task 2 does it in its last commit, once tasks 1 and 2 are shown.

## Decisions

- Criterion 5 and the third backlog item come from a maintainer's message in the task's Inbox thread, under the owner's backlog delegation: it is the same rule as criterion 1 ("Only the latest request may change the overlay"), for the reads of the update's state.
- Criterion 5 points to the board's notice, not to a click on Update (decision 10): when the other update brought every install to the newest release, the sidebar shows no Update button (`notice.kind == 'update'` in `src/lem/board/templates/sidebar.html`).
- A confirm whose answer is late is one more case of criterion 1, from a maintainer's check of task 1 in the task's Inbox thread: while a confirm's POST waits, a new open of Update keeps that confirm's disabled button and its body and reads nothing, so no second confirm can start and no late answer can take the place of a later attempt. A fresh builder of task 1 builds it with the line of criterion 5.
- A confirm that fails keeps its words for the next open, from a maintainer's check of task 1 in the task's Inbox thread: the failure shows on the body in view, a failed retry takes the place of the earlier line, and the next offer the owner sees carries those words once. A read that loses to a later one, fails or ends while the overlay is closed keeps the words for the next open. Before this change the next open read a fresh body with no such line.
- No new tests: both defects show wrong words in the overlay, and a stale button is refused by `lem update`'s recheck, so no topic of `flow.topics` and not the two-release rule breaks silently; rule 2 of the tester's rules gives them no test. Each builder shows its criteria with disposable stand-ins in the task directory.
- No documentation task: `docs/update.md`, "If a step stops", says that the update stops when Lem cannot read a plugin list and to use the commands on the board, which stays true; no page names how many lists the overlay shows.
- `lem update` in a terminal keeps its refusal on the first list that did not read: a refusal has one code, and the ask is about the overlay.

## What it will not verify

- A slow Codex list on the owner's Mac: the ask forbids a touch of this machine's installs, so stand-ins take its place.
- The overlay in the owner's own browser: the builders' check runs the real controller on a stand-in page.
