"""
Ảnh và video của website.

Mỗi "slot" là một vị trí ảnh trên trang. Khi chưa có ảnh thật, slot hiển thị
bản vẽ rập (SVG) trong static/images/placeholders/ kèm nhãn "Placeholder".

Để thay bằng ảnh thật: đặt file vào static/images/photography/<tên-slot>.jpg
(hoặc .webp / .png). Không cần sửa template — slot tự nhận ảnh mới.
"""

from django.contrib.staticfiles import finders

PHOTO_DIR = "images/photography"
PLACEHOLDER_DIR = "images/placeholders"
PHOTO_EXTENSIONS = ("webp", "jpg", "jpeg", "png")


def slot(name, alt, placeholder, brief):
    """
    name        tên file ảnh thật (không có đuôi), ví dụ "hero".
    alt         mô tả ảnh thật cho trình đọc màn hình.
    placeholder tên file SVG tạm trong static/images/placeholders/.
    brief       mô tả ngắn ảnh cần chụp — hiển thị trên nhãn placeholder.
    """
    for ext in PHOTO_EXTENSIONS:
        path = f"{PHOTO_DIR}/{name}.{ext}"
        if finders.find(path):
            return {"src": path, "alt": alt, "is_placeholder": False}
    return {
        "src": f"{PLACEHOLDER_DIR}/{placeholder}.svg",
        "alt": f"Placeholder artwork. Final photograph: {brief}",
        "is_placeholder": True,
        "brief": brief,
        "file": f"static/{PHOTO_DIR}/{name}.jpg",
    }


def video(name, poster_slot):
    """Video slot. Trả về src nếu static/video/<name>.mp4 tồn tại."""
    path = f"video/{name}.mp4"
    return {
        "src": path if finders.find(path) else "",
        "file": f"static/{path}",
        "poster": poster_slot,
    }
