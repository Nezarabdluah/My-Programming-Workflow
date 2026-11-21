---
id: rules-git-and-delivery
description: Git workflow, commit/push policy, branch strategy, staging discipline, and PR descriptions.
alwaysApply: false
globs: []
---

# Git & Delivery — AOS v8.1.0

> Load this rule when the task involves version control, commits, branching, or pull request delivery.

## 1. Commit & Push Policy

Default policy: **do not commit or push unless explicitly requested**, unless the project specifies otherwise in its Project Profile.

If the policy is undefined, ask before committing.

## 2. Branch Strategy

- Work on a **task-specific branch**, never directly on `main` or the primary branch.
- Follow the team's branch naming convention (e.g. `feature/`, `fix/`, `chore/`).

## 3. Commit Messages

- **Small, cohesive commits**: one logical change per commit.
- Summary line in imperative mood, 72 characters or fewer.
- Blank line, then explain **why** the code changed.
- Follow the team's convention (e.g. Conventional Commits).

Good example:
```
Add password reset token expiry check

Tokens older than 24h were accepted silently. This adds a TTL
check before processing the reset, closing a security gap
identified in the threat model.
```

## 4. Staging Discipline

- Review `git diff --staged` before every commit.
- Add files **by name**, not with `git add -A` or `git add .` blindly.
- Never commit:
  - generated or build-output files,
  - secrets, tokens, or `.env` files,
  - large binary assets.

## 5. Published History

Never modify published history on a shared branch:
- No `git commit --amend` after push.
- No `git rebase` on pushed commits.
- No `git push --force` on shared branches.

## 6. PR Description

Every pull request description must include:

1. **What** changed and **why**.
2. **How it was tested**: commands run and their results.
3. **Risks**: what could go wrong.
4. **What was NOT tested**: and why.
5. **Screenshots** for visual or UI changes.

Small PRs are reviewed in minutes; large ones take days. Prefer small.

## 7. Pre-Commit Self-Review

Before submitting, review your own diff as if it were someone else's work:

- [ ] Only intended changes are present.
- [ ] No debug prints, console.log, or leftover experimental code.
- [ ] No unrelated formatting or whitespace changes.
- [ ] No secrets or credentials.
- [ ] Generated files are excluded.
