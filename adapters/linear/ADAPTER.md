# Linear Adapter

Connects `autonomous-dev` skill to Linear for fetching issues, creating sub-tickets, and linking PRs.

## Setup

```bash
# Install Linear CLI
brew install schpet/tap/linear

# Authenticate
linear auth login

# Configure project (creates linear.toml)
linear init
```

## Commands Used by autonomous-dev

### Fetching Issues (Step 1: READ)

```bash
# View issue with full JSON details
linear issue view ENG-123 --json --no-pager

# List your issues
linear issue list --no-pager

# List by status
linear issue list -s started --no-pager
```

### Creating Sub-Tickets (Step 4: TICKETS)

```bash
# Create sub-ticket with parent link
linear issue create \
  --title "Step 1: ..." \
  --description "..." \
  --parent ENG-123 \
  --no-pager
```

Linear has native parent/child relationships -- sub-tickets appear nested under the parent.

### Starting Work (Step 5: DISPATCH)

```bash
# Creates branch AND sets Linear status to "In Progress"
linear issue start ENG-124
# -> branch: jeremy/eng-124-step-title
```

### Linking PRs (Step 5: FINISH)

```bash
# Auto-create PR linked to current issue
linear issue pr

# Or manually with gh
gh pr create --title "..." --body "Closes ENG-124"
```

### Checking Status (Step 6: DONE)

```bash
# Check issue status
linear issue view ENG-124 --json --no-pager

# List all sub-tickets of parent
linear issue view ENG-123 --json --no-pager  # children array in output
```

## Mapping to autonomous-dev Pipeline

| autonomous-dev Step | Linear Command |
|--------------------|----------------|
| READ | `linear issue view ENG-123 --json --no-pager` |
| TICKETS (create) | `linear issue create --title "..." --parent ENG-123 --no-pager` |
| DISPATCH (branch) | `linear issue start ENG-124` (auto-creates branch) |
| FINISH (PR) | `linear issue pr` or `gh pr create --body "Closes ENG-124"` |
| DONE (check) | `linear issue view ENG-123 --json --no-pager` |

## Key Advantages Over GitHub Issues

- Native parent/child ticket hierarchy
- `linear issue start` creates branch + updates status in one command
- `linear issue pr` creates PR linked to current issue automatically
- `--json` flag gives structured data for parsing

## Always Use `--no-pager`

Every `linear` command in automation MUST include `--no-pager` to prevent hanging in non-interactive shells.
