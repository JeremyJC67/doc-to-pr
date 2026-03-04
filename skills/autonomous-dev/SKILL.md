---
name: autonomous-dev
description: Use when given a doc, issue, or problem to analyze and implement autonomously. Triggers when user says "work on ENG-123", provides a doc/spec to implement, or wants autonomous development from analysis through to PRs.
---

# Autonomous Dev

Takes input (doc, issue, spec) -> analyzes -> plans -> creates Linear tickets -> dispatches subagents -> delivers PRs.

Chains superpowers skills together with Linear CLI integration.

## When to Use

- User provides a doc/spec/feedback to implement
- User says "work on ENG-123" or mentions a Linear issue
- User says "implement this", "build this", "work on this"

## The Pipeline

```
INPUT (doc, issue, or description)
  |
  +- 1. READ -------- read the doc/issue (no exploration, no questions)
  |
  +- 2. ANALYZE ----- superpowers:brainstorming
  |                    Feed FULL content. Output: design doc
  |
  +- 3. PLAN -------- superpowers:writing-plans
  |                    Feed design. Output: numbered steps
  |
  +- 4. REVIEW ------ ONLY permission gate
  |                    Show proposed tickets to user for approval
  |                    User confirms -> create Linear tickets
  |
  +- 5. EXECUTE ----- superpowers:subagent-driven-development
  |                    OR superpowers:executing-plans (for sequential work)
  |                    Each task in a git worktree via superpowers:using-git-worktrees
  |
  +- 6. FINISH ------ superpowers:finishing-a-development-branch
  |                    PR with "Closes ENG-XXX"
```

**ONE permission gate: Step 4 (ticket review). Everything else runs without asking.**

## Step-by-Step Recipe

### Step 1: READ -- Gather Input

| Input Type | Action |
|-----------|--------|
| A file path | Read the file |
| A Linear issue ID | `linear issue view ENG-XXX --json --no-pager` |
| A description in chat | Use it directly |
| An issue with linked doc | Fetch issue + read the linked doc |

No exploration. No questions. Just read the input.

### Step 2: ANALYZE -- Invoke Brainstorming

Invoke `superpowers:brainstorming` with the full input content.

Feed the ENTIRE doc/issue content. Do not summarize. Output is a design doc saved to `docs/plans/`.

### Step 3: PLAN -- Invoke Writing Plans

Invoke `superpowers:writing-plans` with the design doc.

Output: numbered implementation steps. Each step must be:
- Independently deliverable (one branch, one PR)
- Testable on its own
- Clear enough for a sub-agent to implement without further context

### Step 4: REVIEW -- The Only Permission Gate

Present the proposed tickets to the user:

```
Proposed tickets under ENG-XXX:

1. [Step title] -- [one-line description]
2. [Step title] -- [one-line description]
3. [Step title] -- [one-line description]

Create these tickets? (y/n)
```

On approval, create all tickets at once:

```bash
linear issue create --title "Step 1: ..." --description "..." --parent ENG-XXX --no-pager
linear issue create --title "Step 2: ..." --description "..." --parent ENG-XXX --no-pager
linear issue create --title "Step 3: ..." --description "..." --parent ENG-XXX --no-pager
```

**If tickets already exist**: update their descriptions instead of creating duplicates.

### Step 5: EXECUTE -- Dispatch Subagents

**Choose based on task nature:**

| Situation | Use |
|-----------|-----|
| Tasks are independent, can run in parallel | `superpowers:subagent-driven-development` |
| Tasks are sequential or tightly coupled | `superpowers:executing-plans` |
| Single task, simple work | Single-Ticket Mode (see below) |

For multi-ticket work, use `superpowers:using-git-worktrees` to isolate each task.

Subagents follow the full superpowers quality loop:
- Implementation with TDD (`superpowers:test-driven-development`)
- Spec compliance review
- Code quality review
- Fix loops until both reviewers approve

### Step 6: FINISH

Use `superpowers:finishing-a-development-branch` to:
- Verify all tests pass
- Create PR with `Closes ENG-XXX` in body
- Report PR links

## Single-Ticket Mode

When the work fits in one PR, skip Steps 3-5 and go directly:

```
READ -> ANALYZE -> WORKTREE -> EXECUTE -> PR
```

No sub-agents, no parallel dispatch. Just one worktree, one implementation loop, one PR.

## Linear CLI Reference

| Task | Command |
|------|---------|
| List my issues | `linear issue list --sort priority --no-pager` |
| View issue | `linear issue view ENG-123 --json --no-pager` |
| Start issue (creates branch) | `linear issue start ENG-123` |
| Create sub-ticket | `linear issue create --title "..." --parent ENG-123 --no-pager` |
| Update issue state | `linear issue update ENG-123 --state "Done"` |

**Always use `--no-pager` on list/view/create commands.**

Note: `--no-pager` is NOT supported on `update`. Use `--state` not `--status` for state changes.

## Common Mistakes

- Summarizing the doc before feeding it to brainstorming (feed FULL content)
- Asking for permission at any step other than ticket review (Step 4)
- Creating worktree with `-b` when branch already exists from `linear issue start`
- Forgetting `Closes ENG-XXX` in PR description
- Not including parent issue context in sub-agent prompts
- Using `--status` instead of `--state` on `linear issue update`
