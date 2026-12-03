# Cơ sở dữ liệu NCT Tailor (MySQL)

`nct_tailor.sql` là bản xuất (mysqldump) của **toàn bộ CSDL kèm dữ liệu mẫu**: cấu trúc bảng do Django
migration tạo ra và dữ liệu giả lập tạo bởi `python manage.py seed_demo`. Không có dữ liệu khách thật.

## Môi trường

| Thành phần | Phiên bản |
|---|---|
| Hệ điều hành | Windows 10/11 (đã chạy thử cả Linux) |
| Python | 3.13 |
| Django | 6.1 |
| CSDL | MySQL 8.0.31 trở lên (đã chạy 8.0.43; tương thích MariaDB 10.11), bảng mã utf8mb4 |
| Thư viện chính | PyMySQL, cryptography (AES-256-GCM), bcrypt |

## Cách import và chạy

1. Import (lệnh tự tạo database `nct_tailor`). Mở thư mục code trong VS Code, vào **Terminal → New Terminal**:

       cmd /c "mysql -u root -p < database\nct_tailor.sql"

   (Terminal mặc định của VS Code trên Windows là PowerShell, nó không hiểu dấu `<`, nên phải bọc trong `cmd /c`.
   Nếu báo `mysql is not recognized`, dùng MySQL Workbench: **File → Open SQL Script** chọn file rồi bấm ⚡ Execute.)

2. Sao chép `.env.example` thành `.env` và sửa:

       DB_ENGINE=mysql
       DB_NAME=nct_tailor
       DB_USER=root
       DB_PASSWORD=<mật khẩu MySQL của bạn>
       DB_HOST=127.0.0.1
       DB_PORT=3306
       DJANGO_SECRET_KEY=
       FIELD_ENCRYPTION_KEY=

   Hai dòng cuối để **trống** (không ghi gì sau dấu `=`, kể cả ghi chú) thì mới đọc được dữ liệu mẫu.

3. Cài thư viện và chạy:

       py -m pip install -r requirements.txt
       py manage.py runserver

4. Mở http://127.0.0.1:8000/ (website) và http://127.0.0.1:8000/management/ (quản trị).

Không dùng file .sql? Có thể tạo CSDL trống rồi chạy `py manage.py migrate` và `py manage.py seed_demo`.

## Tài khoản test (mật khẩu chung: `demo12345`)

| Vai trò | Đăng nhập | Thấy được |
|---|---|---|
| Quản lý | `quanly` | Toàn quyền, báo cáo doanh thu, nhân sự, cài đặt |
| Nhân viên cửa hàng | `nhanvien` | Khách hàng, yêu cầu, lịch hẹn, đơn may, đơn online, hậu mãi, hỗ trợ |
| Nhân viên kho | `kho` | Kho vải: nhập, xuất, điều chỉnh tồn |
| Khách hàng (website) | SĐT `0905000001` | Trang tài khoản khách: đơn may, lịch hẹn |

## Dữ liệu mẫu có gì

- 6 khách hàng (có số đo), 4 yêu cầu dịch vụ.
- 6 đơn may ở nhiều giai đoạn: tiếp nhận, cắt may, chờ thử, chỉnh sửa (1 đơn **trễ hẹn**), đã bàn giao.
- 6 lịch hẹn: hôm nay, sắp tới, đã đến, không đến.
- 4 đơn mua online, 3 phiếu chỉnh sửa, 2 yêu cầu hỗ trợ.
- 5 loại vải, trong đó 1 loại **sắp hết** (Linen Ghi Xám 2,4 m) và 1 loại **hết hàng**.

Ngày tháng trong dữ liệu tính theo ngày xuất file, nên vài lịch "hôm nay" sẽ thành ngày đã qua.
Muốn dữ liệu khớp với hôm nay thì dùng CSDL trống rồi chạy `migrate` và `seed_demo`.

## Bảo mật dữ liệu

- **Mật khẩu**: băm bằng bcrypt (`bcrypt_sha256$$2b$12$...` trong bảng `auth_user`).
- **Số điện thoại và số đo khách**: mã hóa AES-256-GCM. Trong DB các giá trị có dạng `aes256gcm$...`.
  Việc tìm theo SĐT dùng cột `phone_index` (HMAC-SHA256), nên không cần giải mã cả bảng.
- Khóa mã hóa đọc từ `FIELD_ENCRYPTION_KEY`. Khi để trống, khóa được suy ra từ `DJANGO_SECRET_KEY`
  (bản demo), nên phải để trống cả hai biến khi dùng file .sql này. Khi triển khai thật cần đặt khóa riêng: `py manage.py shell -c "from config.crypto import new_key; print(new_key())"`.
  **Mất khóa thì không giải mã lại được dữ liệu.**
