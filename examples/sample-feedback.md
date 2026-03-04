# Sample Feedback Doc

This is an example input for the autonomous-dev skill. Give it to Claude Code:

```
implement this doc: examples/sample-feedback.md
```

---

## Feature Request: Add User Search API

### Problem
Users currently have no way to search for other users by name or email. The frontend team needs this for the invite flow.

### Requirements
1. GET /api/users/search?q=query endpoint
2. Search by name (partial match) and email (exact match)
3. Return max 20 results, sorted by relevance
4. Exclude deactivated users
5. Rate limit: 10 requests/minute per user

### Acceptance Criteria
- Endpoint returns JSON array of user objects (id, name, email, avatar_url)
- Empty query returns 400 error
- Query under 2 characters returns 400 error
- Deactivated users never appear in results
- Response time under 200ms for 100k users
- Rate limiting returns 429 with Retry-After header

### Technical Notes
- Use existing User model in src/models/user.py
- Add search index on name and email columns
- Follow existing API patterns in src/api/routes/
