# Give the rules the last word

Status: in progress on `feat/checked-landings`. Start at db76db120. The owner approved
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
