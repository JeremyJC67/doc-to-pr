# doc-to-pr

Autonomous dev workflow for Claude Code: give it a doc or issue, get back pull requests.

```
Doc / Issue / Spec
    |
    +-> Analyze (brainstorm requirements)
    +-> Plan (break into steps)
    +-> Create tickets (GitHub Issues, Linear, or Jira)
    +-> Implement each ticket
    |     +-> subagent per task (same session, monitorable)
    |     +-> isolated git worktree
    |     +-> two-stage review (spec + quality)
    +-> PR for each ticket
    +-> Code review
```

One input. One permission gate. Multiple PRs.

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
- [Superpowers plugin](https://github.com/anthropics/claude-code) -- provides brainstorming, writing-plans, subagent-driven-development, git worktrees
- [Ralph-loop plugin](https://github.com/anthropics/claude-code) (optional) -- keeps Claude running until task is done
- `gh` CLI for GitHub, `linear` CLI for Linear, or Jira MCP adapter

### Recommended: Wildcard Permissions

Add to your project's `.claude/settings.json` to prevent permission prompts:

```json
{
  "permissions": {
    "allow": [
      "Bash(pdm run *)",
      "Bash(python *)",
      "Bash(git add *)",
      "Bash(git commit *)",
      "Bash(git push *)",
      "Bash(git status*)",
      "Bash(git diff*)",
      "Bash(git log*)",
      "Bash(git branch*)",
      "Bash(git checkout *)",
      "Bash(git worktree *)",
      "Bash(gh *)",
      "Bash(linear *)",
      "Bash(ls *)",
      "Bash(mkdir *)",
      "Bash(cp *)",
      "Edit(*)",
      "Write(*)",
      "Read(*)"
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

That's it. Claude reads the input, plans, creates tickets, and implements each one.

## How It Works

### autonomous-dev skill

The core orchestrator. Chains superpowers skills together with ticket tracker integration:

1. **READ** -- reads your doc/issue
2. **ANALYZE** -- invokes `superpowers:brainstorming` with full content
3. **PLAN** -- invokes `superpowers:writing-plans` to break into steps
4. **REVIEW** -- shows you the proposed tickets (only permission gate)
5. **EXECUTE** -- dispatches subagents via `superpowers:subagent-driven-development` (parallel, same session) or `superpowers:executing-plans` (sequential with checkpoints)
6. **FINISH** -- uses `superpowers:finishing-a-development-branch` to create PRs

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

Adding a new adapter (Notion, Slack, etc.) means mapping 4 operations: fetch issue, create sub-issue, create branch, link PR.

## Architecture

```
+------------------+
|  autonomous-dev  |  <- Your custom skill (the orchestrator)
+------------------+
        |
        v
+------------------+
|   superpowers    |  <- Plugin skills (proven, battle-tested)
|  - brainstorming |
|  - writing-plans |
|  - subagent-dev  |
|  - git worktrees |
|  - finishing-dev |
+------------------+
        |
        v
+------------------+     +------------------+
|  GitHub adapter  | OR  |  Linear adapter   |
+------------------+     +------------------+
```

autonomous-dev is a lightweight orchestrator that chains superpowers skills together and adds ticket tracker integration. It doesn't reinvent what superpowers already does well.

## Execution Modes

The skill chooses the right execution mode based on task nature:

| Situation | Mode | Superpowers Skill |
|-----------|------|-------------------|
| Tasks are independent | Parallel subagents | `subagent-driven-development` |
| Tasks are sequential | Sequential with checkpoints | `executing-plans` |
| Single task | Direct implementation | Single-Ticket Mode |

Each task runs in an isolated git worktree via `superpowers:using-git-worktrees`. Subagents get two-stage review (spec compliance + code quality) before moving to the next task.

## Linear CLI Reference

| Task | Command |
|------|---------|
| List my issues | `linear issue list --sort priority --no-pager` |
| View issue | `linear issue view ENG-123 --json --no-pager` |
| Start issue (creates branch) | `linear issue start ENG-123` |
| Create sub-ticket | `linear issue create --title "..." --parent ENG-123 --no-pager` |
| Update issue state | `linear issue update ENG-123 --state "Done"` |

**Gotchas:** `--no-pager` not supported on `update`. Use `--state` not `--status`. Add `issue_sort = "priority"` to `linear.toml`.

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
