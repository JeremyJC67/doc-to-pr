# Jira Adapter

Connects `autonomous-dev` skill to Jira via MCP server. No CLI needed -- Claude Code calls the tools directly.

## Setup

```bash
pip install -r adapters/jira/requirements.txt
export JIRA_URL="https://yourcompany.atlassian.net"
export JIRA_EMAIL="you@company.com"
export JIRA_API_TOKEN="your-api-token"
claude mcp add jira -- python /path/to/adapters/jira/server.py
```

## Mapping to autonomous-dev Pipeline

| autonomous-dev Step | MCP Tool Call |
|--------------------|---------------|
| READ | `fetch_issue("PROJ-123")` |
| TICKETS (create) | `create_sub_ticket("PROJ-123", "Step 1: ...", "...")` |
| DISPATCH (start work) | `transition_issue("PROJ-124", "In Progress")` |
| DISPATCH (branch) | `git checkout -b feature/PROJ-124` (git, not MCP) |
| FINISH (link PR) | `link_pr("PROJ-124", "https://github.com/.../pull/42")` |
| FINISH (create PR) | `gh pr create` (GitHub CLI, not MCP) |

## Differences from CLI Adapters

| Feature | GitHub/Linear (CLI) | Jira (MCP) |
|---------|-------------------|------------|
| Transport | Shell commands via Bash | MCP tools (direct function calls) |
| Auth | CLI handles it | Env vars (JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN) |
| Branch creation | `linear issue start` auto-creates | Manual `git checkout -b` |
| PR linking | `Closes #123` in PR body | `link_pr()` adds remote link |
| Sub-issues | Native parent/child | Native subtask type |

## Auto-Detection

The autonomous-dev skill detects Jira issues by key format:
- Pattern: uppercase letters + dash + number (e.g. `PROJ-123`, `MYAPP-456`)
- This is distinct from GitHub (`#123`) and Linear (`ENG-123` with known workspace prefix)
