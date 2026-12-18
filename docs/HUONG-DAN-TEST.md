# Hướng dẫn chạy thử orchestrator

Làm lần lượt từ bước 1 đến bước 5 với worker thường trước. Khi phần đó chạy ổn mới thử Kiro ở bước 6.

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

Chọn tin tưởng thư mục khi được hỏi, rồi gõ `/agents`. Phải thấy đủ: explorer, worker, kiro-worker, tester, reviewer, researcher.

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

## Khi gặp lỗi

Ghi lại bước bị lỗi và dán nguyên thông báo lỗi để sửa tiếp.
