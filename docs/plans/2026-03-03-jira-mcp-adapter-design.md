# Jira MCP Adapter Design

**Date**: 2026-03-03
**Status**: Approved

## Overview

A single-file Python MCP server that exposes 4 tools for the autonomous-dev skill to interact with Jira. Uses FastMCP + Jira REST API v3 + httpx. Auth via environment variables.

## Architecture

```
adapters/jira/
  server.py          <- MCP server (4 tools)
  requirements.txt   <- httpx, mcp[cli]
  README.md          <- setup + auth
  ADAPTER.md         <- mapping to autonomous-dev pipeline
```

Registration: `claude mcp add jira -- python /path/to/adapters/jira/server.py`

Auth: `JIRA_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` env vars.

## Tools

1. `fetch_issue(issue_key)` - GET /rest/api/3/issue/{key}
2. `create_sub_ticket(parent_key, title, description)` - POST /rest/api/3/issue
3. `transition_issue(issue_key, status)` - GET+POST /rest/api/3/issue/{key}/transitions
4. `link_pr(issue_key, pr_url)` - POST /rest/api/3/issue/{key}/remotelink

## Auto-Detection

Issue key format determines adapter:
- `#123` -> GitHub
- `ENG-123` (Linear workspace prefix) -> Linear
- `PROJ-123` (uppercase + dash + number) -> Jira MCP

## Decisions

- Approach A (4 focused tools) over Approach B (full Jira API) or C (wrapper)
- Python over TypeScript (matches user's stack, FastMCP is simpler)
- Env var auth over OAuth (simple, standard for Jira Cloud)
- Jira doesn't auto-create branches; git handles branching directly
