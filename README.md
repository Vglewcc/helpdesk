# Helpdesk Agent tối thiểu — Lab Buổi 1 (sườn)

## 1. Doanh nghiệp hư cấu

TODO: tên + mô tả 1–2 câu về doanh nghiệp của bạn.

### 5 loại yêu cầu khách hay gửi

| # | Loại yêu cầu (intent) | Ví dụ khách hỏi |
|---|------------------------|-----------------|
| 1 | TODO | TODO |
| 2 | TODO | TODO |
| 3 | TODO | TODO |
| 4 | TODO | TODO |
| 5 | TODO | TODO |

## Cấu trúc

```
helpdesk/schemas.py   # Yêu cầu 2
helpdesk/tools.py     # Yêu cầu 3
helpdesk/agent.py     # Yêu cầu 4
run_samples.py        # Yêu cầu 5
runs/buoi1.txt        # Output yêu cầu 5
data/*.json           # Dữ liệu GIẢ
```

## Thiết lập

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sh scripts/install_hooks.sh   # BẮT BUỘC: bật hook quét secret trước mỗi commit
cp .env.example .env          # chỉ khi cần API key; .env không bao giờ được commit
```

## Quy trình commit (mỗi yêu cầu nhỏ 1 commit)

```bash
git add README.md          && git commit -m "docs: doanh nghiệp + 5 loại yêu cầu (yêu cầu 1)"
git add helpdesk/schemas.py && git commit -m "feat: schema Pydantic phân loại ý định (yêu cầu 2)"
git add helpdesk/tools.py data && git commit -m "feat: 2 tool tra đơn hàng, tồn kho (yêu cầu 3)"
git add helpdesk/agent.py   && git commit -m "feat: vòng lặp có ngân sách bước và phát hiện lặp (yêu cầu 4)"
git add run_samples.py runs/buoi1.txt && git commit -m "feat: chạy 3 câu mẫu, lưu runs/buoi1.txt (yêu cầu 5)"
```

Luôn `git add` từng file cụ thể, tránh `git add -A` / `git add .` để không vô tình đưa file lạ vào repo.

## Bảo mật

Xem [SECURITY.md](SECURITY.md). Tóm tắt: không commit `.env`, key, token; dữ liệu chỉ là dữ liệu giả; hook cục bộ và GitHub Actions (gitleaks) quét secret.
