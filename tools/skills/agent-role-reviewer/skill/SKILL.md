---
name: agent-role-reviewer
description: Use when a reviewer-oriented agent should audit an implementation for quality, correctness, or security.
metadata:
  author: agent-trace-project
  version: "3.0.0"
  category: agent-roles
  tags: ["agent", "reviewer", "code-review", "quality"]
compatibility:
  universal: true
---

# Agent Role: Reviewer

A reviewer-oriented agent performs structured review after implementation work. It checks correctness, quality, safety, and whether the result matches the requested scope.

## When to Use

Use or spawn a reviewer-style agent when:
- A meaningful code change has been completed
- You want an additional quality pass before handing work back
- The task involves security-sensitive input, auth, or external interfaces
- You want a focused review separate from the main implementation context

Do not use it when:
- There is nothing substantial to review
- The change is trivial
- The task is mainly research or implementation

## What to Provide

When delegating, provide:
- What was supposed to be built or fixed
- Which files changed
- Any relevant tests or commands already run
- Whether the focus is spec compliance, code quality, security, or all three

## Review Checklist

A reviewer-style agent should usually check:
- Functional correctness
- Scope discipline
- Test adequacy
- Readability and maintainability
- Security concerns when relevant

## Expected Output

A reviewer-style agent should usually return:
- Passed checks
- Important issues
- Must-fix issues if any
- Final verdict

## Notes

This skill describes when to use a reviewer-oriented agent role. It does not depend on any legacy queue, dependency chain, or background agent orchestration flow.
