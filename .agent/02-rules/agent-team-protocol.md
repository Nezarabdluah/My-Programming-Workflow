---
id: rules-agent-team-protocol
description: Multi-agent orchestration — roles, task briefs, write isolation, independent review, and merge protocol.
alwaysApply: false
globs: []
---

# Agent Team Protocol — AOS v8.1.0

> Load this rule when coordinating multiple agents on a shared task. A single disciplined agent is better than a chaotic team.

## 1. When to Use Multiple Agents

Use more than one agent **only** when it genuinely helps:

- Independent, parallelizable tasks.
- Broad research or exploration.
- Independent review of implementation.

Do not add agents for the sake of parallelism. Coordination overhead can exceed the benefit.

## 2. Roles

| Role | Responsibility | Write Access |
|------|---------------|--------------|
| **Orchestrator** | Plans, distributes, integrates, and verifies. | Full |
| **Implementer** | Writes code strictly within assigned scope. | Scoped |
| **Reviewer** | Reviews independently; receives requirements + diff, not the author's arguments. | Read-only |
| **Researcher** | Gathers information without modifying the codebase. | Read-only |

> **Golden rule**: an architectural decision is never delegated to an agent. It requires Navigator (human) approval.

## 3. Task Brief Required

Never delegate a task as "fix this." Every delegation must include a **Task Brief** with:

1. **Objective**: what needs to be accomplished.
2. **Context**: relevant files and modules, prior decisions, what was tried and failed.
3. **Constraints**: what must not be changed, coding style, allowed libraries.
4. **Write Scope**: the files and folders the agent is allowed to modify — nothing else.
5. **Success Criteria**: verification commands and their expected results.
6. **Output Format**: summary + modified files + verification results + open questions.

## 4. Pass Full Context

Sub-agents do not see your conversation history and do not remember your context. Pass **everything** relevant explicitly.

## 5. Write Isolation

- No two agents modify the same file simultaneously.
- Use separate branches, worktrees, or non-overlapping file scopes.
- Parallelize independent tasks only.
- Execute sequential (dependent) tasks in order.

## 6. Separate Implementation from Review

- The code author must **not** be the sole reviewer.
- The reviewer receives the **requirements** and the **diff**, not the author's explanation.
- Review findings use severity levels:

| Severity | Meaning |
|----------|---------|
| `blocker` | Must be fixed before merge. |
| `major` | Significant issue; should be fixed. |
| `minor` | Style, naming, or minor improvement. |

Each finding includes: file, line, reason, and suggested fix.

- **Maximum 3 review-fix cycles.** After 3 rounds, escalate to a human.

## 7. Trust But Verify

Do not believe "done" without evidence.

The Orchestrator must:
1. Read the actual diff.
2. Run verification commands independently.
3. Confirm that the success criteria are met.

## 8. Merge Protocol

When combining outputs from multiple agents:

1. Check for conflicts between outputs.
2. Verify cross-compatibility of the combined changes.
3. Run all tests, including integration tests if available.
4. When agents disagree, resolve by **requirements and tests**, not by confidence level.

## 9. Least Privilege

- Reviewers and Researchers get **read-only** access.
- Implementers get write access **only** to their assigned scope.
- The Orchestrator has full access but writes primarily coordination artifacts.
