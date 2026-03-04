"""Jira MCP Adapter for doc-to-pr.

A lightweight MCP server exposing 4 tools for the autonomous-dev skill:
  - fetch_issue: Get issue details
  - create_sub_ticket: Create subtask under parent
  - transition_issue: Move issue to new status
  - link_pr: Attach PR link to issue

Setup:
  export JIRA_URL="https://yourcompany.atlassian.net"
  export JIRA_EMAIL="you@company.com"
  export JIRA_API_TOKEN="your-api-token"
  claude mcp add jira -- python /path/to/server.py
"""

import json
import os
import sys
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("jira-adapter")

JIRA_URL = os.environ.get("JIRA_URL", "")
JIRA_EMAIL = os.environ.get("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.environ.get("JIRA_API_TOKEN", "")


def _check_config() -> str | None:
    """Return error message if config is missing, None if OK."""
    missing = []
    if not JIRA_URL:
        missing.append("JIRA_URL")
    if not JIRA_EMAIL:
        missing.append("JIRA_EMAIL")
    if not JIRA_API_TOKEN:
        missing.append("JIRA_API_TOKEN")
    if missing:
        return f"Missing environment variables: {', '.join(missing)}"
    return None


async def _jira_request(
    method: str,
    path: str,
    body: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Make an authenticated request to the Jira REST API."""
    config_error = _check_config()
    if config_error:
        return {"error": config_error}

    url = f"{JIRA_URL.rstrip('/')}/rest/api/3{path}"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    auth = (JIRA_EMAIL, JIRA_API_TOKEN)

    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method,
                url,
                headers=headers,
                auth=auth,
                json=body,
                timeout=30.0,
            )
            response.raise_for_status()
            if response.status_code == 204:
                return {"status": "success"}
            return response.json()
        except httpx.HTTPStatusError as e:
            error_body = e.response.text
            try:
                error_body = json.loads(error_body)
            except json.JSONDecodeError:
                pass
            return {"error": f"HTTP {e.response.status_code}", "details": error_body}
        except httpx.RequestError as e:
            return {"error": f"Request failed: {e}"}


@mcp.tool()
async def fetch_issue(issue_key: str) -> str:
    """Fetch Jira issue details including title, description, status, and subtasks.

    Args:
        issue_key: Jira issue key (e.g. PROJ-123)
    """
    data = await _jira_request(
        "GET",
        f"/issue/{issue_key}?fields=summary,description,status,priority,subtasks,labels,issuetype,parent",
    )

    if "error" in data:
        return json.dumps(data, indent=2)

    fields = data.get("fields", {})
    subtasks = [
        {
            "key": st.get("key"),
            "summary": st.get("fields", {}).get("summary"),
            "status": st.get("fields", {}).get("status", {}).get("name"),
        }
        for st in fields.get("subtasks", [])
    ]

    result = {
        "key": data.get("key"),
        "summary": fields.get("summary"),
        "description": _extract_text(fields.get("description")),
        "status": fields.get("status", {}).get("name"),
        "priority": fields.get("priority", {}).get("name"),
        "labels": fields.get("labels", []),
        "issue_type": fields.get("issuetype", {}).get("name"),
        "parent": fields.get("parent", {}).get("key") if fields.get("parent") else None,
        "subtasks": subtasks,
    }
    return json.dumps(result, indent=2)


@mcp.tool()
async def create_sub_ticket(
    parent_key: str,
    title: str,
    description: str,
) -> str:
    """Create a subtask under a parent Jira issue.

    Args:
        parent_key: Parent issue key (e.g. PROJ-123)
        title: Summary/title of the new subtask
        description: Description of the subtask
    """
    # First, get the parent to determine the project key
    parent_data = await _jira_request("GET", f"/issue/{parent_key}?fields=project")
    if "error" in parent_data:
        return json.dumps(parent_data, indent=2)

    project_key = parent_data.get("fields", {}).get("project", {}).get("key")
    if not project_key:
        return json.dumps({"error": f"Could not determine project from {parent_key}"})

    body = {
        "fields": {
            "project": {"key": project_key},
            "parent": {"key": parent_key},
            "summary": title,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}],
                    }
                ],
            },
            "issuetype": {"name": "Sub-task"},
        }
    }

    data = await _jira_request("POST", "/issue", body=body)

    if "error" in data:
        return json.dumps(data, indent=2)

    result = {
        "key": data.get("key"),
        "id": data.get("id"),
        "url": f"{JIRA_URL}/browse/{data.get('key')}",
        "summary": title,
    }
    return json.dumps(result, indent=2)


@mcp.tool()
async def transition_issue(issue_key: str, status: str) -> str:
    """Move a Jira issue to a new status (e.g. 'In Progress', 'Done').

    Args:
        issue_key: Jira issue key (e.g. PROJ-124)
        status: Target status name (e.g. 'In Progress', 'Done', 'To Do')
    """
    # Get available transitions
    transitions_data = await _jira_request("GET", f"/issue/{issue_key}/transitions")
    if "error" in transitions_data:
        return json.dumps(transitions_data, indent=2)

    transitions = transitions_data.get("transitions", [])
    available = {t["name"].lower(): t for t in transitions}

    # Find matching transition (case-insensitive)
    target = status.lower()
    match = available.get(target)

    if not match:
        return json.dumps({
            "error": f"Status '{status}' not available",
            "available_transitions": [t["name"] for t in transitions],
        }, indent=2)

    # Apply transition
    data = await _jira_request(
        "POST",
        f"/issue/{issue_key}/transitions",
        body={"transition": {"id": match["id"]}},
    )

    if "error" in data:
        return json.dumps(data, indent=2)

    return json.dumps({
        "key": issue_key,
        "status": match["name"],
        "message": f"Transitioned {issue_key} to '{match['name']}'",
    }, indent=2)


@mcp.tool()
async def link_pr(issue_key: str, pr_url: str) -> str:
    """Attach a pull request link to a Jira issue.

    Args:
        issue_key: Jira issue key (e.g. PROJ-124)
        pr_url: URL of the pull request (e.g. https://github.com/org/repo/pull/42)
    """
    body = {
        "object": {
            "url": pr_url,
            "title": f"PR: {pr_url.split('/')[-1]}",
            "icon": {
                "url16x16": "https://github.com/favicon.ico",
                "title": "GitHub PR",
            },
        },
        "relationship": "fixes",
    }

    data = await _jira_request(
        "POST",
        f"/issue/{issue_key}/remotelink",
        body=body,
    )

    if "error" in data:
        return json.dumps(data, indent=2)

    return json.dumps({
        "key": issue_key,
        "pr_url": pr_url,
        "message": f"Linked PR to {issue_key}",
    }, indent=2)


def _extract_text(description: Any) -> str:
    """Extract plain text from Jira's Atlassian Document Format (ADF)."""
    if description is None:
        return ""
    if isinstance(description, str):
        return description

    # ADF format: {"type": "doc", "content": [{"type": "paragraph", "content": [...]}]}
    texts = []

    def _walk(node: Any) -> None:
        if isinstance(node, dict):
            if node.get("type") == "text":
                texts.append(node.get("text", ""))
            for child in node.get("content", []):
                _walk(child)
        elif isinstance(node, list):
            for item in node:
                _walk(item)

    _walk(description)
    return "\n".join(texts)


if __name__ == "__main__":
    mcp.run()
