## The removal of the task's item

A part of `landing.md`, which you read first: its rules hold for this job too.

The brief gives the path of the backlog item the task was started from, as `lem land propose`
named it: the task's record holds that item, and its approved criteria cover the item's whole
work, so the task did that work, and its branch removes the item, so that the merge takes it off
the base and off the board.

1. Remove it in a commit of its own: `git -C WORKTREE rm -q -- PATH`, then `git -C WORKTREE
   commit -m MESSAGE -- PATH`, the message in the project's form, else `docs(backlog): the item of
   SLUG is done`. It is the one item a builder of the landing deletes: an item filed in this
   landing that the owner does not want stays, with `worth: no` and his reason in it, his own
   word.
2. Search the repository's durable documents for the path. A sentence that names the item as open
   is one the removal makes false: correct it in the same commit, and say so in your reply, since
   the review then reads that change. Change nothing else.

Your reply: the commit, by subject; the sentences you corrected, or none; the tip (`git rev-parse
HEAD`); the output of `git status --short`.
