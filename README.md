# Claude Code Astra/Luna Orchestrator

A Claude Code port of [donvito/codex-astra-luna-orchestrator](https://github.com/donvito/codex-astra-luna-orchestrator)
(Apache License 2.0, see `LICENSE`). The original targets OpenAI Codex CLI; this
version installs the same orchestrator setup for Claude Code: a root agent that
plans and integrates, five specialised subagents, two optional workers that
hand small edits to Kiro or OpenRouter, and the `astra-orchestrator` skill that
decides when to delegate.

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
./setup.sh                                    # asks for target and profile
./setup.sh --target ../my-app --profile pro   # no questions
./setup.sh --list                             # profile names
```

The installer builds `<target>/.claude/` from `template/` with the values of one
line in `profiles.conf`, asks before replacing a changed file (`--yes` replaces
without asking), and creates or appends to `<target>/CLAUDE.md`. It needs `sh`;
the read-only guard also needs `bash` and `jq`.

Then, in the target repository:

```sh
claude
```

Trust the folder when asked, check the roles with `/agents`, and run the skill:

```text
/astra-orchestrator Implement the invoice export endpoint. Use the explorer to
map the path, a worker to implement it, and the tester and reviewer to verify it.
```

## Quick start: test it step by step

Do steps 1 to 5 with the normal Claude workers first. Try Kiro (step 6) and
OpenRouter (step 7) only after that works. A Vietnamese copy of these steps is
in `docs/HUONG-DAN-TEST.md`.

1. **Prepare.** You need `git`, `python3`, `jq` and Claude Code (`claude`),
   signed in. Then:

   ```sh
   git clone https://github.com/thietlvv/claude-astra-luna-orchestrator
   cd claude-astra-luna-orchestrator
   python3 tests/test_setup.py
   python3 tests/test_readonly_hook.py
   python3 tests/test_token_usage.py
   ```

   All three must pass. Without `jq`, `explorer` and `reviewer` are blocked
   from every Bash command.

2. **Install into a scratch repository.** Use a small repo that has tests, not
   one you work in.

   ```sh
   ./setup.sh --list
   ./setup.sh --target ../scratch-repo --profile pro
   ```

   Check that `../scratch-repo/.claude/` holds `agents/`, `skills/`, `hooks/`
   and `settings.json`, and that its `CLAUDE.md` mentions `astra-orchestrator`.

3. **Open Claude Code.**

   ```sh
   cd ../scratch-repo
   claude
   ```

   Trust the folder when asked, then run `/agents`. You should see explorer,
   worker, kiro-worker, openrouter-worker, tester, reviewer and researcher.

4. **Run a small task.**

   ```text
   /astra-orchestrator Add a function that checks whether an email address is valid, with tests. Use the explorer to find where it belongs, a worker to write it, and the tester and reviewer to check it.
   ```

   Watch that the root hands work to the right roles, that `explorer` and
   `reviewer` are blocked if they try to write, that `tester` runs real tests,
   and that the root checks the result before it says it is done.

5. **Check token use.** Leave the Claude Code session, then in this repository:

   ```sh
   python3 scripts/token_usage.py --list
   python3 scripts/token_usage.py --latest
   ```

   A table with numbers per role and model means the script read the real
   transcript. Inside a session, `/cost` and `/usage` give the live view.

6. **Try Kiro (optional).** Set it up as in [Kiro worker](#kiro-worker-optional):

   ```sh
   curl -fsSL https://cli.kiro.dev/install | bash
   kiro-cli login
   kiro-cli whoami
   ```

   On Linux also install Bubblewrap (`bwrap`). Run step 4 again and add
   `Use Kiro for the implementation.` at the end. Check that `kiro-worker`
   calls `kiro-cli`, lists the files Kiro changed, and that `tester` and
   `reviewer` still check the result. `/usage` inside `kiro-cli` shows the
   credits left.

7. **Try OpenRouter (optional).** Set it up as in
   [OpenRouter worker](#openrouter-worker-optional), in the shell that starts
   Claude Code:

   ```sh
   export OPENROUTER_API_KEY=...        # from openrouter.ai/keys, never in the repo
   export OPENROUTER_MODEL=<model id>   # from openrouter.ai/models
   ```

   Install again with `./setup.sh --target ../scratch-repo --profile pro --yes`,
   start `claude` from that same shell, run step 4 again and add
   `Use OpenRouter for the implementation.` at the end. Check that
   `openrouter-worker` reports the model it used and the files it changed, and
   that `tester` and `reviewer` still check the result. Your spend shows on
   OpenRouter's Activity page.

If a step fails, note which step and keep the full error message.

## Profiles

Each profile is one line in `profiles.conf`; add a line to make your own.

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

## OpenRouter worker (optional)

Every profile also ships `.claude/agents/openrouter-worker.md`. Like
`kiro-worker`, it hands a small, well-specified implementation task to a
separate process: a headless `claude -p` pointed at
[OpenRouter](https://openrouter.ai/docs/cookbook/coding-agents/claude-code-integration)
instead of Anthropic, on a cheaper model you pick. That run is billed to your
OpenRouter credits. The root, `tester` and `reviewer` keep running on your
Claude plan and check the result.

Set it up in the shell that starts Claude Code:

```sh
export OPENROUTER_API_KEY=...          # your OpenRouter key, from openrouter.ai/keys
export OPENROUTER_MODEL=<model id>     # for example a model id from openrouter.ai/models
export OPENROUTER_MAX_TURNS=30         # optional cap per run (default 30)
```

Keep the key in your shell profile or a secret store, never in this repository,
in `.claude/settings.json` or in a project `.env` file.

How the orchestrator uses it:

- Ask for it: `/astra-orchestrator ... use OpenRouter for the small edits`.
- Or make it the default by adding this line to your project's `CLAUDE.md`:
  `Prefer openrouter-worker over worker for small, well-specified edits.`

The wrapper runs, from the repository root:

```sh
env -u CLAUDECODE ANTHROPIC_BASE_URL=https://openrouter.ai/api \
  ANTHROPIC_AUTH_TOKEN="$OPENROUTER_API_KEY" ANTHROPIC_API_KEY="" \
  claude -p --model "$OPENROUTER_MODEL" --permission-mode acceptEdits \
  --allowedTools "Read,Edit,Write,Glob,Grep" \
  --disallowedTools "Bash,Agent,WebFetch,WebSearch" \
  --strict-mcp-config --max-turns 30 < prompt-file
```

That process may only read and edit files: no shell, subagents, web or MCP
servers. It runs once per task, and the wrapper reports the files it changed.

Things to know before you use it:

- **Cost:** you pay OpenRouter's price for the model, and OpenRouter adds a fee
  when you buy credits by card. Check spend on OpenRouter's Activity page; the
  cost Claude Code prints for that run uses Anthropic prices and is not your
  bill.
- **Tool use:** Claude Code is only guaranteed to work with Anthropic's own API.
  Non-Claude models (GLM, Qwen, DeepSeek and others) may call tools wrongly or
  make garbled edits, which is why the run is capped, shell-free and always
  followed by `tester`.
- **Account features:** the process signs in with your OpenRouter key, not your
  Claude account, so features that need your claude.ai login, such as Remote
  Control, do not work in it.
- **Sandbox:** the profiles turn on Claude Code's Bash sandbox. If it blocks the
  nested `claude` from reaching `openrouter.ai` or writing its session files
  under `~/.claude`, Claude Code asks before running it outside the sandbox.

## Read-only roles

`explorer` and `reviewer` may only use Read, Grep, Glob and Bash, run in
`dontAsk` permission mode, and carry a `PreToolUse` hook
(`.claude/hooks/readonly-bash.sh`) that allows only read-only commands: `git
log/diff/show/status/blame/grep`, `ls`, `cat`, `head`, `tail`, `wc`, `find`
(without `-delete`/`-exec`), `grep`, `rg`, `sed -n N,Mp` and a few more. It
blocks redirection, command substitution, environment assignments and
everything else. The hook is a guard, not a security boundary. If your main
session runs in `acceptEdits`, auto or bypass mode, Claude Code ignores the
subagent's `permissionMode`, but the hook still applies.

## Token usage

```sh
scripts/token_usage.py --list                   # recent sessions
scripts/token_usage.py --latest                 # newest session, Markdown table
scripts/token_usage.py --session 3f2a --format json
```

It reads `~/.claude/projects/<project>/<session>.jsonl` and the subagent
transcripts under `<session>/subagents/`, counts each API response once, and
splits input, cache write, cache read and output tokens by thread, role and
model. Inside a session, `/cost` and `/usage` give the live view.

## Layout

```text
template/            agents, skill and hook, with {{PLACEHOLDERS}}
profiles.conf        model and effort per profile
setup.sh             renders template/ + one profile into a target repo
scripts/token_usage.py
tests/               python3 tests/test_setup.py, test_readonly_hook.py, test_token_usage.py
```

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
| `sandbox_mode = "read-only"` | `tools` list + `dontAsk` + read-only Bash hook |
| `scripts/token_usage.py` (Codex rollouts) | `scripts/token_usage.py` (Claude Code transcripts) |

## Known gaps

- No settings key sets a default effort for generic subagents.
- The concurrency limit has not been tested against a real session yet.
- `kiro-worker` has not been run against a real Kiro account yet.
- `openrouter-worker` has not been run against a real OpenRouter account yet,
  and how it behaves under the Bash sandbox is untested.
- `token_usage.py` is tested on sample transcripts, not yet on real ones; the
  transcript format is not formally documented and may change.
- No Windows installer (`setup.ps1`) yet.

The full migration notes (Vietnamese) are in `KE-HOACH-CHUYEN-DOI.md`.
A step-by-step test guide (Vietnamese) is in `docs/HUONG-DAN-TEST.md`.

## License

Apache License 2.0. Derived from donvito/codex-astra-luna-orchestrator.
