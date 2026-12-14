# A feature in parts

Type your request as usual. To ask for parts, say “in parts” or type
`/lem new as a feature:` followed by your request.

## Start a feature

Lem can propose a split if you ask for two or more results that agents can review separately.
Each part gets a task and a pull request into `feature/<name>`.
Only the final pull request brings the whole change to the base, as one squashed commit.

Read the proposal at the top of the criteria page. Check each group and the order of the parts.
**The whole feature** gives the criteria that need several parts together.

- **Yes** approves the criteria and the split. Lem starts the parts without another question.
- To keep one task, write “One pull request” in your note with **Yes**.
  Lem records your choice on the pull request. No later plan can split that task.
- If you asked for the plan first, read one plan for the whole feature. **Build** starts the parts.

After you approve the criteria, Lem can also split a plan that needs more than seven tasks.
Lem keeps your criteria and asks no more questions about the split. The pull request lists the parts and explains the split.
If the criteria cannot fit into separate parts, you see why Lem kept one task.

## Order the parts

In this illustration, the server must save an item before the apps can use it.

1. **save-endpoint** `(independent)` starts at the split.
2. **ios-save-button** `(after save-endpoint)` waits for the server part to land.
3. **android-saved-list** `(after save-endpoint)` waits for the same part.

Lem starts the iOS part first. The Android part can start before the iOS part ends.
To change the order, say “the Android list after the iOS button.”

A part with `(after save-endpoint, ios-save-button)` waits for both parts.
Without a mark, a part waits for the part above it.

To add a part, type `/lem new part of <name>:` and what the part does.
Approve the new part’s own criteria.

## What Lem does

Each part gets its own checks and review. The [merge agent](merge.md#the-merge-review)
merges the part or calls you. In an autonomous feature, you merge each part.

Lem merges new commits of the base into the feature branch and runs the checks again.
A GitHub workflow that selects only `main` skips the parts. Add `'feature/**'` to its
pull request branches if you want CI on each part.

For a [feature from a ticket](tickets.md), the feature keeps the ticket.
Lem updates one comment and checks the box for each part that lands.

## The end

Lem tests the whole feature against your criteria and completes any work the parts left unfinished.
The final review covers each [careful](flow.md#careful) part and commits that had no review.
Only you merge the feature into the base. Lem refuses that merge while a pull request into
`feature/<name>` stays open.

## If you stop the work

- **Drop one part**. Type `start <name> now` to continue without it or `/lem drop <name>` to stop.
  An autonomous feature decides whether to continue and records why.
- **Drop the feature**. Before the final merge, type `/lem drop <name>`.
  This stops every unfinished part. The pull requests stay open and the branch stays.
  Check the open pull requests before you delete the remote branch. To delete it, use the command Lem gives.

    ```bash
    git push origin --delete feature/<name>
    ```

- **After the final merge**, type `/lem new revert <name>` to undo the feature’s one commit.
