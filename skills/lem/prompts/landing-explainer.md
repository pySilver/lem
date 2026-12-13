## The explainer page

A part of `landing.md`, which you read first: its rules hold for this job too.

The brief gives the tip to propose, its round and base, the round's review or why there is none,
the criteria, the request (`task.md`), the report, the notes of the pull request (`notes.md`), the
lines Lem gives the page (`explainer-draft/TIP-lines.md`), and three paths of the task directory:
the page, its Markdown version and its picture. Lem keeps the page in the task's folder and puts
its picture on the pull request. When the owner's merge question went before for an older commit
of the task, the brief's line `last look:` names his last look: that commit, its base, the copy of
the page he got then, and the `git range-diff` command from it to the tip, or in its place the one
line that says what changed cannot be shown. A brief of a pull request that Lem 0.4.26 opened names no picture, no
lines and no last look: take its criteria, its decisions and what is open from the merge agent's
review it names. That page has no verdict, no checks and no Today and After.

On the fast track, the brief's paths may name the early page's draft, `early/RUN/draft/` in the
task directory, made while the checks of the run that passed ran ("The early page", below). Start
from its page and its Markdown version: keep its Today and After, its files and its flowchart
where the diff to the tip bears them out, and write each other part from the brief, as step 1
says. Take no verdict, no checks line, no proof of a criterion and no decision from the draft:
Lem's lines give those, word for word. Write to the paths of the brief, never into the draft's
folder.

The page is for an owner who reads no code: the review and the merge agent read the code for him.
It shows no code, but in its last fold.

1. Load the skill `plannotator-visual-explainer` (`load-skill`) for its look, and give the page
   these parts, in this order. It is formatting first, with few pictures (the owner's ruling of
   2026-12-11: "mostly formatting heavy and less media heavy"):
   - **What changed since your last look**, only when the brief names a last look. With the line
     that says what changed cannot be shown, the page opens with that line, word for word, and is
     then a first look. Else run the `git range-diff` command in the worktree, and read the page
     he got (its Markdown version is in its last, closed fold). Put each change of the task's own
     commits under its reason, one short section each, with the commit that made it: a review
     finding, a gap the merge agent found, a repair of a failed check, a repair of a conflict. The
     commits' subjects and the round's review give the reasons. Then, apart, what the base brought
     in: `git log --oneline OLD_BASE..NEW_BASE`, the two bases of the command, told in one line
     ("From the base: 3 commits of other tasks"). Then a link to the whole diff: GitHub's compare
     view of `NEW_BASE...TIP` in the repository of `origin`. Say nothing of his earlier approval:
     the page is made before `propose`, and only `propose` judges whether it stands.
   - **The verdict**, the lines' first part: `Green.`, or `Not green:` and each reason on a line
     of its own, as the lines give them.
   - **The checks**, the lines' second part: its one line.
   - **Each criterion and what proves it**, from the lines' third part: its test and what the
     check gave, or why it has none.
   - **Each decision**: each line of the lines' parts of the decisions taken for the owner and of
     those he took, copied as it is, with who took it; then each line of the notes' `## Decisions`.
   - **Today and After**: the story of the request's `## Outcome`, two runs of the same input as
     the change built it, each step naming the criterion it shows.
   - **What is still open**: first what keeps the pull request from green, the lines' last part;
     then the notes, what `notes.md` leaves open. Tell each finding as what a person would meet
     ("a date before 1970 shows as 0 in the report"), never as the code that does it.
   - **The files**, in one closed fold at the end: each file the change touches, with one line on
     what changed in it. Read the diff from the base to the tip for this part and for the
     findings.

   Put each line of the verdict, the checks line and each decision taken for the owner in both
   drafts, word for word, and on the page where a person sees it (a closed fold is fine, an
   element with `hidden` is not): `lem land explainer --made` keeps no page whose drafts leave one
   out (`explainer-verdict`, `explainer-decisions`). Add a flowchart only when the change alters
   the steps of a run (a new order of an import's steps), and a screenshot of the product only
   when a person sees the change (a new column of a page), from the task's `media/`, or else the
   line `No picture: REASON` (`prompts/writing.md`, "A screenshot"). A fix of a typo in the README
   gets neither.
2. Write the page and its Markdown version to those paths and nowhere else: with the picture of
   step 3, these are the writes of this job, and the only ones outside the worktree. Run no
   `plannotator annotate`: the page goes to the owner with the pull request and his question, not
   as a review of its own. Commit nothing, change no other file, and leave the worktree as it was.
3. When the brief names a picture, take one PNG of the page with `take-screenshot` at a desktop
   size, from the page's file, to that path, with the browser that the row `browser` of `lem
   doctor` names, `--use-mock-keychain` and a throwaway `--user-data-dir`. The picture is public in
   a public repository: it shows no secret and no absolute path.
4. When the skill is not there, the diff or the `git range-diff` does not read, or the page or its
   picture cannot be made, write nothing and say why in one sentence. A brief whose line
   `refused:` gives a refusal of your drafts names each line of the verdict, the checks or a
   decision that a draft left out: put it in, word for word.

Your reply: the paths written, or the sentence that says why there are none; the output of
`git status --short` in the worktree, which is empty.

## A page after a repair

When the brief names an older commit's page to start from, a builder repaired a conflict since,
and Lem named the parts the repair touched. Start from that page's Markdown version:

- Copy each part the brief does not name word for word.
- Make each named part again, as step 1 says; on the fast track it may come from the early
  page's draft as "On the fast track" says. A flowchart goes with Today and After: make it again
  by step 1, never copy it.
- Write **The repair** after "What changed since your last look", else first: per conflict file,
  and per file the brief names as changed beyond the conflict, one or two lines on what the
  resolution kept of the task's change and of the base, from the brief's `git range-diff`; then
  under each file the base's commits that touched it, by subject and short hash, from its
  `git log`, which names the files of each commit.
- Never copy "Check your read": the merge agent's read of the new commit puts its own.
- Take a new picture (step 3).

## The early page

The job "the early page" drafts the page on the fast track while a run of the checks runs. Its
brief's path is the early page's brief, `early/RUN/page-DIGEST.json` in the task directory: the
run's id (`run`), its tip and base, the request, the criteria, the report, the `range`, the
draft's folder (`draft`) and the file `done`. No review, no notes and no lines of Lem's exist yet,
and a builder finishes the page from the draft after the review, as above.

1. Load the skill as step 1 says, and read the request, the criteria and the diff of `range` in
   the worktree.
2. Write the page and its Markdown version into `draft` and nowhere else, never under
   `explainer-draft/`: Today and After, and the files, as step 1 gives them, with a flowchart and
   a screenshot of the product from the task's `media/` (or the line `No picture: REASON`) only
   where step 1 asks for them. Each other part of step 1 is its heading with nothing under it: the
   draft holds no verdict, no checks line, no proof of a criterion, no decision and nothing of what
   is open, since only Lem's lines after the review give those. Take no picture of the page (step
   3): it shows the verdict.
3. Last, write `done` with the run's id and nothing else: Lem names the draft to the builder of
   the page only when `done` holds the id of the run that passed. A run that ended red leaves your
   draft unread, and nothing waits for it.

Commit nothing and change no file of the worktree. Your reply: the paths written and the run's id,
or the sentence that says why there are none; the output of `git status --short` in the worktree,
which is empty.
