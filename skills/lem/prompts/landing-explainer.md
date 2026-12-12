## The explainer page

A part of `landing.md`, which you read first: its rules hold for this job too.

The brief gives the tip to propose, its round and base, the round's review or why there is none,
the criteria, the report, the notes of the pull request (`notes.md`), the lines Lem gives the page
(`explainer-draft/TIP-lines.md`), and three paths of the task directory: the page, its Markdown
version and its picture. Lem keeps the page in the task's folder and puts its picture on the pull
request. When the owner's merge question went before for an older commit of the task, the brief's
line `last look:` names his last look: that commit, its base, the copy of the page he got then, and
the `git range-diff` command from it to the tip, or in its place the one line that says what
changed cannot be shown. A brief of a pull request that Lem 0.4.26 opened names no picture, no
lines and no last look: take its criteria, its decisions and what is open from the merge agent's
review it names.

The page is for an owner who reads no code: the review and the merge agent read the code for him.
It shows no code, but in its last fold.

1. Load the skill `plannotator-visual-explainer` (`load-skill`) for its look, and give the page
   these parts, in this order:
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
   - **Each criterion and what proves it**, from the first part of the lines: its test and what
     the check gave, or why it has none.
   - **Each decision taken for the owner**: each line of the lines' second part, copied as it is,
     with who took it. Put each in both drafts, and on the page where a person sees it (a closed
     fold is fine, an element with `hidden` is not): `lem land explainer --made` keeps no page
     whose drafts leave one out (`explainer-decisions`).
   - **What is still open**: first what keeps the pull request from green, the lines' third part;
     then the notes, what `notes.md` leaves open. Tell each finding as what a person would meet
     ("a date before 1970 shows as 0 in the report"), never as the code that does it.
   - **The files**, in one closed fold at the end: each file the change touches, with one line on
     what changed in it. Read the diff from the base to the tip for this part and for the
     findings.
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
   `refused:` gives a refusal of your drafts names each decision a draft left out: put it in.

Your reply: the paths written, or the sentence that says why there are none; the output of
`git status --short` in the worktree, which is empty.
