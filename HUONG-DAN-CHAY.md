# Hướng dẫn chạy website NCT Tailor trên máy tính

## 1. Cài Python (chỉ làm một lần)

- Tải Python **3.12 trở lên** tại https://www.python.org/downloads/
- **Windows:** khi cài, nhớ tick ô **"Add python.exe to PATH"** ở màn hình đầu tiên.

## 2. Tải code về

- Mở https://github.com/glucoyuh-code/NCT-tailor
- Bấm nút chọn nhánh (góc trên bên trái, đang ghi `main`) → chọn **`claude/tender-bardeen-5hflh6`**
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

## 6. Chạy website

Windows:

    py manage.py runserver

macOS:

    python3 manage.py runserver

Mở trình duyệt, vào **http://127.0.0.1:8000/**

- Nếu thấy dòng chữ đỏ "You have unapplied migration(s)", hãy làm lại bước 5.
- Muốn tắt website: quay lại cửa sổ lệnh, bấm **Ctrl + C**.
- Lần sau chỉ cần làm lại bước 3 và 6.

## Xem lịch hẹn khách đã đặt

Tạo tài khoản quản trị một lần: `py manage.py createsuperuser` (macOS: `python3 manage.py createsuperuser`),
rồi vào http://127.0.0.1:8000/admin/ → **Lịch hẹn**.
Khung giờ nhận khách sửa trong `pages/content.py` → `BOOKING_SLOTS`.

## Thay ảnh

Đặt ảnh vào `static/images/photography/` với đúng tên file (xem `static/images/README.txt`),
rồi tải lại trang. Lời nhận xét khách hàng: `pages/content.py` → `FEEDBACK_TEXT`.

## Thử đồ ảo bằng AI (Gemini)

Nút **Thử đồ ảo** nằm trên trang chi tiết từng bộ suit. Cần API key của Google Gemini
(tạo tại https://aistudio.google.com/apikey). Không ghi key vào code; đặt biến môi trường
trong cửa sổ lệnh **trước khi** chạy `runserver`:

Windows (cmd):

    set GEMINI_API_KEY=key_cua_ban
    py manage.py runserver

macOS:

    export GEMINI_API_KEY=key_cua_ban
    python3 manage.py runserver

Không có key: nút vẫn hiện nhưng khách sẽ nhận thông báo "tạm thời chưa sẵn sàng".
Đổi model (nếu cần): đặt thêm `GEMINI_TRYON_MODEL`. Các giới hạn khác nằm cuối `config/settings.py`.
Ảnh kết quả lưu tạm ở thư mục `var/tryon/` và tự xóa sau 30 phút; trên máy chủ thật nên chạy
`python3 manage.py cleanup_tryon` định kỳ (cron 10–15 phút một lần).
