# GitHub Issues Adapter

Connects `autonomous-dev` skill to GitHub Issues for fetching issues, creating sub-issues, and linking PRs.

## Setup

```bash
# Install GitHub CLI (if not already)
brew install gh

# Authenticate
gh auth login
```

No additional tools needed. `gh` ships with most dev environments.

## Commands Used by autonomous-dev

### Fetching Issues (Step 1: READ)

```bash
# View issue with full details
gh issue view 123 --json title,body,labels,assignees,milestone

# List issues assigned to you
gh issue list --assignee @me

# List issues by label
gh issue list --label "bug"
```

### Creating Sub-Issues (Step 4: TICKETS)

```bash
# Create sub-issue
gh issue create --title "Step 1: ..." --body "..." --label "sub-task"

# Reference parent in body
gh issue create --title "Step 1: ..." --body "Part of #123

## Description
..."
```

Note: GitHub Issues doesn't have native parent/child relationships. Use "Part of #123" in the body to link them.

### Linking PRs to Issues (Step 5: DISPATCH)

```bash
# PR body automatically closes the issue
gh pr create --title "..." --body "Closes #124

## Summary
..."
```

### Checking PR Status (Step 6: DONE)

```bash
# List PRs you created
gh pr list --author @me

# Check PR status
gh pr view 42 --json state,reviews,checks
```

## Mapping to autonomous-dev Pipeline

| autonomous-dev Step | GitHub Command |
|--------------------|----------------|
| READ | `gh issue view 123 --json title,body,labels` |
| TICKETS (create) | `gh issue create --title "..." --body "Part of #123"` |
| DISPATCH (branch) | `git checkout -b feature/issue-124` |
| FINISH (PR) | `gh pr create --body "Closes #124"` |
| DONE (check) | `gh pr list --author @me` |

## Differences from Linear

| Feature | GitHub Issues | Linear |
|---------|--------------|--------|
| Parent/child issues | Manual ("Part of #123") | Native `--parent` flag |
| Auto-branch naming | Manual | `linear issue start` auto-generates |
| Status updates | Manual labels | Automatic on `issue start` |
| CLI | `gh` (ships everywhere) | `linear` (brew install) |

## Example

```bash
# User says: "work on issue #123"

# Step 1: READ
gh issue view 123 --json title,body,labels

# Step 4: TICKETS
gh issue create --title "Step 1: Add validation" --body "Part of #123" --label "sub-task"
# -> #124 created
gh issue create --title "Step 2: Add tests" --body "Part of #123" --label "sub-task"
# -> #125 created

# Step 5: DISPATCH (for each sub-issue)
git checkout -b feature/issue-124
git worktree add .claude/worktrees/issue-124 feature/issue-124
# -> launch claude in new iTerm tab

# PR auto-closes the issue
gh pr create --title "Add validation" --body "Closes #124"
```
