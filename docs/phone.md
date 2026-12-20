# The board on your phone

Open [the board](board.md) on your phone to see what waits for you.
Answer questions in the [Plannotator Inbox](#answer-from-the-inbox).

## Set it up one time

1. Install [Tailscale](https://tailscale.com) on your computer and phone.
2. Sign in to both with the same account. Only your Tailscale account has access to the board.
3. In the Tailscale admin console, turn on MagicDNS and HTTPS.
4. Type `/lem serve tailscale` in Claude Code or `$lem serve tailscale` in Codex.
   This opens a second port for the board, 4537 by default.
5. On your phone, open the `tailscale` address that Lem gives.
6. In the browser’s share menu, select **Add to Home Screen**.
7. Open Lem from the Home Screen. Select **Waits for you**.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/phone-dark.png">
  <img src="assets/screens/phone-light.png" alt="The Waits for you column on a phone shows a breaker, changed criteria and a merge." width="390" height="844">
</picture>

*The board shows demo data.*

## Answer from the Inbox

The board cannot accept your answers. Its [**Update** button](update.md#from-the-board) updates Lem on the Mac after you confirm.

Set up the [Plannotator Inbox](https://plannotator.ai/docs/reference/inbox/) with its own
Tailscale address. Start the Inbox before the task sessions. For Claude Code, turn on the
[Plannotator plugin](install.md#required) first. A session you started earlier can miss your
reply until its next start or wake-up.

The Inbox sends notifications. From the board row or task page, open the thread with your task’s name.

- **[Mockup](when-lem-needs-you.md#a-mockup-to-try)**. Answer only on the open mockup card.
  If you select **Copy choices**, paste the note into your reply on that card.
- **Criteria**. Lem attaches the mockup you approved.
  To change a choice, paste the change in a note on the criteria. Choose **No**.

For other questions, you can also type your reply in the task’s session.
This removes the question from the Inbox. Lem takes the first answer after it asks.
A reply such as “busy” counts as an answer. It cannot change the task to
[autonomous](when-lem-needs-you.md#an-autonomous-task).

- **Questions**. Read the case, options and costs. Open the attached explainer page if the message has one.
  Lines and criteria can move to the Inbox [when you leave the Mac](when-lem-needs-you.md#when-you-leave-the-mac).
  They stay there when you return.
- **A stop or a plan**. [Choose what happens next](when-lem-needs-you.md#how-a-task-asks-you).
  A breaker includes its explainer page. A plan comes without one.
- **A merge**. Read why the merge is yours, the reasons for **not green** and any note about a new base.
  Check the review, explainer page and pictures. A `Missing:` line tells you what Lem could not send and why.
  **Merge** approves [the commit in the question](merge.md#merge-it).
  **Repair** starts [a repair](merge.md#repair-it) of that commit. **Not now** leaves it open.
- **Proposals**. Open the [repository review](night.md#the-review) or [scan review](scan.md#the-review-of-the-scan).
  Choose **Keep** or **Drop** for up to five findings. Only **Keep** adds an item to **Backlog**.

## Commands

In Codex, type `$lem` in place of `/lem`.

- `/lem serve` gives the board’s address and starts the server if necessary.
- `/lem serve tailscale off` closes access to the board through Tailscale.
  Inbox messages then show `/lem serve tailscale` in place of the board link.
- `/lem serve join HOST[:PORT]` adds [another computer](board.md#two-computers-one-address).
  `/lem serve leave HOST` removes it.

## If you cannot open the board or answer

- **Board unavailable**. Wake the computer. After a remote login without an agent session, run `lem serve ensure`.
  To restart the server at the same address, type `/lem serve restart`. Wait for any merge to end first.
- **Board on the Mac only**. If Tailscale is off on your Mac, the phone cannot open the board. The Mac can still open it.
  Connect Tailscale on the Mac. The next agent session opens the board to the phone again. To open it now, type `/lem serve tailscale`.
- **No Inbox link**. Read the reason on the task page. A line or criteria can still wait at the Mac.
  For a question before the task exists, answer in the session the row names.
- **No session**. Use **Open a session at the Mac** on the task page.
- **Inbox unavailable**. Run `lem doctor`. If your Inbox has no Tailscale address, you need Cloudflare Access to open it on your phone.
  Lem can still send messages to the Inbox while it runs on your Mac.
