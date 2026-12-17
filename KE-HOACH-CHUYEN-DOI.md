# Chuyển codex-astra-luna-orchestrator sang Claude Code

Bản nháp này được chuyển từ repo gốc donvito/codex-astra-luna-orchestrator
(giấy phép Apache 2.0, giữ nguyên file LICENSE). Chưa đẩy lên GitHub.

## Repo gốc làm gì

Nó là bộ cấu hình cho Codex CLI, không có code chạy chính. Gồm:
- 6 profile (`profiles/<tên>/codex/config.toml`): chọn model cho agent gốc,
  mức suy luận, số subagent chạy song song (2 hoặc 4).
- 5 vai subagent (`codex/agents/*.toml`): explorer, worker, tester,
  researcher, reviewer, mỗi vai có model, mức suy luận, sandbox và lời dặn riêng.
- 1 skill `astra-orchestrator` (`.agents/skills/.../SKILL.md`): bắt agent gốc
  phải gọi `spawn_agent` khi việc đủ lớn, chia việc, chạy song song, rồi tự gộp
  và kiểm tra.
- `AGENTS.md`: vài dòng chính sách điều phối.
- `setup.sh` / `setup.ps1`: copy profile vào repo đích.
- `scripts/token_usage.py`: đọc log `~/.codex/sessions/*.jsonl` để tính token.

## Bảng đối chiếu Codex → Claude Code

| Codex | Claude Code |
|---|---|
| `.codex/config.toml` | `.claude/settings.json` |
| `model = "gpt-6-astra"` (agent gốc) | `"model": "opus"` |
| `gpt-6.1-sol` | `fable` (mạnh nhất, có thể tính vào usage credits) |
| `gpt-6-luna` (subagent rẻ) | `sonnet` (hoặc `haiku` cho explorer nếu muốn rẻ hơn) |
| `model_reasoning_effort` | `effortLevel` (low/medium/high/xhigh); `max` thì dùng `/effort max` hoặc `claude --effort max` |
| `agents.default_subagent_model` | biến môi trường `CLAUDE_CODE_SUBAGENT_MODEL` |
| `agents.max_concurrent_threads_per_session` | biến môi trường `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` |
| `agents.enabled = true` | không cần, Agent tool luôn có sẵn |
| `.codex/agents/<vai>.toml` | `.claude/agents/<vai>.md` (YAML frontmatter + lời dặn) |
| `developer_instructions` | phần thân Markdown của file subagent |
| `model_reasoning_effort` trong vai | `effort:` trong frontmatter (chấp nhận cả `max`) |
| `sandbox_mode = "read-only"` | `disallowedTools: Edit, Write, NotebookEdit` hoặc `tools:` danh sách chỉ đọc |
| `sandbox_mode = "workspace-write"` | mặc định + `"sandbox": {"enabled": true}` |
| `approval_policy = "on-request"` | `"permissions": {"defaultMode": "default"}` |
| `.agents/skills/astra-orchestrator/SKILL.md` | `.claude/skills/astra-orchestrator/SKILL.md` |
| gọi `$astra-orchestrator` | gọi `/astra-orchestrator` |
| hàm `spawn_agent` | Agent tool với `subagent_type` = tên vai |
| `AGENTS.md` | Claude Code đọc thẳng `AGENTS.md` (từ v2.1.277) nếu không có `CLAUDE.md`; bản nháp dùng `CLAUDE.md` |
| dự án phải "trusted" | Claude Code cũng hỏi trust thư mục; `env` trong settings chỉ áp dụng sau khi trust |
| `~/.codex/sessions/.../rollout-*.jsonl` | `~/.claude/projects/<dự án>/<session>.jsonl` và `.../subagents/agent-*.jsonl` |

## Chưa có bản tương đương trực tiếp

1. **Sandbox riêng cho từng vai.** Codex cho explorer/reviewer sandbox chỉ đọc
   thật. Claude Code chỉ chặn công cụ Edit/Write; Bash vẫn có thể ghi file, nên
   bản nháp dặn thêm trong lời nhắc. Muốn chặt hơn thì bỏ Bash khỏi `tools:`
   (nhưng reviewer sẽ không chạy được `git diff`).
2. **Mức `max` cho agent gốc qua settings.** `effortLevel` không nhận `max`.
   Profile Plus và SolMax đặt `xhigh`; muốn đúng `max` thì chạy `claude --effort max`.
3. **Mức suy luận mặc định cho subagent chung.** Không có khóa riêng.
   `CLAUDE_CODE_EFFORT_LEVEL` sẽ đè lên mọi subagent, kể cả vai đã ghim, nên bản
   nháp không dùng nó.
4. **Giới hạn song song.** Claude Code mặc định cho tối thiểu 20 subagent.
   Bản nháp đặt `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` = 2 hoặc 4 và nhắc trong
   skill; cần thử thực tế xem biến này hạ được giới hạn xuống thấp như vậy.
5. **Script đo token.** Định dạng log khác hẳn (Claude dùng `usage.input_tokens`,
   `cache_read_input_tokens`, `cache_creation_input_tokens`, `output_tokens`, không
   có `reasoning_output_tokens` hay `rate_limits`). Phải viết lại; trong lúc
   chờ có thể dùng `/cost` và `/usage` trong Claude Code.
6. **Tên profile Pro/Plus** là gói ChatGPT. Bên Claude nên đặt lại theo gói
   Claude (Pro, Max) hoặc theo tổ hợp model.

## Đã làm sẵn trong thư mục này

- `template/` (agents, skill, hook) + `profiles.conf`; `setup.sh` sinh `.claude/` cho profile đã chọn
- `CLAUDE.md` (bản chính sách điều phối không còn chữ Codex)
- `setup.sh` (đã thử cài vào thư mục tạm: tạo mới và nối vào CLAUDE.md có sẵn đều chạy đúng)

Model theo từng profile:

| Profile | Gốc | explorer/worker/tester/researcher | reviewer | Song song |
|---|---|---|---|---:|
| pro | opus medium | sonnet max | opus low | 4 |
| plus | sonnet max (xhigh trong settings) | sonnet medium | opus low | 4 |
| pro-max-2-subagents | opus medium | sonnet max | opus low | 2 |
| plus-max-2-subagents | sonnet max (xhigh) | sonnet medium | opus low | 2 |
| GPT6-SolMax-LunaMax | fable max (xhigh) | sonnet max | fable max | 4 |
| GPT6-SolMedium-LunaMax | fable medium | sonnet max | fable medium | 4 |

## Kế hoạch các bước

1. Thử bản nháp trên một repo thật: `./setup.sh`, chọn `pro`, mở `claude`,
   trust thư mục, gõ `/agents` để thấy 5 vai, rồi `/astra-orchestrator <việc>`. (~30 phút)
2. Chỉnh mapping model nếu thấy đắt hoặc yếu (ví dụ explorer sang `haiku`). (~15 phút)
3. Kiểm chứng giới hạn song song và hành vi chỉ đọc của explorer/reviewer. (~30 phút)
4. Viết lại `scripts/token_usage.py` cho log Claude Code, cập nhật `tests/`. (~2–3 giờ)
5. Viết `setup.ps1` cho Windows, viết lại README và `guides/`. (~2 giờ)
6. Đổi tên profile cho hợp gói Claude, rồi đẩy lên một repo/fork của bạn. (~30 phút)

Tổng: khoảng một ngày làm, phần lõi (bước 1–3) xong trong khoảng 1 giờ.

## Cập nhật 17/12/2026: tối ưu

- Gộp 6 bản sao profile thành một nguồn: `template/` + `profiles.conf`.
  Sửa một vai chỉ cần sửa một file. `setup.sh` có thêm `--target`, `--profile`,
  `--yes`, `--list`.
- explorer và reviewer chỉ đọc thật hơn: chỉ còn Read/Grep/Glob/Bash, chạy chế độ
  `dontAsk`, và có hook chặn mọi lệnh Bash có thể ghi file.
- SKILL.md rút từ khoảng 1150 xuống khoảng 600 từ, bỏ phần lặp, gom vai và model
  vào một bảng.
- `scripts/token_usage.py` viết lại cho log Claude Code; có test với log mẫu.
- Thêm test cho setup, hook và script đo token.
