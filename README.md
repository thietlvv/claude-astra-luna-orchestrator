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

## Kiro worker (optional)

Every profile also ships `.claude/agents/kiro-worker.md`. It hands a bounded,
well-specified implementation task to [Kiro CLI](https://kiro.dev/docs/cli/)
in headless mode, so that work is billed to your Kiro credits instead of your
Claude usage. The wrapper itself runs on Haiku at low effort, and the Claude
`tester` and `reviewer` still check Kiro's result.

Set it up once on your machine:

```sh
curl -fsSL https://cli.kiro.dev/install | bash
kiro-cli login        # opens the browser; a stored login is used by headless runs
kiro-cli whoami       # should show your account
```

On Linux, also install Bubblewrap (`bwrap`) so Kiro's sandbox works; macOS needs
nothing extra. Headless runs can instead use an API key in the `KIRO_API_KEY`
environment variable (Kiro Pro, Pro+, Pro Max and Power plans only). Keep the
key in your shell or a secret store, never in this repository or in
`.claude/settings.json`.

How the orchestrator uses it:

- Ask for it: `/astra-orchestrator ... use Kiro for the implementation`.
- Or make it the default by adding this line to your project's `CLAUDE.md`:
  `Prefer kiro-worker over worker for routine implementation.`
- Optional: `export KIRO_MODEL=<model id>` to pin Kiro's model
  (`kiro-cli chat --list-models` shows the ids). Kiro's models use credits at
  different rates.

The wrapper runs:

```sh
kiro-cli chat --no-interactive --v3 --trust-workspace --trust-all-tools --sandbox < prompt-file
```

`--trust-all-tools` lets Kiro edit files and run commands without asking, so the
wrapper keeps `--sandbox` on and will not drop it by itself. It runs Kiro once
per task, tells Kiro not to commit, push or add dependencies, and reports the
files Kiro changed. Check remaining credits with `/usage` inside `kiro-cli`.

Kiro's pricing page says its subscription may not be used through "third-party
automation harnesses ... that route requests outside of Kiro's native
interfaces". This wrapper calls the official `kiro-cli` binary, the same way
Kiro's own headless docs show for scripts and CI, but read Kiro's terms
yourself if you are unsure.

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
- `kiro-worker` has not been run against a real Kiro account yet.
- `scripts/token_usage.py`, `setup.ps1` and the guides are not ported yet.

The full migration notes (Vietnamese) are in `KE-HOACH-CHUYEN-DOI.md`.

## License

Apache License 2.0. Derived from donvito/codex-astra-luna-orchestrator.
