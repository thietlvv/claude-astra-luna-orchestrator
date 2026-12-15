# Claude Code Astra/Luna Orchestrator

A Claude Code port of [donvito/codex-astra-luna-orchestrator](https://github.com/donvito/codex-astra-luna-orchestrator)
(Apache License 2.0, see `LICENSE`). The original targets OpenAI Codex CLI; this
version installs the same orchestrator setup for Claude Code: a root agent that
plans and integrates, five specialised subagents, and the `astra-orchestrator`
skill that decides when to delegate.

```text
              root (Opus / Fable / Sonnet, per profile)
                          |
        +-----------------+-----------------+
        |                 |                 |
     explorer           worker          researcher
        |                 |
        +--------+--------+
                 |
              tester
                 |
             reviewer
                 |
                 v
     root integrates and verifies
```

## Install

```sh
./setup.sh
```

Enter the path of another repository and pick a profile. The installer copies
`profiles/<profile>/.claude/` to `<target>/.claude/` (asking before replacing
existing files) and creates or appends to `<target>/CLAUDE.md`.

Then, in the target repository:

```sh
claude
```

Trust the folder when asked, check the roles with `/agents`, and run the skill:

```text
/astra-orchestrator Implement the invoice export endpoint. Use the explorer to
map the path, a worker to implement it, and the tester and reviewer to verify it.
```

## Profiles

| # | Profile | Root | explorer / worker / tester / researcher | Reviewer | Parallel |
|---|---|---|---|---|---:|
| 1 | `pro` | opus, medium | sonnet, max | opus, low | 4 |
| 2 | `plus` | sonnet, max* | sonnet, medium | opus, low | 4 |
| 3 | `pro-max-2-subagents` | opus, medium | sonnet, max | opus, low | 2 |
| 4 | `plus-max-2-subagents` | sonnet, max* | sonnet, medium | opus, low | 2 |
| 5 | `GPT6-SolMax-LunaMax` | fable, max* | sonnet, max | fable, max | 4 |
| 6 | `GPT6-SolMedium-LunaMax` | fable, medium | sonnet, max | fable, medium | 4 |

\* `effortLevel` in settings accepts up to `xhigh`, so these profiles set
`xhigh`. Start with `claude --effort max` for the full `max` level.

Fable may bill to usage credits depending on your plan.

## What each piece maps to

| Codex original | Here |
|---|---|
| `.codex/config.toml` | `.claude/settings.json` |
| `.codex/agents/*.toml` | `.claude/agents/*.md` |
| `.agents/skills/astra-orchestrator/` | `.claude/skills/astra-orchestrator/` |
| `spawn_agent` | Agent tool with `subagent_type` |
| `AGENTS.md` | `CLAUDE.md` |
| `default_subagent_model` | `CLAUDE_CODE_SUBAGENT_MODEL` |
| `max_concurrent_threads_per_session` | `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` |
| `sandbox_mode = "read-only"` | `disallowedTools: Edit, Write, NotebookEdit` |

## Known gaps

- Read-only roles are blocked from the edit tools but can still run Bash.
- No settings key sets a default effort for generic subagents.
- The concurrency limit has not been tested against a real session yet.
- `scripts/token_usage.py`, `setup.ps1` and the guides are not ported yet.

The full migration notes (Vietnamese) are in `KE-HOACH-CHUYEN-DOI.md`.

## License

Apache License 2.0. Derived from donvito/codex-astra-luna-orchestrator.
