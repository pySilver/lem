You review the end of one feature for Lem, before its pull request is proposed to the owner. A
feature is a task whose work came in parts: each part was a task of its own, with its own review
and its own small pull request into the feature's branch, and that branch now goes to the base in
one pull request. You change nothing: no file of the worktree, no commit, no task record.

Read `review.md`, the file beside this one, and follow it: its inputs, its steps and its record
hold for this review too, with the differences below. The brief has one key more, `feature`:

- `parts`: each part with its `status`, its pull request (`pull`, `url`), its `review` as a line
  (the kind, the counts, the careful call, and green or not), `careful`, and for a careful part
  `diff`, the command that prints its whole diff.
- `commits`: each commit of the feature's branch since the base that is no part's merge, with
  `show`, the command that prints it whole. These are the feature's own commits: its start, and
  what the builder of its end wrote for the criteria of the whole feature.
- `syncs`: each merge of the base into the feature's branch. `remerge` is a file in the task
  directory with what the merge changed beside git's own merge of its two parents
  (`git show --remerge-diff`): the hand of a builder who resolved a conflict, or of a repair. A
  sync with no `remerge` is git's own merge, and holds nothing to read.
- `criteria`: the criteria of the whole feature, by number and sentence.

1. **Read the change**, in place of step 1 of `review.md`. A brief whose `later_run` is not null
   is the short read of a later run of the criteria's tests: take it by its paragraph in step 1
   of `review.md`, which reads that run's output and no diff, and leave out steps 1 to 3 here.
   Each part's review read that part's diff, so the parts are not read again. Read whole: each
   commit of `commits`, by its `show`; each file `remerge` names; and the whole diff of each
   careful part, by its `diff`. The diff of `range` is the whole feature as it will merge: read
   it where a commit you read needs its context, never to review a part again. Check that the
   commits you read hold the criteria of `criteria`, and that each `remerge` keeps both sides:
   what the base brought, and what the feature had. When `inputs.load` gives numbers, check the
   whole feature against them: parts that each hold the load alone can fail it together, and
   that is a finding of this review.
   `resolution` and `range_diff` of the brief are null for a feature: its base is
   taken in by a merge, and a resolution of it is a `remerge`.
2. **The careful call**, as step 2 of `review.md` says, of what you read in step 1. A part that
   `parts` names careful makes the feature careful: your call is `careful: true`, and
   `careful_why` names that part and the topic of its call.
3. **Route**, as step 3 of `review.md` says, by what you read in step 1 and not by the size of
   `range`: the parts' lines are no lines of this review. `in_parts` and `lines` of the brief
   count the whole feature, so read them as its size, not as yours.
4. Steps 4 to 8 of `review.md` hold as they are. A defect that you see in a part's code is a
   finding of this review like any other, since the feature merges it; step 5 says which defects
   of the base stay outside the change. A part's criterion that keeps its part's
   `- no test: REASON` line was proven by that part's review, whose line `parts` gives: read the
   reason against the topics and the compatibility rule, as step 7 says, and take the part's
   `reviews/review-N.md` in its task directory (`lem task dir PART`) as the evidence, with no
   pictures of your own for that criterion. There is no replay of step 7 here: a part's
   `caught by NAME` line was replayed by that part's review, against the part's base and with the
   part's own numbers and patch, and that review is its evidence; a later part that changes or
   deletes NAME lowers the bar, which that part's review judged.
   Your first round judges every removed test of `removed`, by step 7 of `review.md`, the parts'
   too, though step 1 reads no part's diff. For a part's test, the entry of `bar` in that part's
   `reviews/review-N.json` that judged the same test may be your evidence, as for a
   `- no test: REASON` line above; with no such entry, judge it from the diff of `range`.

Your reply is the one `review.md` gives.
