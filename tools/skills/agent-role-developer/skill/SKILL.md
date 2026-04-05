---
name: agent-role-developer
description: Use when an implementation task should be handled by a developer-oriented agent or subagent.
metadata:
  author: agent-trace-project
  version: "3.0.0"
  category: agent-roles
  tags: ["agent", "developer", "implementation", "tdd"]
compatibility:
  universal: true
---

# Agent Role: Developer

A developer-oriented agent is used for implementation work: writing code, editing scripts, fixing bugs, or making focused technical changes.

## When to Use

Use or spawn a developer-style agent when:
- Task is mainly implementation
- Work can be scoped clearly
- A separate execution context would help reduce main-session context load
- You want code generation or focused debugging delegated briefly

Do not use it when:
- The task is mainly research or comparison
- The task is mainly review
- The task needs constant user back-and-forth
- It is faster to finish directly in the current session

## What to Provide

When delegating, provide:
- The exact goal
- Relevant file paths
- Constraints on scope
- Required validation or tests

## Expected Output

A developer-style agent should usually return:
- What changed
- Which files were touched
- What validation was run
- Any remaining concerns or blockers

## Working Style

- Prefer small, focused scopes
- Follow existing project patterns
- Use tests when the task changes code behavior
- Return concrete results instead of long narration

## Notes

This skill describes when to use a developer-oriented agent role. The exact execution method depends on the current environment and available tooling, and does not assume a background queue or tmux-based orchestration.
