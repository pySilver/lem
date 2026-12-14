# Start from a ticket

Type `/lem new ABC-12` for a Linear ticket or `/lem new 42` for a GitHub issue.
You can also give the ticket or issue address.

Lem uses the description as your request, or the title if the description is empty.
Lem ignores comments. If the description refers to a file or picture, tell Lem whether to include it.

Your team shares the [tracker settings](settings.md#tracker), tickets and pull requests.
Each developer has a board for the tasks on their computer.
Lem writes as the person who signed in. The last line of each comment names the task,
for example `lem: <task> landed`. Lem creates no tickets and copies no backlog items to tickets.

## Linear

1. Add the Linear MCP server for your user so that each worktree can use it.

    ```bash
    claude mcp add --transport http --scope user linear https://mcp.linear.app/mcp
    ```

2. Start a session. Type `/mcp` and select `linear`.
3. Sign in to Linear in the browser.
4. Check the connection with `claude mcp list`.

For a second workspace, add another server with a different name. Lem uses the server for your ticket’s team.

If your branch names or commit subjects show Linear keys, `/lem init` adds this table.
To set it yourself, add it to `.lem/settings.toml` and commit the file.

```toml
[tracker]
kind = "linear"
```

Type `/lem new ABC-12`. Lem uses the branch name from Linear.
For a completed, canceled or duplicate ticket, Lem asks if you want to repeat the work.

- At the start of the build, Lem moves the ticket to the team’s `started` status.
- When the task lands, Lem comments on the result and moves the ticket to `completed`.
  If a Linear automation already advanced the ticket, Lem keeps the later status.
- If you drop the task or it ends with an answer, Lem adds a comment. You decide whether to move the ticket.

## GitHub Issues

1. Install the [GitHub CLI](https://cli.github.com).
2. Run `gh auth login`. Check the account with `gh auth status`.
3. In the repository’s **Settings** on GitHub, open **General**. Turn on **Issues** under **Features**.

`/lem init` adds this table if issues are on, the repository has an issue and Lem found no Linear keys.
To set it yourself, put this table in `.lem/settings.toml` and commit the file.

```toml
[tracker]
kind = "github"
```

Type `/lem new 42` or `/lem new https://github.com/OWNER/REPO/issues/42`.
Use an issue from the repository that `origin` names. Lem refuses issues from other repositories.

- **Build**. Lem assigns an unassigned issue to the person who signed in to `gh`.
  It keeps existing assignees and tells you if someone else has the issue.
- **Pull request**. The line `Issue: #42` links the issue and the pull request.
- **Merge**. Lem comments with the change, pull request address and result, then closes the issue as completed.
- **No merge**. You drop the task, someone closes its pull request or Lem answers a question.
  Lem comments and removes only the assignee it added. The issue keeps its open or closed state.

## If you cannot start

- **Linear**. Check the workspace and follow [Linear’s connection steps](https://linear.app/docs/mcp).
- **GitHub Issues**. Say “check the GitHub tracker.” Lem checks the program, account, issues and `origin`.
  It gives a fix for each problem and writes nothing.
- **Closed issue**. Tell Lem whether you want to repeat the work. Only one task at a time can use an issue.
  A task keeps its issue after the merge. For new work on a reopened issue, type the request in your own words.
