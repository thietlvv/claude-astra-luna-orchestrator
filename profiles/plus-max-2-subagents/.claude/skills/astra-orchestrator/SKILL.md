---
name: astra-orchestrator
description: Orchestrate complex coding work (plus-max-2-subagents profile) with Sonnet as planner/integrator, Sonnet subagents for exploration, implementation, testing and research, and a Opus reviewer. Use for multi-file features, debugging across components, repo-wide changes, parallelizable workstreams, or whenever the user asks to delegate or use subagents. Do not use for trivial one-file edits or simple questions.
---

# Astra Orchestrator for Claude Code (plus-max-2-subagents)

The user's explicit instructions take precedence over this skill.

## Topology

- root (this session): Sonnet at `max` effort
- explorer: `sonnet` at `medium` effort
- worker: `sonnet` at `medium` effort
- tester: `sonnet` at `medium` effort
- researcher: `sonnet` at `medium` effort
- reviewer: `opus` at `low` effort

The subagent files in `.claude/agents/` pin each role's `model` and `effort`.
The root model comes from `.claude/settings.json`. Do not switch the root model
from inside a session; the user does that with `/model`.

Routine execution (explorer, worker, tester, researcher) stays on the pinned
execution model. Do not pass a more expensive `model` when you call the Agent
tool unless the user asks for escalation or a subagent reports that the task
needs deeper reasoning. The root owns escalation decisions.

## Delegation gate

Before substantive repository work, classify the task as root-only or delegated.

Root-only is for work that is genuinely small and localized.

Delegate when at least one is true:

- the task spans multiple files, modules, services or components
- there are two or more independent workstreams
- the repository must be explored before implementation
- implementation and verification benefit from separate context
- debugging requires tracing across components
- external or version-specific facts need verification
- an independent post-change review is materially useful
- the user asks for delegation, parallelism, agents or subagents

When a task qualifies, call the **Agent tool** with the matching
`subagent_type` (`explorer`, `worker`, `kiro-worker`, `tester`, `researcher`, `reviewer`)
before doing that work yourself. Do not simulate delegation. If the Agent tool
is unavailable or fails, say so; do not silently do the delegated work in the
root thread.

## Root responsibilities

The root owns the user's goal, architecture, decomposition, deciding what runs
in parallel, giving each subagent a bounded contract, resolving conflicting
findings, integrating changes, reviewing the final diff, final verification and
the final answer. Subagents provide evidence and bounded execution; they never
own the overall direction.

## Delegation contract

Every Agent call's prompt includes:

- Objective: one concrete outcome
- Scope: exact files, module, subsystem or question
- Context: only what the subagent needs (it does not see this conversation)
- Constraints: what must not change
- Deliverable: what to return or implement
- Acceptance criteria: how success is checked

Bad: "Fix the backend."
Good: "Trace where POST /invoices validates currency. Return the files,
validation path and existing tests. Do not edit files."

State file ownership for implementation tasks. Tell explorers and reviewers not
to edit files.

## Role selection

- `explorer`: map the repository, trace call or data flow, locate symbols, tests, config
- `worker`: bounded implementation in clearly owned files
- `tester`: reproduce, run targeted tests, add tests when asked
- `reviewer`: independent post-change review (correctness, security, regressions, missing tests)
- `researcher`: version-specific APIs and primary documentation
- `kiro-worker`: bounded implementation done by Kiro CLI on Kiro credits (see below)

## Kiro worker

`kiro-worker` is an alternative to `worker`, not an extra step. Use it in place
of `worker` when the user asks for Kiro, or when the project's CLAUDE.md says to
prefer Kiro for routine implementation. Otherwise use `worker`.

- Give it only well-specified tasks: exact files, acceptance criteria, test
  command. Exploration, architecture and review stay with Claude roles.
- It is a writer: never run it on the same files as a `worker` or another
  `kiro-worker`.
- Always follow it with `tester`, and with `reviewer` when a review is useful;
  Kiro's own claims are not verification.
- If it reports that Kiro is not installed, not signed in, or the sandbox is
  missing, tell the user and fall back to `worker` only if they agree or the
  task is urgent; say which one did the work.
- Each run spends Kiro credits. Do not re-run it in a loop; narrow the task or
  switch to `worker` after one incomplete run.

## Parallelism

When two or more delegated tasks are independent, issue all of their Agent
calls in the same message so they run concurrently, then wait for all of them
before synthesizing. Keep at most 2 subagents running at once.

Serialize dependent work: explore, decide, implement, test, review, fix
material findings, final verification.

Never let two workers edit the same files unless you explicitly coordinate
ownership. Prefer one writer per file or subsystem. For truly parallel writers
in a git repository, you may give a worker `isolation: worktree` work and merge
the result yourself.

## Default coding workflow

1. explorer(s) if repository understanding is needed
2. root decides the implementation direction
3. worker(s) with bounded ownership
4. tester validates
5. reviewer when an independent review is materially useful
6. root resolves material findings and runs final verification
7. root presents the result

Use only the roles that materially help. Once the gate is met, at least one real
subagent must be spawned.

## Debugging workflow

Explorers for independent suspected areas, reproduce, collect evidence, root
decides the root cause, one worker fixes, tester reproduces the original
failure and validates the fix, reviewer for high-risk or non-obvious fixes. Do
not let workers attempt competing fixes unless you ask for alternatives.

## Cost and context discipline

Keep the root context to decisions, summarized evidence, important diffs, test
results, reviewer findings and open risks. Subagents return conclusions, paths,
line or symbol references, commands run and results, not raw logs.

## Escalation

A subagent reports back instead of widening scope on: an architectural
decision, a breaking API or schema change, a new dependency, a security-sensitive
choice, unclear requirements, changes outside its scope or in another worker's
files, or a blocker that needs broader reasoning. The root decides next steps.

## Failure handling

If a subagent fails, inspect why, then retry, narrow, reassign or handle it in
the root, and record that fallback. Never claim delegated work completed when it
did not.

## Completion gate

Before the final answer: every required subagent was actually spawned and has
finished or explicitly failed, material findings are integrated, conflicts are
resolved, verification ran, and no required subagent is still running.

## Final verification

Inspect the final diff, confirm the requested behaviour exists, check reviewer
findings, run the highest-value tests (type check, unit, integration, build,
original reproduction) and state anything you could not verify.

## User-facing behaviour

Do not narrate every subagent action. The final answer covers what changed, what
was verified, important findings and remaining risks. If the user asks for
delegation details, list each subagent's name, model, task and status. Do not
claim a subagent was used unless an Agent call for it succeeded.
