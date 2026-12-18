# Claude Code project instructions

For complex coding tasks, use the `astra-orchestrator` skill when its trigger conditions match.

The root agent owns architecture, decomposition, integration, and final verification.
Prefer the specialized subagents in `.claude/agents/` (explorer, worker, kiro-worker, openrouter-worker, tester, reviewer, researcher) for bounded exploration, implementation, testing, review, and technical research.

Do not delegate trivial work merely for parallelism.
Do not let multiple implementation agents edit the same files without explicit ownership boundaries.
User instructions always take precedence over this orchestration policy.

Use `kiro-worker` instead of `worker` only when the user asks for Kiro, or when this file says to prefer Kiro.
Use `openrouter-worker` only when the user asks for OpenRouter, or when this file says to prefer it, and only for small, well-specified tasks.
