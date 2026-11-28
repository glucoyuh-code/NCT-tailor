VIDEO CHUYỂN MÙA (Section 05 trang chủ)
=======================================
Đặt file: static/video/seasonal-voyage.mp4

Nội dung: con tàu di chuyển liên tục qua khung cảnh giao mùa, có tuyết rơi; vòng lặp liền mạch
(không thấy điểm bắt đầu / kết thúc). Nếu video đã có tuyết, đặt VOYAGE_SNOW_OVERLAY = False
trong pages/content.py để tắt lớp tuyết vẽ thêm.
Kỹ thuật: H.264 MP4, không tiếng, 21:9 (ví dụ 2520×1080) hoặc 16:9, 20–40 giây, lặp mượt,
dưới ~8 MB. Ảnh poster: static/images/placeholders/voyage-poster.svg (có thể thay).

Khi file tồn tại, template tự dùng <video autoplay muted loop playsinline> thay cho
cảnh minh hoạ CSS. Không cần sửa code.
