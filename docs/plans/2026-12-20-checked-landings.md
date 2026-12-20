# Give the rules the last word

Status: implemented locally on `feat/checked-landings`, from db76db120. The owner approved
the direction on December 20. [The article](https://claude.dev/blog/rethinking-claude-code-best-practices/)
is the default. A reproducible failure is enough to start. A timed comparison is optional.

## What changes on a small fix

One criterion, one builder and one independent review. The page can start with the checks.
Keep the pre-publication check of each outgoing commit. PR 451 had a private path in an
earlier commit that the final diff omitted. Give a clear defect back to the builder once.
Keep the owner's word, a full review for a careful change and the stop on the third round.

## Order and proof

1. Check a fresh clone on Ubuntu. Run the full suite on macOS with the same merge revision.
   Test the remote Stop hook with a pass, a failure and the last try. A local turn skips it.
2. Run each worker with its own limits. Keep the queue outside the test. On a Mac with no
   Codex on PATH, check a passing and a failing command and a refused write outside the tree.
   A task and its Inbox stay on their original Mac. An independent job can use a separate clone.
3. Check each outgoing commit, message and PR text before the push. Check the agreed tests
   against their original contents through the last repair. A deleted or skipped case needs review.
4. Ask a reader for evidence, then let the same rule serve the CLI, server and board. Check an
   ordinary change, a repair, a moved base, an absent read and an owner hold. Keep older records.
5. Limit unattended merges to changes with an independent, reproducible check of intent.
   Prove an exact repair. Refuse a different destination, extra edit, absent proof, stale tip,
   owner hold, careful change or a failed check. The task cannot grant itself that exception.
6. Make a release through a version PR before the switch to a protected main. Have the script
   verify the checked parent and tree and tag the actual merge. Test recovery from a lost reply.
   Require current checks on GitHub after this route works. A direct push would then fail.
7. Update the guides with the behavior they describe. Check the built pages on phone, tablet
   and desktop. Keep the user's own settings and every other project's choices with their owner.

The Mac mini can run isolated work without a copy of the owner's personal configuration.
The release command, the protection of main and the check of the published site are separate
from the local proofs. A passing local case never counts as a GitHub refusal.

## What we built

- 101a1d18c through 7b179402f and 93552e134 check logins by role and keep explicit choices.
  The trial on a second Mac found a reviewer with no login and a merger that lost its login.
- 081a4aaf3, c1c73bf35 and c9936d823 keep replies with their questions, protect earlier tests
  and give a refused test command back to the session. The session takes a place in the queue.
  On macOS the test can run in its own sandbox even when the developer has no Codex.
- 9462daba2, 896cc710f and cdabbbdce put the portable checks in the remote Stop hook and
  on every PR. The full job tests the proposed merge on macOS. A local turn skips the hook.
- ac666183b checks outgoing history. 1359806d9 keeps the agreed files and test commands,
  opens the fast draft and lets one complete read cover that same change. A repair that
  changes what the reader checked requires another read.
- d1d7615ce narrows the exception for autonomous work to one case correction in a link.
  The base must already permit it. Lem's own project leaves that switch off.
- 11f9136d4 updates the site and guides. 5a4078ba5 brings in the version PR. The proof in
  8ffae346f checks both the head's parent and the merge on main. A later docs merge can
  follow an untagged release. A merge to another branch cannot supply the tag.

Keep the live task on the Mac that owns its record and receives its replies. A fresh clone
can run independent work. Ask for the first acceptance tests on an owner-led setup task.
An unattended task cannot supply that answer. Its criteria and approval keep their source.
