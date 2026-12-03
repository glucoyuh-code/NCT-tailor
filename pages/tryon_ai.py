"""
Thử đồ ảo bằng AI (Wearo) — bản MVP.

Luồng: trang chi tiết sản phẩm (mọi danh mục) → popup → khách tải ảnh toàn thân + đồng ý →
máy chủ kiểm tra ảnh, lấy ảnh sản phẩm từ database (catalog.ProductImage),
gửi cả hai ảnh cho Wearo → lưu tạm ảnh kết quả → trả đường dẫn.

Nguyên tắc dữ liệu:
- API key chỉ đọc từ biến môi trường WEARO_API_KEY, không bao giờ gửi ra
  trình duyệt và không ghi vào log.
- Ảnh khách tải lên KHÔNG ghi xuống đĩa: chỉ đọc trong bộ nhớ, bỏ EXIF (vị trí
  GPS...) rồi gửi đi.
- Chỉ ảnh kết quả được lưu tạm trong TRYON_TMP_DIR (ngoài static/, không có
  URL công khai), gắn với phiên của khách, tự xóa sau TRYON_TTL_MINUTES.
- Ảnh trang phục luôn lấy từ sản phẩm phía máy chủ, khách không tự gửi.
"""

import base64
import io
import logging
import re
import time
import uuid
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import requests

from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.files.uploadhandler import MemoryFileUploadHandler, SkipFile, StopUpload
from PIL import Image, ImageOps, UnidentifiedImageError

# Chặn ảnh "bom giải nén" (kích thước khai báo cực lớn).
Image.MAX_IMAGE_PIXELS = 50_000_000

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/jpg", "image/pjpeg", "image/png"}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG"}
MIN_SIDE = 256          # ảnh nhỏ hơn thì AI không đủ chi tiết
SEND_MAX_SIDE = 2048    # thu nhỏ trước khi gửi để nhanh và rẻ hơn
SESSION_KEY = "tryon_results"

logger = logging.getLogger(__name__)

WEARO_ENDPOINT = "https://api.wearo.io/functions/v1/tryon-api"
MIN_WEARO_IMAGE_BYTES = 1024
MAX_RESULT_BYTES = 16 * 1024 * 1024
CLOTHING_TYPES = {
    "suits": "Suit",
    "weddings": "Wedding Suit",
    "shirts": "Shirt",
    "vests": "Waistcoat",
    "trousers": "Trousers",
    "accessories": "Accessory",
}


class TryOnError(Exception):
    """Lỗi có thông điệp an toàn để hiển thị cho khách."""

    def __init__(self, message, status=400, code="invalid"):
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code


# ---------------------------------------------------------------- cấu hình

def max_upload_bytes():
    return getattr(settings, "TRYON_MAX_UPLOAD_MB", 5) * 1024 * 1024


def ttl_seconds():
    return getattr(settings, "TRYON_TTL_MINUTES", 30) * 60


def tmp_dir():
    path = Path(settings.TRYON_TMP_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def api_key():
    import os

    return os.environ.get("WEARO_API_KEY", "").strip()


# ---------------------------------------------------------- kiểm tra ảnh

class TryOnUploadHandler(MemoryFileUploadHandler):
    """Giữ một ảnh khách trong RAM và chặn ảnh quá lớn ngay khi nhận."""

    too_large = False
    has_photo = False

    def handle_raw_input(self, input_data, META, content_length, boundary, encoding=None):
        self.activated = True

    def new_file(self, field_name, *args, **kwargs):
        if field_name != "photo" or self.has_photo:
            raise SkipFile()
        self.has_photo = True
        super().new_file(field_name, *args, **kwargs)

    def receive_data_chunk(self, raw_data, start):
        if start + len(raw_data) > max_upload_bytes():
            self.too_large = True
            self.file.close()
            raise StopUpload()
        return super().receive_data_chunk(raw_data, start)


def upload_too_large():
    return TryOnError(
        f"Ảnh quá lớn. Vui lòng chọn ảnh tối đa {max_upload_bytes() // (1024 * 1024)}MB.",
        status=413, code="too_large",
    )


def _to_jpeg_bytes(img, max_side=SEND_MAX_SIDE):
    """Chuyển về RGB, thu nhỏ nếu cần, mã hóa lại JPEG (không còn EXIF)."""
    if img.mode not in ("RGB", "L"):
        background = Image.new("RGB", img.size, (255, 255, 255))
        rgba = img.convert("RGBA")
        background.paste(rgba, mask=rgba.split()[-1])
        img = background
    else:
        img = img.convert("RGB")
    img.thumbnail((max_side, max_side), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=90)
    return out.getvalue()


def validate_person_image(upload):
    """
    Kiểm tra ảnh khách tải lên và trả về JPEG đã làm sạch (bytes).
    Kiểm tra: có file, dung lượng, đuôi file, MIME khai báo, nội dung thật
    (Pillow đọc được và đúng là JPEG/PNG), kích thước tối thiểu.
    """
    if upload is None:
        raise TryOnError("Vui lòng chọn một ảnh toàn thân.", code="missing_file")

    limit = max_upload_bytes()
    if upload.size > limit:
        raise upload_too_large()
    if upload.size == 0:
        raise TryOnError("File ảnh trống.", code="empty")

    ext = Path(upload.name or "").suffix.lower().lstrip(".")
    if ext not in ALLOWED_EXTENSIONS:
        raise TryOnError("Chỉ nhận ảnh JPG, JPEG hoặc PNG.", status=415, code="bad_type")
    if (upload.content_type or "").lower() not in ALLOWED_CONTENT_TYPES:
        raise TryOnError("Chỉ nhận ảnh JPG, JPEG hoặc PNG.", status=415, code="bad_type")

    data = upload.read()
    try:
        # verify() phát hiện file hỏng / giả mạo; sau verify phải mở lại.
        with Image.open(io.BytesIO(data)) as probe:
            fmt = probe.format
            probe.verify()
        if fmt not in ALLOWED_PIL_FORMATS:
            raise TryOnError("Nội dung file không phải ảnh JPG hoặc PNG.", status=415, code="bad_content")
        img = Image.open(io.BytesIO(data))
        img.load()
    except TryOnError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise TryOnError("Không đọc được ảnh. File có thể bị hỏng hoặc không phải ảnh.", status=415, code="bad_content")

    img = ImageOps.exif_transpose(img)  # xoay đúng chiều theo EXIF rồi bỏ EXIF
    if min(img.size) < MIN_SIDE:
        raise TryOnError(
            f"Ảnh quá nhỏ ({img.size[0]}×{img.size[1]}). Vui lòng dùng ảnh rõ nét hơn, cạnh ngắn từ {MIN_SIDE}px.",
            code="too_small",
        )
    return _to_jpeg_bytes(img)


def _image_file(product_image):
    """Đường dẫn file của một catalog.ProductImage (ảnh tải lên trong media/ hoặc ảnh static/)."""
    if product_image.image:
        try:
            path = product_image.image.path
        except (NotImplementedError, ValueError):
            return None
        return path if Path(path).exists() else None
    if product_image.static_path:
        return finders.find(product_image.static_path)
    return None


def product_image(product, color_id=None):
    """
    Ảnh trang phục lấy từ sản phẩm trong database (catalog.Product), không bao
    giờ từ khách. Ưu tiên ảnh đầu tiên của màu đang chọn; không có thì ảnh
    chung, rồi ảnh bất kỳ. Trả về (jpeg_bytes, tên màu).
    """
    colors = list(product.colors.all())
    images = list(product.images.all())
    color = next((c for c in colors if str(c.pk) == str(color_id or "")), None)
    if color is None:
        # Màu đầu tiên có ảnh (giống trang chi tiết hiển thị mặc định).
        color = next((c for c in colors if any(i.color_id == c.pk for i in images)), None)

    candidates = (
        [i for i in images if color and i.color_id == color.pk]
        + [i for i in images if i.color_id is None]
        + images
    )
    for candidate in candidates:
        path = _image_file(candidate)
        if path:
            with Image.open(path) as img:
                img.load()
                return _to_jpeg_bytes(img, max_side=1536), (color.name if color else "")
    raise TryOnError("Sản phẩm này chưa có ảnh để thử đồ.", status=404, code="no_product_image")


# ------------------------------------------------------------ gọi Wearo

def _wearo_error(status):
    errors = {
        400: ("AI không xử lý được ảnh này. Vui lòng thử ảnh khác.", 422, "rejected"),
        401: ("Tính năng thử đồ ảo tạm thời chưa sẵn sàng.", 503, "auth"),
        402: ("Dịch vụ thử đồ đã hết lượt. Vui lòng quay lại sau.", 503, "no_credits"),
        403: ("Tính năng thử đồ ảo tạm thời chưa sẵn sàng.", 503, "auth"),
        422: ("AI không xử lý được ảnh này. Vui lòng thử ảnh khác.", 422, "rejected"),
        429: ("Hệ thống đang quá tải. Vui lòng thử lại sau ít phút.", 429, "busy"),
        503: ("Hệ thống đang quá tải. Vui lòng thử lại sau ít phút.", 503, "busy"),
        504: ("Dịch vụ thử đồ xử lý quá lâu. Vui lòng thử lại sau.", 504, "timeout"),
    }
    return TryOnError(*errors.get(status, (
        "Dịch vụ AI đang gặp sự cố. Vui lòng thử lại sau.", 502, "upstream",
    )))


def _wearo_result_error(reason):
    logger.warning("Wearo result: %s", reason)
    return TryOnError(
        "Chưa tải được ảnh kết quả từ Wearo. Vui lòng kiểm tra Dashboard Wearo trước khi tạo lại.",
        502, "result_unavailable",
    )


def _download_wearo_result(url, storage_host):
    if not isinstance(url, str) or any(char.isspace() for char in url) or chr(92) in url:
        raise _wearo_result_error("invalid URL")
    try:
        parts = urlsplit(url)
    except ValueError:
        raise _wearo_result_error("invalid URL") from None
    path = re.fullmatch(
        r"/storage/v1/object/(public|sign)/try-on-results/([\w-]+)/([\w.-]+)",
        parts.path,
        re.ASCII,
    )
    if (parts.scheme != "https" or parts.netloc.lower() != storage_host
            or parts.fragment or not path or path.group(3) in {".", ".."}):
        raise _wearo_result_error("unexpected storage host or path")
    if path.group(1) == "sign" and not parse_qs(parts.query).get("token"):
        raise _wearo_result_error("missing signed download token")

    with requests.get(url, timeout=(5, 20), stream=True, allow_redirects=False) as response:
        if response.status_code != 200:
            raise _wearo_result_error(f"download HTTP {response.status_code}")
        image_bytes = bytearray()
        for chunk in response.iter_content(chunk_size=64 * 1024):
            if len(image_bytes) + len(chunk) > MAX_RESULT_BYTES:
                raise _wearo_result_error("download exceeds size limit")
            image_bytes.extend(chunk)
    return bytes(image_bytes)


def generate(person_jpeg, garment_jpeg, category):
    """Gửi ảnh trực tiếp qua JSON, rồi tải bản kết quả để phục vụ từ NCT."""
    key = api_key()
    storage_host = settings.WEARO_RESULT_HOST.strip().lower()
    if not key or not storage_host:
        raise TryOnError(
            "Tính năng thử đồ ảo tạm thời chưa sẵn sàng. Vui lòng quay lại sau.",
            status=503, code="not_configured",
        )
    if len(person_jpeg) < MIN_WEARO_IMAGE_BYTES:
        raise TryOnError("Ảnh quá ít chi tiết. Vui lòng chọn ảnh rõ nét hơn.", 422, "rejected")
    if len(garment_jpeg) < MIN_WEARO_IMAGE_BYTES:
        raise TryOnError("Ảnh của sản phẩm này chưa đủ chi tiết để thử đồ.", 422, "rejected")

    headers = {"X-API-Key": key}
    if settings.WEARO_ORIGIN:
        headers["Origin"] = settings.WEARO_ORIGIN
    payload = {
        "userPhoto": base64.b64encode(person_jpeg).decode("ascii"),
        "productImage": base64.b64encode(garment_jpeg).decode("ascii"),
    }
    if category in CLOTHING_TYPES:
        payload["clothingType"] = CLOTHING_TYPES[category]

    try:
        with requests.post(
            WEARO_ENDPOINT, json=payload, headers=headers,
            timeout=(5, settings.TRYON_TIMEOUT_SECONDS), allow_redirects=False,
        ) as response:
            if response.status_code != 200:
                logger.warning("Wearo generation: HTTP %s", response.status_code)
                raise _wearo_error(response.status_code)
            result = response.json()
        if not isinstance(result, dict) or result.get("success") is not True:
            logger.warning("Wearo generation: unsuccessful response")
            raise _wearo_error(502)
    except requests.Timeout:
        logger.warning("Wearo generation: timeout")
        raise _wearo_error(504) from None
    except (requests.RequestException, ValueError) as exc:
        logger.warning("Wearo generation: %s", type(exc).__name__)
        raise _wearo_error(502) from None

    try:
        return _download_wearo_result(result.get("resultUrl"), storage_host)
    except requests.RequestException as exc:
        raise _wearo_result_error(f"download {type(exc).__name__}") from None


# ---------------------------------------------------- lưu tạm & dọn dẹp

def _result_path(result_id):
    # result_id là uuid4 hex — kiểm tra chặt để không thể trỏ ra ngoài thư mục.
    try:
        uuid.UUID(hex=result_id, version=4)
    except (ValueError, TypeError):
        return None
    if len(result_id) != 32:
        return None
    return tmp_dir() / f"{result_id}.png"


def save_result(request, image_bytes):
    """Lưu ảnh kết quả (chuẩn hóa PNG) và ghi id vào phiên của khách."""
    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            img.load()
            out = io.BytesIO()
            img.convert("RGB").save(out, format="PNG")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise _wearo_result_error("invalid image data") from None
    result_id = uuid.uuid4().hex
    _result_path(result_id).write_bytes(out.getvalue())

    owned = request.session.get(SESSION_KEY, [])
    owned.append(result_id)
    request.session[SESSION_KEY] = owned[-10:]
    return result_id


def owned_result_path(request, result_id):
    """Đường dẫn file nếu kết quả thuộc phiên này và còn hạn; ngược lại None."""
    if result_id not in request.session.get(SESSION_KEY, []):
        return None
    path = _result_path(result_id)
    if path is None or not path.exists():
        return None
    if time.time() - path.stat().st_mtime > ttl_seconds():
        path.unlink(missing_ok=True)
        return None
    return path


def delete_result(request, result_id):
    owned = request.session.get(SESSION_KEY, [])
    if result_id not in owned:
        return False
    path = _result_path(result_id)
    if path is not None:
        path.unlink(missing_ok=True)
    request.session[SESSION_KEY] = [r for r in owned if r != result_id]
    return True


def cleanup_expired():
    """Xóa ảnh kết quả quá hạn. Gọi mỗi lần có yêu cầu thử đồ và qua lệnh cleanup_tryon."""
    removed = 0
    limit = time.time() - ttl_seconds()
    for path in tmp_dir().glob("*.png"):
        try:
            if path.stat().st_mtime < limit:
                path.unlink(missing_ok=True)
                removed += 1
        except FileNotFoundError:
            pass
    return removed


# ------------------------------------------------------ giới hạn tần suất

def check_rate_limit(request):
    """Giới hạn số lượt thử theo IP để tránh lạm dụng chi phí API."""
    from django.core.cache import cache

    limit = getattr(settings, "TRYON_RATE_LIMIT", 5)
    window = getattr(settings, "TRYON_RATE_WINDOW_MINUTES", 10) * 60
    ip = request.META.get("REMOTE_ADDR", "unknown")
    key = f"tryon-rate:{ip}"
    count = cache.get(key, 0)
    if count >= limit:
        raise TryOnError(
            "Bạn đã thử quá nhiều lần trong thời gian ngắn. Vui lòng đợi vài phút rồi thử lại.",
            status=429, code="rate_limited",
        )
    if count == 0:
        cache.set(key, 1, window)
    else:
        cache.incr(key)
