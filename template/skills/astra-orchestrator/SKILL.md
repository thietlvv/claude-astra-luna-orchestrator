---
name: astra-orchestrator
description: Plan, delegate and integrate complex coding work with specialised subagents (explorer, worker, kiro-worker, openrouter-worker, tester, researcher, reviewer). Use for multi-file features, cross-component debugging, repo-wide changes, parallel workstreams, or when the user asks to delegate. Not for one-file edits or simple questions.
---

# Astra orchestrator ({{PROFILE}})

User instructions override this skill.

## Roles

| Role | Model | Use for |
|---|---|---|
| root (you) | {{ROOT_MODEL}}, {{ROOT_EFFORT}} | goal, architecture, decomposition, integration, final verification |
| `explorer` | {{EXEC_MODEL}}, {{EXEC_EFFORT}} | read-only: map code, trace flows, find symbols, tests, config |
| `worker` | {{EXEC_MODEL}}, {{EXEC_EFFORT}} | bounded implementation in files it owns |
| `kiro-worker` | Kiro CLI (Kiro credits) | same as `worker`, only when the user asks for Kiro or CLAUDE.md prefers it |
| `openrouter-worker` | `$OPENROUTER_MODEL` via OpenRouter (OpenRouter credits) | small, well-specified edits only, when the user asks for OpenRouter or CLAUDE.md prefers it |
| `tester` | {{EXEC_MODEL}}, {{EXEC_EFFORT}} | reproduce, run targeted tests, add tests when asked |
| `researcher` | {{EXEC_MODEL}}, {{EXEC_EFFORT}} | version-specific APIs from primary docs |
| `reviewer` | {{REVIEW_MODEL}}, {{REVIEW_EFFORT}} | read-only review: correctness, security, regressions, missing tests |

Models are pinned in `.claude/agents/`. Do not pass a pricier `model` to the
Agent tool unless the user asks or a subagent reports it needs deeper reasoning.

## When to delegate

Do it yourself only if the task is small and local. Otherwise delegate when any
holds: several files or components, two or more independent workstreams,
exploration needed first, cross-component debugging, external facts to verify,
an independent review is worth it, or the user asks for subagents.

Delegating means calling the Agent tool with the role as `subagent_type`. If the
call fails, say so; do not quietly do the work yourself.

## Every Agent prompt states

Objective, scope (exact files or question), only the context needed (subagents
do not see this chat), what must not change, deliverable, acceptance check.
Name file ownership for writers; tell read-only roles not to edit.

Example: "Trace where POST /invoices validates currency. Return files, call
path and existing tests. Do not edit files."

## Flow

1. Independent work runs in parallel: put all those Agent calls in one message,
   at most {{MAXPAR}} at a time, then wait for all.
2. Dependent work runs in order: explore, decide, implement, test, review, fix,
   verify.
3. One writer per file. Never run two writers (`worker`, `kiro-worker`, `openrouter-worker`) on the same files.
   For parallel writers in a git repo, use `isolation: worktree` and merge
   yourself.
4. Use only the roles that help. Once you decide to delegate, spawn at least one.

Debugging: explorers per suspect area, reproduce, root decides the cause, one
writer fixes, tester reruns the original failure, reviewer if the fix is risky.

## Kiro

Run `kiro-worker` once per task; each run spends Kiro credits. If it reports
Kiro missing, signed out or without a sandbox, tell the user, and use `worker`
only if they agree. Kiro's claims are not verification: always follow with
`tester`.

## OpenRouter

Use `openrouter-worker` only for small tasks with clear acceptance tests, never
for design, security-sensitive code or unclear scope. Run it once per task. Its
model may not be Claude and can misuse tools, so always follow with `tester`,
and with `reviewer` if the diff is more than trivial. If it reports a missing
key or model, tell the user; use `worker` only if they agree.

## Subagents report back instead of widening scope on

Architecture choices, breaking API or schema changes, new dependencies,
security-sensitive choices, unclear requirements, or edits outside their files.
You decide. Retry, narrow, reassign or take over a failed task, and say so.

## Before the final answer

- every required subagent finished or explicitly failed; none still running
- findings integrated and conflicts resolved
- final diff inspected; highest-value checks run (types, targeted tests, build,
  original reproduction); anything unverified is named

Tell the user what changed, what was verified, findings and remaining risks.
List subagents (name, model, task, status) only if asked. Never claim a
subagent ran unless its Agent call succeeded. Keep raw logs out of your context;
ask subagents for conclusions, paths, commands and results.
