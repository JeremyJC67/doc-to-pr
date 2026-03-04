# doc-to-pr

Autonomous dev workflow for Claude Code: give it a doc or issue, get back pull requests.

```
Doc / Issue / Spec
    |
    +-> Analyze (brainstorm requirements)
    +-> Plan (break into steps)
    +-> Create tickets (GitHub Issues, Linear, or Jira)
    +-> Implement each ticket in parallel
    |     +-> isolated git worktree
    |     +-> separate iTerm tab
    |     +-> autonomous until done
    +-> PR for each ticket
    +-> Code review
```

One input. Zero interruptions. Multiple PRs.

## Install

Copy the skills into your Claude Code config:

```bash
# Clone
git clone https://github.com/JeremyJC67/doc-to-pr.git

# Copy skills
cp -r doc-to-pr/skills/autonomous-dev ~/.claude/skills/
cp -r doc-to-pr/skills/pr-review ~/.claude/skills/

# Restart Claude Code
```

### Prerequisites

- [Claude Code](https://github.com/anthropics/claude-code) installed
- [Superpowers plugin](https://github.com/anthropics/claude-code) -- provides brainstorming, writing-plans, git worktrees
- [Ralph-loop plugin](https://github.com/anthropics/claude-code) (optional) -- keeps Claude running until task is done
- `gh` CLI for GitHub, `linear` CLI for Linear, or Jira MCP adapter

### Recommended: Wildcard Permissions

Add to your project's `.claude/settings.local.json` to prevent permission prompts:

```json
{
  "permissions": {
    "allow": [
      "Bash(git:*)",
      "Bash(gh:*)",
      "Bash(linear:*)",
      "Bash(pdm:*)",
      "Bash(npm:*)",
      "Bash(ls:*)",
      "Bash(mkdir:*)",
      "Bash(cat:*)",
      "Bash(test:*)",
      "Bash(rm:*)"
    ]
  }
}
```

## Usage

### From a doc or spec

```
implement this doc: path/to/feedback.md
```

### From a GitHub Issue

```
work on issue #123
```

### From a Linear ticket

```
work on ENG-123
```

### From a description

```
Build a user authentication system with JWT tokens and refresh flow
```

That's it. Claude reads the input, plans, creates tickets, and implements each one in parallel.

## How It Works

### autonomous-dev skill

The core orchestrator. Takes any input and runs the full pipeline:

1. **READ** -- reads your doc/issue
2. **ANALYZE** -- invokes `superpowers:brainstorming` with full content
3. **PLAN** -- invokes `superpowers:writing-plans` to break into steps
4. **REVIEW** -- shows you the proposed tickets (only permission gate)
5. **DISPATCH** -- for each ticket, opens an iTerm tab with its own Claude session + git worktree
6. **DONE** -- reports PR links

For small tasks (single PR), it skips steps 3-5 and goes directly to implementation.

### pr-review skill

Automated code review after PRs are created:

1. Fetches PR diff and linked issue
2. Runs tests, lint, type checks
3. Reviews code for quality issues
4. Posts review comments on the PR
5. Approves or requests changes

### Adapters

Adapters map the generic pipeline to specific tools:

- **GitHub Issues** (`adapters/github/`) -- uses `gh` CLI
- **Linear** (`adapters/linear/`) -- uses `linear` CLI
- **Jira** (`adapters/jira/`) -- uses MCP server (Python, 4 tools)

Adding a new adapter (Notion, Slack, etc.) means mapping 4 operations: fetch issue, create sub-issue, create branch, link PR. CLI adapters use Bash commands; MCP adapters expose tools directly to Claude.

## Architecture

```
+------------------+
|  autonomous-dev  |  <- Your custom skill (the recipe)
+------------------+
        |
        v
+------------------+
|   superpowers    |  <- Plugin skills (the kitchen tools)
|  - brainstorming |
|  - writing-plans |
|  - git worktrees |
|  - finishing-dev |
+------------------+
        |
        v
+------------------+
|   ralph-loop     |  <- Plugin (the chef that doesn't quit)
+------------------+
        |
        v
+------------------+     +------------------+
|  GitHub adapter  | OR  |  Linear adapter   |
+------------------+     +------------------+
```

The skills are the recipe. Superpowers are the kitchen tools. Ralph-loop is the chef that doesn't stop until the meal is done.

## Parallel Execution

Each ticket runs in its own iTerm tab with its own git worktree:

```
Tab 1 (orchestrator): monitoring progress
Tab 2: Claude implementing ticket #1 in worktree/ticket-1
Tab 3: Claude implementing ticket #2 in worktree/ticket-2
Tab 4: Claude implementing ticket #3 in worktree/ticket-3
```

All tabs run in parallel. You watch. PRs appear when done.

## Adding New Adapters

Want to support Jira, Notion, Slack, or another tool? Create an adapter:

```
adapters/jira/ADAPTER.md
```

An adapter maps 4 operations:

| Operation | What it does |
|-----------|-------------|
| FETCH | Get issue details as JSON |
| CREATE | Create sub-ticket linked to parent |
| BRANCH | Create a branch linked to the ticket |
| LINK | Connect PR to ticket (auto-close) |

See `adapters/github/ADAPTER.md` for the pattern.

## Contributing

1. Fork the repo
2. Add your adapter, improve a skill, or fix a bug
3. Submit a PR

Contributions for Jira, Notion, Slack, and Confluence adapters are especially welcome.

## License

MIT
