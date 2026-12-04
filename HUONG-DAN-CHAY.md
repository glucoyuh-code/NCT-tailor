# Hướng dẫn chạy website NCT Tailor trên máy tính

## 1. Cài Python (chỉ làm một lần)

- Tải Python **3.12 trở lên** tại https://www.python.org/downloads/
- **Windows:** khi cài, nhớ tick ô **"Add python.exe to PATH"** ở màn hình đầu tiên.

## 2. Tải code về

- Mở https://github.com/glucoyuh-code/NCT-tailor
- Giữ nhánh **`main`** (nhánh mặc định)
- Bấm nút xanh **Code** → **Download ZIP** → giải nén ra một thư mục (ví dụ trên Desktop)

## 3. Mở cửa sổ lệnh tại thư mục code

- **Windows:** mở thư mục vừa giải nén (thư mục có file `manage.py`), bấm vào thanh địa chỉ phía trên, gõ `cmd` rồi Enter.
- **macOS:** chuột phải vào thư mục → **Services / Dịch vụ** → **New Terminal at Folder**.

## 4. Cài thư viện (chỉ làm một lần)

Windows:

    py -m pip install -r requirements.txt

macOS:

    python3 -m pip install -r requirements.txt

## 5. Tạo database (làm một lần, và mỗi khi tải bản code mới)

Database lưu các lịch hẹn khách đặt.

Windows:

    py manage.py migrate

macOS:

    python3 manage.py migrate

Tạo dữ liệu mẫu và tài khoản test (làm một lần, sau khi migrate):

    py manage.py seed_demo

(macOS: `python3 manage.py seed_demo`). Tài khoản: `quanly` / `nhanvien` / `kho`,
khách đăng nhập bằng SĐT `0905000001`, mật khẩu chung `demo12345`.

## 6. Chạy website

Windows:

    py manage.py runserver

macOS:

    python3 manage.py runserver

Mở trình duyệt, vào **http://127.0.0.1:8000/**

- Nếu thấy dòng chữ đỏ "You have unapplied migration(s)", hãy làm lại bước 5.
- Muốn tắt website: quay lại cửa sổ lệnh, bấm **Ctrl + C**.
- Lần sau chỉ cần làm lại bước 3 và 6.

## Admin Panel (quản lý cửa hàng)

1. Tạo tài khoản Quản lý đầu tiên (một lần): `py manage.py createsuperuser`
   (macOS: `python3 manage.py createsuperuser`).
2. Vào **http://127.0.0.1:8000/management/** và đăng nhập bằng tên người dùng ở trang đăng nhập chung.
3. Vào **Nhân sự & phân quyền** để tạo tài khoản cho nhân viên và chọn vai trò:
   - **Quản lý**: toàn quyền, báo cáo, cài đặt, nhân sự.
   - **Nhân viên cửa hàng**: khách hàng, yêu cầu, lịch hẹn, đơn may, chỉnh sửa & hậu mãi,
     đơn mua online, hỗ trợ khách hàng, sản phẩm; chỉ **xem** kho vải.
   - **Nhân viên kho**: kho vải — thêm/sửa vải, nhập, xuất, điều chỉnh tồn.
4. **Cài đặt**: sửa địa chỉ, giờ mở cửa, số điện thoại, mạng xã hội hiển thị trên website.
5. **Sản phẩm & CMS**: nhập giá và bật “Cho phép mua online” để sản phẩm có nút “Thêm vào giỏ”.
6. **Tài khoản website của khách**: khách tự đăng ký tại /account/register/ bằng số điện thoại.
   Đơn may / lịch hẹn cũ chỉ hiện cho khách sau khi nhân viên **gọi xác minh** rồi bấm “Liên kết”
   ở trang chi tiết khách hàng (mục Tài khoản website). Khách quên mật khẩu: bấm “Đặt lại mật khẩu”
   ở đó, đọc mật khẩu tạm cho khách — khách phải đổi mật khẩu khi đăng nhập.

Ảnh tải lên (ảnh vải, ảnh sản phẩm) lưu trong thư mục `media/` — thư mục này không đưa lên GitHub,
hãy sao lưu riêng. Khung giờ nhận khách sửa trong `pages/content.py` → `BOOKING_SLOTS`.

## Thay ảnh

Đặt ảnh vào `static/images/photography/` với đúng tên file (xem `static/images/README.txt`),
rồi tải lại trang. Lời nhận xét khách hàng: `pages/content.py` → `FEEDBACK_TEXT`.

## Thử đồ ảo bằng AI (Wearo)

Nếu chạy trên máy cá nhân, sao chép `.env.example` thành `.env` trong thư mục
có `manage.py`. Dán key Wearo sau dấu `=` ở dòng `WEARO_API_KEY=`, lưu file
và chạy `python manage.py runserver`. Git bỏ qua `.env` để giữ key trên máy bạn.

Nếu chạy trên hosting, đặt các biến sau trong phần cấu hình của hosting.
Biến đã đặt bên ngoài Django được ưu tiên hơn giá trị trong `.env`:

- `WEARO_API_KEY`: khóa Direct API từ Dashboard Wearo.
- `WEARO_RESULT_HOST`: hostname chính xác của kho ảnh trong `resultUrl` do Wearo xác nhận, không kèm scheme, cổng hay đường dẫn.
- `WEARO_ORIGIN`: origin của website NCT (ví dụ `https://shop.example.com`) nếu khóa giới hạn miền. Origin này phải được cho phép trong Dashboard.

Môi trường phải truy cập được `api.wearo.io` và hostname kho ảnh. API xử lý đồng bộ,
nên timeout của proxy và máy chủ ứng dụng cần đủ cho yêu cầu tạo và tải ảnh.
Chế độ thử thông thường dùng một credit theo tài liệu Wearo.

NCT tải bản kết quả về để phục vụ theo phiên khách và dọn ảnh cục bộ bằng
`python manage.py cleanup_tryon`. Lên lịch chạy lệnh này định kỳ trên máy chủ.
Wearo trả URL công khai và không tự xóa ảnh kết quả theo lịch. Nút xóa của NCT
chỉ xóa bản cục bộ.

## Chatbot "Hỏi NCT" dùng Gemini

- Đặt biến môi trường `GEMINI_API_KEY` cho chatbot. Mô hình văn bản Flash có hạn mức **miễn phí**.
- Câu hỏi quen thuộc (dịch vụ, đặt lịch, địa chỉ, giá theo tên sản phẩm, tra cứu đơn OD…, gặp nhân viên) vẫn do bộ luật trả lời.
  Câu hỏi khác (tư vấn phối đồ, chọn kiểu, chọn sản phẩm theo dịp…) được gửi cho Gemini kèm dữ liệu thật của website.
- Số điện thoại, email trong tin nhắn được che trước khi gửi cho Google. Không ghi nội dung chat hay API key vào log.
- Chưa có key, hết hạn mức hoặc lỗi mạng → chatbot tự quay về câu trả lời theo luật, web không bị lỗi.
- Đổi mô hình: biến môi trường `GEMINI_CHAT_MODEL` (mặc định `gemini-flash-latest`). Tắt AI: `CHAT_AI_ENABLED=0`.
- Giới hạn mặc định 20 câu trả lời AI mỗi IP / 10 phút (`CHAT_AI_RATE_LIMIT` trong `config/settings.py`).
- Kiểm tra nhanh key và mô hình:

```
py manage.py chat_ai_test "Đi đám cưới buổi tối nên mặc suit màu gì?"
```

## Dùng MySQL thay cho SQLite (bản nộp bài)

Mặc định website dùng SQLite (file `db.sqlite3`, không cần cài gì). Để chạy trên MySQL kèm dữ liệu mẫu
và tài khoản test, xem **[database/README.md](database/README.md)**. Tóm tắt:

    mysql -u root -p < database/nct_tailor.sql

Sau đó trong `.env` đặt `DB_ENGINE=mysql` và `DB_PASSWORD=...`, rồi chạy `py manage.py runserver`.
Tài khoản test `quanly` / `nhanvien` / `kho`, khách `0905000001`. Mật khẩu chung `demo12345`.
