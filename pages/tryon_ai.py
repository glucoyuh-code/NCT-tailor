"""
Thử đồ ảo bằng AI (Gemini) — bản MVP.

Luồng: trang chi tiết sản phẩm (mọi danh mục) → popup → khách tải ảnh toàn thân + đồng ý →
máy chủ kiểm tra ảnh, lấy ảnh sản phẩm từ database (catalog.ProductImage),
gửi cả hai ảnh + prompt cho Gemini → lưu tạm ảnh kết quả → trả đường dẫn.

Nguyên tắc dữ liệu:
- API key chỉ đọc từ biến môi trường GEMINI_API_KEY, không bao giờ gửi ra
  trình duyệt và không ghi vào log.
- Ảnh khách tải lên KHÔNG ghi xuống đĩa: chỉ đọc trong bộ nhớ, bỏ EXIF (vị trí
  GPS...) rồi gửi đi.
- Chỉ ảnh kết quả được lưu tạm trong TRYON_TMP_DIR (ngoài static/, không có
  URL công khai), gắn với phiên của khách, tự xóa sau TRYON_TTL_MINUTES.
- Ảnh trang phục luôn lấy từ sản phẩm phía máy chủ, khách không tự gửi.
"""

import io
import logging
import time
import uuid
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from PIL import Image, ImageOps, UnidentifiedImageError

logger = logging.getLogger(__name__)

# Chặn ảnh "bom giải nén" (kích thước khai báo cực lớn).
Image.MAX_IMAGE_PIXELS = 50_000_000

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/jpg", "image/pjpeg", "image/png"}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG"}
MIN_SIDE = 256          # ảnh nhỏ hơn thì AI không đủ chi tiết
SEND_MAX_SIDE = 2048    # thu nhỏ trước khi gửi để nhanh và rẻ hơn
SESSION_KEY = "tryon_results"

# Cách thay đồ theo danh mục (slug). Danh mục mới không có trong bảng → dùng "default".
GARMENTS = {
    "suits": {
        "noun": "suit",
        "replace": "Replace the jacket, trousers and top the person is wearing with the suit from IMAGE 2. "
                   "If the product shows a shirt and tie, include a matching shirt and tie.",
    },
    "weddings": {
        "noun": "wedding suit",
        "replace": "Replace the jacket, trousers and top the person is wearing with the wedding suit from IMAGE 2, "
                   "including any waistcoat, shirt, tie or bow tie shown in the product.",
    },
    "shirts": {
        "noun": "shirt",
        "replace": "Replace only the shirt or top the person is wearing with the shirt from IMAGE 2. "
                   "Keep the trousers, jacket (if any) and everything else unchanged. "
                   "Reproduce the collar, cuffs, placket and buttons faithfully.",
    },
    "vests": {
        "noun": "waistcoat (vest)",
        "replace": "Dress the person in the waistcoat from IMAGE 2, worn over a shirt. If the person is wearing a "
                   "jacket or coat, remove it so the waistcoat is visible. Keep the trousers unchanged. "
                   "Reproduce the neckline, buttons and pockets faithfully.",
    },
    "trousers": {
        "noun": "trousers",
        "replace": "Replace only the trousers, jeans, shorts or skirt the person is wearing with the trousers from "
                   "IMAGE 2. Keep the top and everything else unchanged. Reproduce the waistband, pleats, "
                   "crease and hem length faithfully.",
    },
    "accessories": {
        "noun": "accessory",
        "replace": "Add the accessory from IMAGE 2 (for example a tie, bow tie, pocket square, belt or cufflinks) "
                   "to the person, placed where it is normally worn. Keep all existing clothing unchanged, except "
                   "what must be adjusted for the accessory to be worn naturally (for example a buttoned collar "
                   "for a tie).",
    },
    "default": {
        "noun": "garment",
        "replace": "Replace the matching piece of clothing the person is wearing with the garment from IMAGE 2, "
                   "and keep every other piece of clothing unchanged.",
    },
}

PROMPT = """You are a professional fashion photo editor for NCT Tailor, a bespoke tailoring house.

IMAGE 1 is a full-body photo of a real customer.
IMAGE 2 is a product photo of an NCT Tailor {noun} ("{product_name}"{color_note}).

Task: edit IMAGE 1 so the customer is wearing the {noun} from IMAGE 2.

Keep unchanged from IMAGE 1, as closely as possible:
- The face and every identifying feature (face shape, skin tone, hair, expression, glasses or beard if present).
- Body shape, height, build and proportions. Do not make the person slimmer, taller or more muscular.
- The exact pose: position of the head, arms, hands, legs and feet.
- Camera angle, framing, crop, lighting direction and image quality.
- The background and every object in it.

What to change:
- {replace}
- Reproduce the product faithfully: exact colour and pattern, fabric texture and sheen, cut and silhouette,
  lapels, collar, buttons, pockets and other details visible in IMAGE 2.
- It must fit this customer's body naturally, with realistic drape, folds and shadows that match
  the lighting of IMAGE 1.
- Keep the customer's shoes unless they are hidden.

The result must be a single photorealistic photograph. Do not add any logo, watermark, text, label or border.
Do not add or remove people. Do not change the background."""


class TryOnError(Exception):
    """Lỗi có thông điệp an toàn để hiển thị cho khách."""

    def __init__(self, message, status=400, code="invalid"):
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code


# ---------------------------------------------------------------- cấu hình

def model_name():
    return getattr(settings, "GEMINI_TRYON_MODEL", "gemini-3.1-flash-image")


def max_upload_bytes():
    return getattr(settings, "TRYON_MAX_UPLOAD_MB", 8) * 1024 * 1024


def ttl_seconds():
    return getattr(settings, "TRYON_TTL_MINUTES", 30) * 60


def tmp_dir():
    path = Path(settings.TRYON_TMP_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def api_key():
    import os

    return os.environ.get("GEMINI_API_KEY", "").strip()


# ---------------------------------------------------------- kiểm tra ảnh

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
        raise TryOnError(
            f"Ảnh quá lớn. Vui lòng chọn ảnh dưới {limit // (1024 * 1024)}MB.",
            status=413, code="too_large",
        )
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


# ------------------------------------------------------------ gọi Gemini

def build_prompt(product_name, color_name, category=""):
    garment = GARMENTS.get(category, GARMENTS["default"])
    color_note = f", colour: {color_name}" if color_name else ""
    return PROMPT.format(
        noun=garment["noun"], replace=garment["replace"],
        product_name=product_name, color_note=color_note,
    )


def generate(person_jpeg, garment_jpeg, prompt):
    """
    Gửi 2 ảnh + prompt cho Gemini, trả về (bytes ảnh, mime). Ném TryOnError
    với thông điệp thân thiện khi lỗi. Không ghi ảnh/khóa vào log.
    """
    key = api_key()
    if not key:
        logger.warning("Virtual try-on: GEMINI_API_KEY chưa được cấu hình.")
        raise TryOnError(
            "Tính năng thử đồ ảo tạm thời chưa sẵn sàng. Vui lòng quay lại sau.",
            status=503, code="not_configured",
        )

    from google import genai
    from google.genai import errors, types

    client = genai.Client(
        api_key=key,
        http_options=types.HttpOptions(timeout=getattr(settings, "TRYON_TIMEOUT_SECONDS", 120) * 1000),
    )
    started = time.monotonic()
    try:
        response = client.models.generate_content(
            model=model_name(),
            contents=[
                prompt,
                types.Part.from_bytes(data=person_jpeg, mime_type="image/jpeg"),
                types.Part.from_bytes(data=garment_jpeg, mime_type="image/jpeg"),
            ],
            config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
        )
    except errors.APIError as exc:
        # Chỉ ghi mã lỗi, không ghi nội dung request (có ảnh) hay khóa.
        logger.warning("Virtual try-on: Gemini trả lỗi HTTP %s (%s).", exc.code, exc.status)
        if exc.code == 429:
            raise TryOnError("Hệ thống đang quá tải. Vui lòng thử lại sau ít phút.", status=429, code="busy")
        if exc.code in (401, 403):
            raise TryOnError("Tính năng thử đồ ảo tạm thời chưa sẵn sàng.", status=503, code="auth")
        if exc.code == 400:
            raise TryOnError("AI không xử lý được ảnh này. Vui lòng thử ảnh khác.", status=422, code="rejected")
        raise TryOnError("Dịch vụ AI đang gặp sự cố. Vui lòng thử lại sau.", status=502, code="upstream")
    except Exception as exc:  # mạng, timeout...
        logger.warning("Virtual try-on: không gọi được Gemini (%s).", type(exc).__name__)
        raise TryOnError("Không kết nối được dịch vụ AI hoặc xử lý quá lâu. Vui lòng thử lại.", status=504, code="timeout")

    for candidate in response.candidates or []:
        for part in (candidate.content.parts if candidate.content else None) or []:
            inline = getattr(part, "inline_data", None)
            if inline and inline.data:
                logger.info("Virtual try-on: tạo ảnh xong sau %.1fs.", time.monotonic() - started)
                return inline.data, inline.mime_type or "image/png"

    reason = None
    if response.candidates:
        reason = response.candidates[0].finish_reason
    logger.info("Virtual try-on: Gemini không trả ảnh (finish_reason=%s).", reason)
    raise TryOnError(
        "AI không tạo được ảnh từ ảnh này. Hãy thử ảnh toàn thân rõ nét, chỉ có một người, đứng thẳng.",
        status=422, code="no_image",
    )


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
    with Image.open(io.BytesIO(image_bytes)) as img:
        img.load()
        out = io.BytesIO()
        img.convert("RGB").save(out, format="PNG")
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
