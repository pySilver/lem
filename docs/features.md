# A feature in parts

A feature is a large change in parts. Its branch, `feature/<name>`, starts from the base. Each part
is a task with its own checks, review and small pull request into that branch. The base gets
nothing until the end, when one pull request brings the whole feature as one squashed commit. No
release flag hides a part.

Lem proposes the parts when your request is large. You do not have to ask for them.

## Start a feature

Type your request as for any task. Lem reads its size from the code. A request is large when it has
two or more outcomes, and each outcome is one pull request that a reviewer reads in one sitting.
Lem then writes the criteria in one group for each part: in the interview, or by the lead for a
complete request such as a ticket. To ask for parts yourself, type `/lem new as a feature:` and your
request, or say "in parts".

1. The criteria page starts with the proposal, for example "This is large: three parts, each its
   own pull request into one branch."
2. The page shows one group for each part, in the order in which the parts get their turn. A last
   group, "The whole feature", holds the criteria that only the joined parts meet, when there are
   such criteria.
3. Your yes approves the criteria and the parts. Lem starts the parts, and you type no command.
4. To keep the work as one pull request, write the note "One pull request" with your yes. Lem
   makes one task with no parts, and no lead splits it later. The pull request shows your
   decision.

When you ask Lem to stop after the plan, you read one plan of the whole feature. Your Build then
starts the parts.

```markdown
### save-endpoint: the server saves an item (independent)

1. A saved item comes back from the server: item 17 saved by Ania is in her list.

### ios-save-button: the iOS app saves the item it shows (after save-endpoint)

2. The iOS app saves the item on its screen: a tap on Save adds item 17 to her list.

### android-saved-list: the Android app lists the saved items (after save-endpoint)

3. The Android app lists her saved items: item 17 is in the list after a refresh.

### The whole feature

4. An item saved on the iOS app shows on the Android app: item 17 shows on both.
```

Lem writes a mark at the end of each heading. The mark tells what the part waits for:

- `(independent)`: the part waits for no part, and starts at the split.
- `(after save-endpoint)`: the part waits for save-endpoint only, and starts when save-endpoint
  lands in `feature/<name>`. A part that needs two parts names the two, as
  `(after save-endpoint, ios-save-button)`, and waits for both.

A part waits only for the parts that its mark names. When several parts are ready, Lem gives them
their turns in the order of their headings. In the example, save-endpoint starts at the split.
When it lands, ios-save-button gets its turn first, then android-saved-list. Neither part waits
for the other.

A mark names only parts whose headings are above its own. Before Lem makes a branch or a task, it
refuses a mark that names a part below, a part that is not in the feature, or the part itself. The
refusal gives the heading, the name and the fix. The ask of a part is the words of its heading
without the mark.

An order that you give in your words, such as "the Android list after the iOS button", becomes a
mark: `(after ios-save-button)` in the heading of that part.

A heading with no mark is in criteria that you approved before Lem wrote marks. It waits for the
heading directly above it, and the first heading waits for no part.

## What Lem does

1. Lem cuts `feature/<name>` from the base and pushes it.
2. Lem opens one task for each part, with the criteria of its group and no second yes.
3. Each part goes to a pull request into `feature/<name>`. The merge agent merges it, or calls you.
   In an autonomous feature, you merge each part.
4. After each merge to the base, Lem merges the base into `feature/<name>` and runs the checks.
   This is a merge commit, never a rebase.

A feature of three parts has four merges: one for each part into `feature/<name>`, and one of
`feature/<name>` into the base. Only you merge `feature/<name>` into the base.

When a plan needs more than seven tasks after your yes, the lead splits the task into parts. It
asks you nothing and changes no word of your criteria. The pull request of the feature lists the
split, the mark of each part and the reason. When two parts cannot hold your criteria, for example one criterion that
needs eleven tasks, the task stays one pull request, and its first lines tell why.

To add a part, type `/lem new part of <name>:` and what the part does. It is a new task with its
own criteria for your yes.

## The end

After the last part ends, the session of the feature starts its end:

1. The [tester](flow.md#the-standard-track) writes the tests of the criteria of the whole feature
   that get a test. Then a builder writes the code that is missing. The tester's report shows what
   is missing. It names each test that fails on the branch, and each criterion with no test that
   the branch does not do yet.
2. The review reads the commits that no review of a part read, and each
   [careful](flow.md#careful) part. A careful part can affect what must never go wrong.
3. Lem opens the pull request of the feature into the base.
4. You approve it. The merge agent never merges a feature.

Lem refuses the merge while an open pull request goes into `feature/<name>`. When you drop a part,
the feature waits for you: type `start <name> now`, or `/lem drop <name>`. An autonomous feature
does not wait for you. Its session decides if the feature continues without that part, and
records the decision.

## Throw it away

Before the end, type `/lem drop <name>`. Each part that has not ended stops with it, and each pull
request stays open. Lem never deletes the branch. The answer gives the command for you:

```bash
git push origin --delete feature/<name>
```

After the end, ask for a revert in plain words, for example `/lem new revert <name>`. A task
reverts the one commit of the feature.

## A feature from a ticket

The feature keeps the ticket, and a part has no ticket. Lem keeps one comment on the ticket, with a
box for each part, and sets the box when the part lands. Lem writes the comment again from its
records each time. Whether Linear draws the boxes is untested.

## What GitHub does with the parts

- A workflow with `on: pull_request: branches: [main]` does not run on the pull request of a part.
  Add `'feature/**'` to its branches for your CI on the parts. The checks of Lem run on each part.
- When the head branch of a merged pull request goes, GitHub moves each open pull request into it
  onto the base. So Lem refuses the merge of a feature while a pull request goes into its branch.
- GitHub closes the open pull requests of a branch that you delete. Whether this closes a pull
  request of a part into `feature/<name>` is untested.
