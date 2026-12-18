# Hướng dẫn chạy thử orchestrator

Làm lần lượt từ bước 1 đến bước 5 với worker thường trước. Khi phần đó chạy ổn mới thử Kiro ở bước 6 và OpenRouter ở bước 7.

## 1. Chuẩn bị

Cần có trên máy: `git`, `python3`, `jq`, Claude Code (`claude`) đã đăng nhập.

```sh
git clone https://github.com/thietlvv/claude-astra-luna-orchestrator
cd claude-astra-luna-orchestrator
python3 tests/test_setup.py
python3 tests/test_readonly_hook.py
python3 tests/test_token_usage.py
```

Ba lệnh test phải qua hết. Nếu không có `jq`, explorer và reviewer sẽ bị chặn mọi lệnh Bash.

## 2. Cài vào một repo thử

Dùng một repo nhỏ có sẵn test, không dùng repo đang làm thật.

```sh
./setup.sh --list
./setup.sh --target ../repo-thu --profile pro
```

Kiểm tra: trong `../repo-thu` có thư mục `.claude/` (agents, skills, hooks, settings.json) và `CLAUDE.md` có nhắc tới `astra-orchestrator`.

## 3. Mở Claude Code

```sh
cd ../repo-thu
claude
```

Chọn tin tưởng thư mục khi được hỏi, rồi gõ `/agents`. Phải thấy đủ: explorer, worker, kiro-worker, openrouter-worker, tester, reviewer, researcher.

## 4. Chạy một việc nhỏ

```text
/astra-orchestrator Thêm hàm kiểm tra email hợp lệ kèm test. Dùng explorer để tìm chỗ đặt, worker để viết, tester và reviewer để kiểm tra.
```

Cần để ý:

- Root có chia việc cho đúng các vai không.
- Explorer và reviewer chỉ đọc: nếu chúng định ghi file hoặc chạy lệnh ghi, hook phải chặn.
- Tester chạy test thật và báo kết quả.
- Sau cùng root tự kiểm tra lại trước khi báo xong.

## 5. Xem token

Thoát phiên Claude Code, rồi trong thư mục orchestrator:

```sh
python3 scripts/token_usage.py --list
python3 scripts/token_usage.py --latest
```

Nếu bảng ra số theo từng vai và từng model, script đã đọc được log thật. Trong phiên, `/cost` và `/usage` cho số trực tiếp.

## 6. Thử Kiro (tùy chọn)

```sh
curl -fsSL https://cli.kiro.dev/install | bash
kiro-cli login
kiro-cli whoami
```

Trên Linux cài thêm Bubblewrap (`bwrap`). Sau đó chạy lại bước 4 và thêm vào cuối lệnh: `Dùng Kiro cho phần viết code.`

Cần để ý: kiro-worker có gọi được `kiro-cli`, có liệt kê file Kiro đã sửa, và tester, reviewer vẫn kiểm tra kết quả. Xem credit còn lại bằng `/usage` trong `kiro-cli`.

Lưu ý: điều khoản của Kiro cấm dùng gói qua "third-party automation harnesses". Wrapper gọi `kiro-cli` chính chủ, nhưng nên tự đọc điều khoản trước khi dùng thường xuyên.

## 7. Thử OpenRouter (tùy chọn)

Đặt hai biến này trong chính shell sẽ mở Claude Code. Không ghi khóa vào repo, `.claude/settings.json` hay file `.env`.

```sh
export OPENROUTER_API_KEY=...        # lấy ở openrouter.ai/keys
export OPENROUTER_MODEL=<model id>   # chọn ở openrouter.ai/models
```

Cài lại vào repo thử rồi mở Claude Code từ shell đó:

```sh
./setup.sh --target ../repo-thu --profile pro --yes
cd ../repo-thu
claude
```

Chạy lại bước 4 và thêm vào cuối lệnh: `Dùng OpenRouter cho phần viết code.`

Cần để ý: openrouter-worker có báo model đã dùng và các file đã sửa, model có gọi công cụ sai hay sửa file lộn xộn không, và tester, reviewer vẫn kiểm tra kết quả. Số tiền đã tốn xem ở trang Activity của OpenRouter, không xem con số Claude Code in ra.

Nếu sandbox của Claude Code chặn phiên con kết nối tới `openrouter.ai`, Claude Code sẽ hỏi trước khi chạy ngoài sandbox.

## Khi gặp lỗi

Ghi lại bước bị lỗi và dán nguyên thông báo lỗi để sửa tiếp.
