---
name: authorization-auditor
description: Audit backend API authorization, resource ownership, and cross-account data isolation. Use when reviewing protected endpoints or writing authorization regression tests.
---

# Authorization Auditor

## Objective

Verify that authenticated users can only access resources they are authorized to access.

## Workflow

1. Inspect the current branch, authentication middleware, database models, API routes, and existing tests.
2. Identify endpoints that list, read, create, update, or delete user-owned resources.
3. Verify that ownership is enforced server-side.
4. Confirm the database is an isolated test database.
5. Create two synthetic users with separate resources.
6. Write integration tests covering legitimate access, cross-account access, and unauthenticated requests.
7. Run targeted tests and report results.
8. Recommend minimal fixes for confirmed failures.

## Constraints

- Never use production databases or real user credentials.
- Do not modify application code unless explicitly requested.
- Do not weaken existing tests to make them pass.
- Follow existing repository conventions.
- Report blocked tests separately from passing tests.

## Output

Report endpoint, finding, severity, file location, test evidence, and recommended fix.
