# Bàn giao NCT Tailor cho Claude Code

Cập nhật ngày 03/12/2026. Repo `glucoyuh-code/NCT-tailor`. Các thay đổi dưới đây nằm trên nhánh `feature/wearo-tryon`. Hãy đọc mã trên nhánh này trước khi tiếp tục. Commit chức năng gần nhất là `98a7753`.

## Những gì đang có trên web

### Thử đồ ảo bằng Wearo

- Từ trang chi tiết sản phẩm, khách mở popup **Thử đồ ảo**, chọn ảnh JPG hoặc PNG, đồng ý xử lý rồi tạo ảnh. Django lấy ảnh trang phục từ danh mục NCT theo màu đang chọn.
- Django giới hạn upload, giữ ảnh khách trong bộ nhớ, chuẩn hóa JPEG và bỏ EXIF. Popup chặn bấm gửi lặp trong lúc xử lý.
- `pages/tryon_ai.py` gọi Wearo Direct API bằng `X-API-Key` và gửi hai ảnh Base64. Mã tải kết quả chỉ chấp nhận HTTPS trên hostname cấu hình, hỗ trợ URL công khai và URL có chữ ký của kho Wearo, không chuyển tiếp API key khi tải ảnh.
- Popup hiển thị ảnh trước và sau, cho tải xuống hoặc xóa. Bản lưu tại NCT thuộc phiên tạo ảnh và hết hạn sau 30 phút mặc định. Nút xóa chỉ xóa bản NCT. Wearo có thể giữ bản kết quả theo chính sách riêng.
- Khi lỗi, terminal phân biệt `Wearo generation:` với `Wearo result:`. Log chẩn đoán dùng mã HTTP hoặc loại lỗi, không chứa key, token hay URL ảnh.
- Lượt thử đồ thật đã thành công trên máy Windows của người dùng. Trước đó, Python từng báo `getaddrinfo failed` khi tra `api.wearo.io`. Sau khi xóa cache DNS Windows, web đã hiển thị ảnh kết quả. Một lượt thường thành công dùng 1 credit. Test mô phỏng không dùng credit.
- Các file chính gồm `pages/tryon_ai.py`, `pages/views.py`, `templates/partials/tryon_modal.html`, `static/js/tryon-ai.js` và `pages/tests_tryon.py`. Chatbot vẫn dùng Gemini trong `support/ai_chat.py` và đọc `GEMINI_API_KEY`.

### Đăng nhập chung và đăng ký khách

- `/account/login/` có một ô **Số điện thoại hoặc tên đăng nhập** và ô mật khẩu. Khách đăng nhập bằng số điện thoại, mặc định về `/account/`. Nhân viên hoặc quản lý đăng nhập bằng tên, mặc định về `/management/`.
- Khu quản lý chuyển người chưa đăng nhập sang trang chung. Tài khoản khách truy cập khu quản lý nhận HTTP 403. Quyền nhân viên theo vai trò vẫn được kiểm tra ở máy chủ.
- Nút **Đăng ký** riêng ở dưới form đăng nhập dẫn đến `/account/register/` và tạo tài khoản khách. Quản lý đầu tiên được tạo bằng `python manage.py createsuperuser`. Các tài khoản nội bộ tiếp theo được tạo trong **Nhân sự & phân quyền**.
- Các file chính gồm `accounts/forms.py`, `accounts/views.py`, `accounts/utils.py`, `templates/account/login.html` và `backoffice/permissions.py`.

### Trang Quy trình may đo

- `/process/` đọc lựa chọn ngôn ngữ đã lưu trong trình duyệt (`nct.locale`) và đổi tiêu đề, mô tả, nút đặt lịch và các bước giữa tiếng Việt và tiếng Anh. Đổi ngôn ngữ trên trang cập nhật ngay. Phạm vi hiện tại là nội dung trang quy trình, chưa có dịch toàn bộ website.
- Banner đã được thu gọn trên desktop và mobile. Trang dùng lại ảnh rập may `static/images/photography/story-measure.webp` theo lựa chọn cuối của người dùng. Ảnh máy may và kéo đã được bỏ khỏi phương án banner.
- Các file chính gồm `pages/views.py`, `templates/page.html`, `static/js/main.js` và `static/css/style.css`.

## Chạy trên máy cá nhân

Dùng Python 3.12 trở lên. Mở thư mục có `manage.py` trên đúng nhánh, rồi chạy trong môi trường ảo của dự án:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Để dùng Wearo, sao chép `.env.example` thành `.env` cạnh `manage.py`, rồi điền `WEARO_API_KEY` một lần. Mẫu đã có `WEARO_RESULT_HOST` và `WEARO_ORIGIN` cho máy cá nhân. Biến môi trường của tiến trình được ưu tiên nếu trùng với giá trị trong `.env`. Git bỏ qua `.env`. Trên máy mới, cần cấu hình key tại máy đó. Xem thêm [hướng dẫn chạy](HUONG-DAN-CHAY.md).

## Kiểm tra và phần còn mở

- Bộ test Django đầy đủ đã qua 272 test sau thay đổi đăng nhập chung. Sau phần ngôn ngữ, nhóm `pages` qua 60 test. Các cập nhật nút đăng ký và banner cũng đã được kiểm tra bằng Django test client.
- Chạy `python manage.py test` sau thay đổi mới. Dùng test mô phỏng cho Wearo khi phát triển để giữ credits.
- Hosting miễn phí từng được thảo luận, chưa triển khai bản public. Nếu nhận yêu cầu deploy, kiểm tra cấu hình production, cơ sở dữ liệu và media lưu bền, biến môi trường máy chủ và timeout cho Wearo.
