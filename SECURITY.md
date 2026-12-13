# Bảo mật repo

- Không commit API key, token, mật khẩu, file `.env`. Dùng `.env.example` với giá trị giả.
- Dữ liệu trong `data/` là **dữ liệu giả** (tên, SĐT, địa chỉ hư cấu). Không đưa dữ liệu khách hàng thật vào repo.
- Bật hook kiểm tra secret trước khi commit: `sh scripts/install_hooks.sh`.
- Nếu lỡ commit secret: **thu hồi/đổi key ngay** (xóa khỏi lịch sử git là chưa đủ vì key đã lộ), sau đó mới dọn lịch sử.
- Bật *Secret scanning* và *Push protection* trong GitHub: Settings → Code security.
