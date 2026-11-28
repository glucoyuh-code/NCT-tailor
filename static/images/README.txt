ẢNH CỦA WEBSITE NCT TAILOR
==========================

Hiện chưa có ảnh chụp thật. Mỗi vị trí ảnh đang hiển thị một bản vẽ rập (pattern draft)
hoặc mẫu vải trong static/images/placeholders/, kèm nhãn nhỏ "Placeholder".

CÁCH THAY BẰNG ẢNH THẬT (không cần sửa template):
  Đặt file vào static/images/photography/ với đúng tên dưới đây (.jpg, .webp hoặc .png).
  Trang sẽ tự dùng ảnh thật và nhãn "Placeholder" tự biến mất.
  Danh sách slot và mô tả ảnh cần chụp: pages/content.py (hàm slot(...)) và pages/views.py (khóa "photo").

TRANG CHỦ
  hero.jpg                     Banner chính (ảnh cố định, header trong suốt nằm đè lên phần trên). Ảnh chiến dịch: người mẫu mặc suit navy, đứng ở 1/3 bên phải,
                               nền tối bên trái để đặt chữ. Ngang 16:9 hoặc rộng hơn, ≥ 2400px.
  category-suits.jpg           4:5   category-shirts.jpg   4:5   category-vests.jpg   4:5
  category-trousers.jpg        4:5   category-accessories.jpg 4:5
  collection-city-navy.jpg     3:4   collection-open-collar.jpg 3:4
  collection-black-tie.jpg     3:4   collection-ceremony.jpg 3:4
  booking.jpg                  Thợ may đo cho khách, gần vuông
  rental.jpg                   Tủ suit cho thuê trên móc, gần vuông
  story-conversation.jpg  story-measure.jpg  story-cloth.jpg  story-fitting.jpg   4:5
  feedback-1.jpg … feedback-16.jpg  Ảnh khách hàng trên "quả cầu" — CHỈ dùng khi khách đã đồng ý.
                               Ảnh lớn nhỏ / dọc ngang khác nhau đều được. Đổi số ô: FEEDBACK_COUNT.
                               Lời nhận xét và tên khách: pages/content.py → _feedback(...).

TRANG TRONG
  page-weddings, page-bespoke, page-atelier, page-alterations, page-contact,
  page-personal, page-group, page-try-on, page-collections, page-journal   (4:5)

Khuyến nghị: JPG/WebP chất lượng 80, cạnh dài 1600–2400px, đã nén (< 400 KB mỗi ảnh).
Các file .svg cũ (hero.svg, look-1.svg …) được giữ lại nhưng trang chủ không còn dùng.
