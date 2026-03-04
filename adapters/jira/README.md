# Jira MCP Adapter

Connects the `autonomous-dev` skill to Jira via MCP (Model Context Protocol). Claude Code calls these tools directly -- no CLI needed.

## Setup

### 1. Install dependencies

```bash
cd adapters/jira
pip install -r requirements.txt
```

### 2. Set environment variables

Get your API token from [Atlassian API tokens](https://id.atlassian.com/manage-profile/security/api-tokens).

```bash
export JIRA_URL="https://yourcompany.atlassian.net"
export JIRA_EMAIL="you@company.com"
export JIRA_API_TOKEN="your-api-token"
```

Add these to your shell profile (`~/.zshrc`, `~/.bashrc`) to persist across sessions.

### 3. Register with Claude Code

```bash
claude mcp add jira -- python /path/to/doc-to-pr/adapters/jira/server.py
```

### 4. Verify

Restart Claude Code and ask: "Fetch Jira issue PROJ-123"

Claude will call `fetch_issue("PROJ-123")` via the MCP server.

## Tools

| Tool | What it does | Jira API |
|------|-------------|----------|
| `fetch_issue(issue_key)` | Get issue details (title, description, status, subtasks) | GET /rest/api/3/issue/{key} |
| `create_sub_ticket(parent_key, title, description)` | Create subtask under parent | POST /rest/api/3/issue |
| `transition_issue(issue_key, status)` | Move issue to new status | POST /rest/api/3/issue/{key}/transitions |
| `link_pr(issue_key, pr_url)` | Attach PR link to issue | POST /rest/api/3/issue/{key}/remotelink |

## How autonomous-dev Uses It

When you say "work on PROJ-123":

1. **READ**: `fetch_issue("PROJ-123")` -- gets issue context
2. **TICKETS**: `create_sub_ticket("PROJ-123", "Step 1: ...", "...")` -- creates subtasks
3. **DISPATCH**: `transition_issue("PROJ-124", "In Progress")` + `git checkout -b feature/PROJ-124`
4. **FINISH**: `link_pr("PROJ-124", "https://github.com/.../pull/42")` + `gh pr create`

## Troubleshooting

| Problem | Fix |
|---------|-----|
| "Missing environment variables" | Set JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN |
| "HTTP 401" | Check API token is valid, email matches |
| "HTTP 403" | Check you have permissions on the Jira project |
| "Status not available" | Run `transition_issue` -- it shows available transitions |
| "Sub-task type not found" | Your Jira project may use a different subtask type name |
