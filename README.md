# NCT Tailor

NCT Tailor là website giới thiệu sản phẩm và dịch vụ may đo của nhà may NCT tại Đà Nẵng. Khách hàng có thể xem danh mục, đặt lịch tư vấn, theo dõi đơn hàng và thử đồ ảo trên ảnh. Nhân viên có khu vực quản lý sản phẩm, khách hàng, đơn hàng và kho vải.

## Công nghệ sử dụng

| Thành phần | Công nghệ |
| --- | --- |
| Backend | Python 3.12 trở lên, Django 6.1 |
| Giao diện | Django Templates, HTML, CSS và JavaScript |
| Cơ sở dữ liệu khi chạy trên máy cá nhân | SQLite |
| Xử lý ảnh và gọi API | Pillow, Requests |
| Thử đồ ảo | Wearo Direct API |
| Chatbot hỗ trợ khách hàng | Google Gemini qua `google-genai` |

## Cài đặt và chạy trên máy

### 1. Chuẩn bị

Cài [Python](https://www.python.org/downloads/) phiên bản 3.12 trở lên và [Git](https://git-scm.com/downloads). Đăng nhập bằng tài khoản GitHub có quyền truy cập repo nếu Git yêu cầu.

### 2. Tải mã nguồn

```sh
git clone https://github.com/glucoyuh-code/NCT-tailor.git
cd NCT-tailor
```

Nếu đã clone bằng VS Code, mở thư mục dự án có file `manage.py` và chọn **Terminal → New Terminal**.

### 3. Tạo môi trường ảo và cài thư viện

**Windows (PowerShell)**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS hoặc Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 4. Tạo cơ sở dữ liệu và chạy web

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

**macOS hoặc Linux** (trong môi trường ảo đã bật)

```bash
python manage.py migrate
python manage.py runserver
```

Mở [trang chủ](http://localhost:8000/) trong trình duyệt. Nhấn **Ctrl+C** trong terminal để dừng web.

| Trang | Đường dẫn trên máy cá nhân |
| --- | --- |
| Trang chủ | [`/`](http://localhost:8000/) |
| Danh mục suit | [`/suits/`](http://localhost:8000/suits/) |
| Đăng nhập và đăng ký khách | [`/account/login/`](http://localhost:8000/account/login/) · [`/account/register/`](http://localhost:8000/account/register/) |
| Khu quản lý | [`/management/`](http://localhost:8000/management/) |

### 5. Tạo tài khoản quản lý nếu cần

Mở thêm một terminal trong thư mục dự án. Trên Windows, chạy `.\.venv\Scripts\python.exe manage.py createsuperuser`. Trên macOS hoặc Linux, bật môi trường ảo rồi chạy `python manage.py createsuperuser`. Nhập tên đăng nhập và mật khẩu theo hướng dẫn, sau đó vào [khu quản lý](http://localhost:8000/management/).

## Cấu hình AI tùy chọn

Bạn có thể mở web, xem sản phẩm và dùng các tính năng chính trước khi cấu hình API key. Để dùng tích hợp AI, đặt các biến môi trường sau trước khi chạy Django:

| Biến | Dùng cho |
| --- | --- |
| `WEARO_API_KEY` | API key phía máy chủ để tạo ảnh thử đồ |
| `WEARO_RESULT_HOST` | Tên miền kho ảnh trả về từ Wearo, không kèm `https://` hay đường dẫn |
| `WEARO_ORIGIN` | Địa chỉ website được Wearo cho phép nếu API key có giới hạn miền, ví dụ `http://localhost:8000` |
| `GEMINI_API_KEY` | Thêm khả năng trả lời bằng Gemini cho chatbot |

Giữ API key trên máy bạn hoặc trong phần cấu hình của dịch vụ hosting. Xem [hướng dẫn chạy chi tiết](HUONG-DAN-CHAY.md) để biết thêm về Wearo, chatbot và khu quản lý.
