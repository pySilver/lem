# Resume the plan talk after the owner answers the reviewer's prompt

careful: yes. Two topics are in reach: "A decision that is the owner's is taken without him", since the trust of Codex's hooks is his and task 1 holds a task while the reviewer's agent waits for that answer, and must never answer it; and "A task's record is lost or wrong", since task 1 puts a hold on the task and lifts it, and changes when `lem session wait` ends for a hold.

## Acceptance criteria

Size: full, because the change adds a command that holds a task and reads a pane, changes when a wait ends, and changes four stage texts that the plan talk follows.

1. When the reviewer of a plan talk stops at its own agent's prompt that only the owner can answer, "Waits for you" (and his Inbox, when it is on) shows one row that names the task, the pane and the prompt, and Lem sends him no other notice about it while the row stands.
   1. The defender of keep-the-experts-answers opens the Codex reviewer in the right pane of the session "keep-the-experts-answers · plan talk".
   2. Codex shows its prompt "Hooks need review: 4 hooks are new or changed".
   3. "Waits for you" shows one row for keep-the-experts-answers: the reviewer waits at its agent's prompt "Hooks need review" in the right pane of "keep-the-experts-answers · plan talk", and the owner answers it there himself. With the Inbox on, the same row is a note in his Inbox.
   4. The lead writes no line about it, and Lem sends no status wake to the lead while the row stands.
2. After the owner answers the prompt and the reviewer is ready, the same talk goes on by itself, with no word from the owner to the defender or to the lead.
   1. At 08:21 the owner picks an option of the prompt in that right pane.
   2. The prompt's words leave the pane's screen.
   3. The row leaves "Waits for you", and the defender sends the reviewer its first message with the plan.
   4. The lead's wait goes on, and ends only when the talk ends.
3. While the reviewer's prompt waits for the owner, Lem does not answer it, hide it or replace the reviewer, and it changes no trust setting and no agent settings file, wherever that file is, the repository's own included.
4. A reviewer that is still working gets no row and the talk waits for it; a reviewer whose program closed loses its row and Lem starts it again in the same pane; and a prompt that still waits for the owner keeps its row for as long as it waits.
   1. A reviewer that works slowly and shows no prompt gets no row and no error, and the talk waits for it.
   2. A reviewer whose agent stopped loses its row, and the defender opens the same seat once more, as for any reviewer whose agent ended.
   3. A prompt that still waits keeps its row, however long it waits.
5. A task that has no plan review runs no new step, so nothing reads a terminal's screen or holds the task to wait for a reviewer's question.
6. When the night run waits on a task and that task stops to wait for the owner's answer, including a reviewer's question in its plan review, the night leaves that task and its branch as they are and moves to its next item.
7. The backlog report the-plan-talk-s-codex-reviewer-waits-for-hours-at-codex-s-prompt-on-new-or-changed-hooks.md is gone from the base after the merge.

## How it works

The defender's side of the talk, from the reviewer's open:

```mermaid
flowchart TD
  A["The defender opens the reviewer in the right pane"] --> B{"Does the pane show a prompt that only the owner answers?"}
  B -->|"no"| C["The talk goes on: a slow reviewer is no error"]
  B -->|"yes"| D["The task holds for the owner's step: one row in Waits for you"]
  D --> E["The defender waits in the background and types nothing"]
  E --> F{"What changed in the pane?"}
  F -->|"the prompt's words are gone"| G["The hold goes, and the defender sends the first message"]
  F -->|"the reviewer's agent stopped"| H["The hold goes, and the defender opens the same seat once more"]
  F -->|"nothing"| E
  H --> B
```

## Where the wait stopped (the evidence)

The three talks of 2026-12-21, read in the transcripts of their leads and their defenders:

1. Each defender opened the Codex reviewer (00:58Z, 01:46Z and 02:51Z), read "Hooks need review" on the right pane, marked its session waiting, wrote "answer it, then tell me here" in its own pane, and ended its turn, as `prompts/defender.md`, step 5, says: "go on when he says it is done".
2. Each lead's `lem session wait --until planned,held,blocked --companion ID --quiet talk-turns.md` ended on `quiet` every 45 minutes. Each lead read both screens, found no seat error, wrote the owner a line in its own pane, and waited again. Two leads then dropped `--quiet` to stop the empty wakes (keep-the-experts-answers at 03:14Z, show-the-original-criterion at 05:07Z). Lem's guard sent the lead of keep-each-merge-issue `lem: keep-each-merge-issue status` five times (04:01Z to 07:04Z), and each turn answered "Nothing has changed".
3. The owner answered the three prompts at about 07:21Z. Two reviewers were ready (`receiver: codex`). The reviewer of show-the-original-criterion had ended at the owner's answer and its pane showed a failed `codex resume`.
4. Nothing woke the defenders: their turns had ended, and a ready reviewer sends nothing. At 07:25:59Z a maintainer's session told each lead, each lead sent its defender agterm mail, and each talk went on at 07:26Z. The defender of show-the-original-criterion opened the same seat once more.

So the wait stopped at the defender, which waited for a word of the owner's that the stage asked for, and the owner learned of it in two panes of each task (the defender's and the lead's), with a new line from the lead at each wake. The 4 hooks are Lem's own Codex hooks (`hooks/codex.json`: two of SessionStart, one of UserPromptSubmit, one of PreToolUse), so Codex can ask again after an update of Lem.

## Rules and their places

- **Nothing of Lem types into the reviewer's pane while its agent's prompt waits, and nothing of Lem changes the agent's trust or settings.** Search: "session type", "type --stdin", "restart --pane", "tell(", "trust" in `src/lem` and `skills/lem`, one layer up (the defender's and the lead's texts that open the reviewer). Places:
  - `lem seat prompt` (task 1): reads the pane's screen and the session tree, and calls no verb of the terminal that writes into a pane.
  - `skills/lem/prompts/defender.md`, step 5; `skills/lem/stages/talk.md`, "A seat that fails"; `skills/lem/harness/claude-code/second-opinion.md`, step 2 (the bullet "Trust this folder?"); `skills/lem/harness/claude-code/owner-steps.md` (task 2).
- **A hold of the owner's step does not end a wait that names `blocked`, and stops the quiet end of a wait while it stands.** Search: "hold_word", "--until", "blocked" in `src/lem/app/sessions` and `src/lem/cli/session`, and each `lem session wait ... --until` of the stage texts. Places:
  - `hold_word` of `src/lem/app/sessions/waits.py`, `HOLDS` of `src/lem/cli/session/wait.py`, `quiet_end` of `src/lem/app/sessions/wait_ends.py` (task 1).
  - `skills/lem/stages/plan.md`, step 4.3, and `skills/lem/harness/claude-code/plan-talk.md`, step 2 (the lead's wait, which keeps its words); `skills/lem/stages/night.md`, step 4 (the night's wait, which adds `step`) (task 2).
  - `skills/lem/stages/land-repair.md` (`--until landed,dropped,answered`) and `skills/lem/stages/brainstorm.md` (`--event decision`) name no hold, and stay.

## Tasks

1. **The command and the wait** (tests after: the new module's shape decides where its cases belong). Serves criteria 1 to 5.
   - `lem seat prompt SLUG reviewer --said "WORDS"`, run in the pair's session: it reads the right pane's visible screen through a new read-only verb of the terminal port (`ports/terminal.py`, `adapters/terminal_agterm.py` or `adapters/agterm_sessions.py`: `agtermctl session text --target SESSION --pane right`, with no `--all`, so a prompt left in the scrollback counts as gone). It refuses with no split, with a role other than `reviewer`, and when the screen does not show WORDS (nothing to wait for).
   - It puts the hold of the owner's step with `waits_for.of_step`'s opening (`model/landing/waits_for.py`), so the existing row of "Waits for you" (`model/owner/held.blocked_rows`) and its Inbox note (`addons/inbox/source.kept`) carry it. The `why` names the prompt's words, the right pane and the pair's session by its name in the tree; the fix names his answer in that pane and that the talk goes on by itself. A task that holds another hold already keeps it (`waits_for.put`), and the command then refuses.
   - It looks every 10 seconds (a guess, as `lem session wait`) and ends at the first of: WORDS gone from the screen (`ready`), the right pane's agent gone (`gone`, by `agents.agent_runs` on the split's foreground), or the task's hold no longer the one it put (`cleared`, and it lifts nothing). On `ready` and `gone` it lifts its own hold with a move to the task's status, a line that says why, and the journal entry of that move. A look at a terminal that does not answer is taken again at the next look.
   - `lem session wait`: `hold_word` gives `step` for a hold of the owner's step (`waits_for.step_of`), `step` joins `HOLDS`, and `quiet_end` gives no end while such a hold stands.
   - Files: `src/lem/cli/seat/prompt.py` (new), `src/lem/cli/seat/verbs.py`, an app module for the hold and the looks under `src/lem/app/seats/` or `src/lem/app/sessions/`, `src/lem/ports/terminal.py` and its agterm adapter, `src/lem/app/sessions/waits.py`, `src/lem/app/sessions/wait_ends.py`, `src/lem/cli/session/wait.py`.
   - The case that proves it: a unit case on a stand-in terminal whose right pane shows "Hooks need review" and then a Codex screen, and one whose split has no agent.
2. **The texts and the report** (no tests: stage texts). Serves criteria 1 to 7.
   - `skills/lem/prompts/defender.md`, step 5: a prompt of the reviewer's agent that only the owner answers is no step that waits for his word in this pane: mark this session as waiting (`mark-waiting`), run `lem seat prompt SLUG reviewer --said "WORDS"` with `run-in-background`, and say its hold's line once; its end wakes the defender, which takes `ready` (read the pane and send the first message), `gone` (the same seat once more, `second-opinion`) or `cleared` (read the screen again). A step that the defender's own agent refuses keeps the old rule.
   - `skills/lem/stages/talk.md`, a bullet beside "A seat that fails": the reviewer's prompt, which is no seat that fails and gets no stand-in.
   - `skills/lem/harness/claude-code/second-opinion.md`, step 2: the bullet "Trust this folder?" names every prompt of the reviewer's agent that only the owner answers, "Hooks need review" too, and the command above; and the three cases of criterion 4 beside "A slow reviewer is no error".
   - `skills/lem/harness/claude-code/owner-steps.md`: a bullet for the review of hooks of Codex, kept in his Codex configuration.
   - `skills/lem/stages/plan.md`, step 4.3: the lead's wait does not end while the reviewer waits at its prompt, and the lead writes no line about it.
   - `skills/lem/stages/night.md`, step 4: `step` joins the night's `--until`.
   - `docs/backlog/the-plan-talk-s-codex-reviewer-waits-for-hours-at-codex-s-prompt-on-new-or-changed-hooks.md`: removed with `git rm`.

## Decisions

- **The notice is the hold of the owner's step, not an ask.** `lem ask put` refuses every ask in an autonomous task, and the hold's row and Inbox note already reach him in one place in every task (`model/owner/held.blocked_rows`, `addons/inbox/source.kept`). A hold also keeps Lem's guard from the task (`SKILL.md`, "The board's server"), which removes the five status wakes of keep-each-merge-issue.
- **The defender waits, by a read of the pane's visible screen.** The defender is the agent whose turn the evidence shows stuck, and the pane's screen is the one place that shows the prompt. The mailbox's `receiver` read `none` both at the prompt and after the reviewer ended (show-the-original-criterion, 02:51Z and 07:27Z), so it cannot tell the two apart; the screen and the split's foreground can.
- **A hold of the owner's step is `step` to `lem session wait`, not `blocked`.** With `blocked`, the lead's wait would end and the lead would close the pair (`stages/plan.md`, step 4.3), which ends the talk the owner is about to free. No stage text waits with `--until blocked` for a step hold but the night's, which adds `step`.
- **No quiet end while the step hold stands.** The 45-minute end only woke the leads to read screens that showed the same prompt (eight empty wakes in the three tasks), and the row tells the owner already.

- **An answer that closes the reviewer brings it back once.** When the owner's pick ends Codex (show-the-original-criterion, 07:27Z), `lem seat prompt` ends `gone`, and the defender opens the same seat once more, as `second-opinion` says for any agent that ended; when the prompt shows again (he declined the trust), the row comes back for his answer, and after a second end the defender marks its session waiting and says it in one line, as today. The personas asked whether they would see the same question twice (decision 11): at most twice, and only when his own answer closed the reviewer.

## What it will not verify

A real Codex prompt: the checks use stand-ins only, with no change to real settings, sessions or trust. What Codex does after the option that refuses the hooks: the plan reads only whether the prompt's words left the screen and whether the agent still runs, and each of those ends is handled. A defender on Codex stays "not run yet".
