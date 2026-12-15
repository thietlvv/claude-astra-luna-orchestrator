# Skill Claude Code cho quy trình code Go (tra cứu 15/12/2026)

Số sao và ngày cập nhật lấy từ GitHub ngày 15/12/2026. Tôi đã đọc SKILL.md, hooks và scripts của từng bộ dưới đây. Chưa cài gì.

## 1. Bộ nên dùng (gợi ý)

| Vai trò | Bộ | Lý do |
|---|---|---|
| Kiến thức Go (code, review, sửa lỗi) | samber/cc-skills-golang | 4.1k sao, 35+ skill Go chỉ là markdown, có eval (+40 điểm %), tool được giới hạn `Bash(go:*)` |
| Quy trình: yêu cầu → plan → TDD → review → debug | obra/superpowers | 338k sao, có trong marketplace chính thức của Anthropic (ghim commit) |
| Review spec/thiết kế Go trước khi code | spf13/go-skills → `go-spec-reviewer` | Do tác giả Cobra/Viper viết, chỉ markdown |
| Review PR nhiều góc nhìn | anthropics `pr-review-toolkit` hoặc `code-review` | Chính thức, mặc định chỉ in ra terminal |
| Hiểu code (go to definition, rename) | anthropics `gopls-lsp` | Chính thức, cần `go install golang.org/x/tools/gopls@latest` |

Cài trong Claude Code:

```
/plugin marketplace add samber/cc
/plugin install cc-skills-golang@samber
/plugin install superpowers@claude-plugins-official
/plugin install pr-review-toolkit@claude-plugins-official
/plugin install gopls-lsp@claude-plugins-official
/plugin marketplace add spf13/go-skills
/plugin install go-spec-reviewer@go-skills
```

## 2. Theo từng bước

### Đọc và phân tích requirement
- **superpowers `brainstorming`**: hỏi lại từng câu để làm rõ yêu cầu, viết spec, cho bạn duyệt từng đoạn. Không riêng Go.
- **Jeffallan/claude-skills `feature-forge`** (12.7k sao): workshop yêu cầu, user story, EARS, acceptance criteria. `spec-miner` đọc ngược spec từ code cũ.
- **anthropics `feature-dev`**: lệnh `/feature-dev` 7 bước (discovery → khám phá code → hỏi làm rõ → kiến trúc → code → review → tổng kết).
- **spf13 `go-spec-reviewer`**: review spec/RFC cho Go trước khi code (bắt over-engineering, thiếu nhánh lỗi, interface sai chỗ).

### Lên plan chi tiết
- **superpowers `writing-plans`**: plan từng bước 2–5 phút, TDD, đường dẫn file cụ thể.
- **existential-birds/beagle `write-plan` / `quick-plan` / `review-plan`** (93 sao): plan TDD, và review plan trước khi chạy.
- **johnqtcg/awesome-skills `writing-plans`** (32 sao): có dependency graph, rủi ro, rollback cho từng task.

### Code
- **samber `golang-how-to`, `golang-code-style`, `golang-error-handling`, `golang-concurrency`, `golang-testing`, `golang-safety`...**: kiến thức Go sâu, tách nhỏ theo chủ đề, chỉ nạp khi cần.
- **spf13 `go`**: Go "kiểu thư viện chuẩn", phản đối `internal/`, `pkg/` kiểu Java.
- **superpowers `test-driven-development`**: red/green TDD.
- **johnqtcg `tdd-workflow`, `unit-test`**: TDD dành riêng Go, cổng coverage.

### Review
- **johnqtcg `go-review-lead`**: điều phối 8 reviewer Go song song (security, concurrency, error, logic, performance, quality, test, observability). Gần nhất với mô hình Astra.
- **beagle `review-go`, `go-code-review`, `review-verification-protocol`**: review Go, bắt buộc kiểm chứng trước khi báo lỗi.
- **anthropics `pr-review-toolkit`**: 6 agent review (silent-failure-hunter, pr-test-analyzer...).
- **anthropics `code-review`**: 4 agent song song, lọc theo độ tin cậy. Chỉ đăng lên PR khi thêm `--comment`.
- **superpowers `requesting-code-review` / `receiving-code-review`**.

### Sửa lỗi
- **samber `golang-troubleshooting`**: pprof, Delve, race detector, GODEBUG, debug production.
- **superpowers `systematic-debugging`**: tìm nguyên nhân gốc trước khi sửa.
- **superpowers `verification-before-completion`** / **johnqtcg `go-verify-lead`**: chạy kiểm chứng trước khi báo xong.

## 3. Cần lưu ý về an toàn

- **obra/superpowers**: hook SessionStart chạy shell script mỗi phiên (chỉ đọc file skill, không gọi mạng). Phần "visual companion" của brainstorming mở server local và tải logo từ primeradiant.com kèm số phiên bản; tắt bằng `SUPERPOWERS_DISABLE_TELEMETRY=1`.
- **gopherguides/gopher-ai** (21 sao): có hook PreToolUse/PostToolUse/Stop chạy shell script; README gợi ý `curl ... | bash` để cài; skill `gopher-guides` cần API key trả phí; `ship` tự push và merge PR. Không khuyên dùng trừ khi bạn muốn tự động hóa issue → PR.
- **Jeffallan/claude-skills**: hook chạy file `guard.pyz` đóng gói sẵn qua `uv` (chỉ khi có ticket đang chạy). Nếu chỉ cần `feature-forge`, nên copy riêng SKILL.md thay vì cài cả plugin.
- **johnqtcg `go-verify-lead`, `go-review-lead`**: có script Python/shell chạy local. Không thấy gọi mạng.
- **samber, spf13, beagle (skill Go)**: chỉ markdown. samber có metadata gợi ý `go install` delve.
- **anthropics `security-guidance`** (không nằm trong bộ gợi ý): gửi diff đến model sau mỗi lượt, tốn token.

## 4. Ghép với Astra/Luna orchestrator

- Giữ `astra-orchestrator` làm điều phối. superpowers có `subagent-driven-development` và `using-superpowers` luôn được nạp đầu phiên, dễ tranh quyền với Astra. Nếu muốn tránh, copy riêng `brainstorming`, `writing-plans`, `systematic-debugging`, `verification-before-completion` (MIT) vào `.claude/skills/` thay vì cài cả plugin.
- Gắn skill vào từng subagent bằng trường `skills:` trong `.claude/agents/*.md`:
  - explorer: `golang-gopls`, `golang-project-layout`
  - worker: `golang-how-to`, `golang-error-handling`, `golang-concurrency`, `golang-testing`
  - tester: `golang-testing`, `golang-stretchr-testify`
  - reviewer: `golang-code-style`, `golang-safety`, `golang-security` (hoặc `go-review-lead` của johnqtcg)
  - researcher: `golang-pkg-go-dev`, `golang-stay-updated`
- samber và spf13 trái nhau về bố cục project (`internal/`). Nên chọn một bên làm chuẩn và ghi vào CLAUDE.md.

## 5. Chỗ còn thiếu

- Chưa có skill phân tích requirement **riêng cho Go** (map yêu cầu sang package, interface, API contract). Phải ghép `brainstorming` hoặc `feature-forge` với `go-spec-reviewer`.
- Chưa có skill plan nào hiểu Go module/package dependency sâu.
- samber `golang-temporal` vẫn đang làm dở.

## Nguồn

- https://github.com/samber/cc-skills-golang
- https://github.com/obra/superpowers
- https://github.com/spf13/go-skills
- https://github.com/anthropics/claude-plugins-official
- https://github.com/existential-birds/beagle
- https://github.com/johnqtcg/awesome-skills
- https://github.com/Jeffallan/claude-skills
- https://github.com/gopherguides/gopher-ai
- https://github.com/xobotyi/cc-foundry
- https://claudemarketplaces.com, https://claudepluginhub.com, https://skills.sh (trang tổng hợp dùng để tìm)
