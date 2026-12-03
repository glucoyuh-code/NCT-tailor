"""
Các view của NCT Tailor.

Trang chủ và các trang điều hướng dùng template tĩnh.
Chưa có model, nên chưa ghi gì vào database.
"""

import datetime as dt

from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.views.decorators.http import require_POST

from . import booking as booking_logic
from . import content, product_details
from . import tryon_ai
from .content import home_context
from .media import slot


# Nội dung các trang chữ. Sửa chữ ở đây, sửa bố cục ở templates/page.html.
PAGES = {
    "suits": {
        "kicker": "Collection",
        "title": "Suits",
        "lead": "Jackets and trousers cut from your measurements, with a clean shoulder and a hem set to your shoe.",
        "photo": ("category-suits", "A navy two-piece suit on a model", "draft-suits", "editorial suit portrait, 4:5"),
        "paragraphs": [
            "Choose a house silhouette, then decide the lapel, the vent, and the cloth. At the fitting we draft a personal pattern and keep it for the next commission.",
            "This page introduces the suit collection. A full product catalogue can be added later without changing the layout of the homepage.",
        ],
        "points": [
            {"title": "Jackets", "text": "Notch or peak lapel, two-button or double-breasted."},
            {"title": "Trousers", "text": "Flat front or a single pleat, finished to the length you wear."},
            {"title": "Cloth", "text": "Year-round wool, warm-weather linen, and darker evening options."},
        ],
    },
    "atelier": {
        "kicker": "About",
        "title": "The Atelier",
        "lead": "A quiet fitting room at 334 Hải Phòng, Đà Nẵng.",
        "photo": ("page-atelier", "The NCT Tailor atelier at 334 Hải Phòng", "draft-conversation", "the atelier interior, 4:5"),
        "paragraphs": [
            "NCT Tailor is a menswear house for suits, shirts, and wedding clothes. Clients come by appointment so the room stays unhurried.",
            "Bring a jacket you already like, or arrive with nothing but the occasion. We will start from there.",
        ],
        "points": [
            {"title": "Address", "text": "NCT Tailor, 334 Hải Phòng, Đà Nẵng."},
            {"title": "Visit", "text": "Book a fitting so a tailor is ready when you arrive."},
        ],
    },
    "faqs": {
        "kicker": "Support",
        "title": "Questions",
        "lead": "A few practical notes before you book. Wording here can be edited as the atelier’s policies settle.",
        
        "paragraphs": [],
        "points": [],
        "faqs": [
            {
                "q": "Where is NCT Tailor?",
                "a": "334 Hải Phòng, Đà Nẵng. Visits are by appointment.",
            },
            {
                "q": "How does a first fitting work?",
                "a": "We talk through the occasion, look at cloth, and take measurements. The pattern is yours afterwards.",
            },
            {
                "q": "How long does a suit take?",
                "a": "We confirm the timeline at the fitting, once the cloth and the date you need it are known.",
            },
            {
                "q": "Do you make wedding suits?",
                "a": "Yes. Book early enough for a second fitting before the ceremony.",
            },
            {
                "q": "Can I track an order on this site?",
                "a": "The tracking page is ready as a layout. It is not connected to an order database yet.",
            },
        ],
    },
    # ---- Trang mới cho menu đầy đủ. Nội dung chỉ mô tả, chưa có giá hay
    # điều khoản — điền thông tin thật của tiệm khi có.
    "contact": {
        "kicker": "Contact",
        "title": "Contact",
        "lead": "Find the atelier at 334 Hải Phòng, Đà Nẵng. Visits are by appointment.",
        "photo": ("page-contact", "The entrance of NCT Tailor on Hải Phòng street", "draft-conversation", "the atelier entrance, 4:5"),
        "paragraphs": [
            "The quickest way to reach a tailor is to request a fitting. Tell us the occasion and the date, and the atelier will confirm a time.",
        ],
        "points": [
            {"title": "Address", "text": "NCT Tailor, 334 Hải Phòng, Đà Nẵng."},
            {"title": "Phone and email", "text": "To be published by the atelier."},
        ],
    },
    "virtual-try-on": {
        "kicker": "Digital",
        "title": "Thử đồ ảo",
        "lead": "Tải một ảnh toàn thân để xem bạn mặc sản phẩm của NCT Tailor, do AI tạo trong khoảng một phút.",
        "photo": ("page-try-on", "A suit shown on a phone screen", "draft-measure", "virtual try-on interface, 4:5"),
        "paragraphs": [
            "Vào trang của bất kỳ sản phẩm nào và bấm \"Thử đồ ảo\". Bạn tải ảnh toàn thân, đồng ý cho phép xử lý, và AI (Wearo) sẽ mặc sản phẩm lên ảnh của bạn theo đúng màu và kiểu dáng.",
            "Bạn có thể tải hoặc xóa bản kết quả lưu tạm trên NCT Tailor. Wearo lưu bản kết quả tại URL công khai và không tự xóa theo lịch.",
            "Kết quả do AI tạo chỉ mang tính tham khảo: khuôn mặt, vóc dáng và độ vừa có thể khác thực tế. Để có bộ đồ vừa vặn, hãy đặt lịch đến tiệm lấy số đo.",
        ],
        "points": [],
    },
    "collections": {
        "kicker": "The House",
        "title": "Collections",
        "lead": "House silhouettes for the working week, the ceremony, and the evening.",
        "photo": ("page-collections", "A rail of tailored suits", "draft-city-navy", "collection overview, 4:5"),
        "paragraphs": [
            "Each collection is a starting point. The cloth, the lapel, and the fit are decided with you at the fitting.",
        ],
        "points": [
            {"title": "The City Navy", "text": "A two-piece for the working week."},
            {"title": "Open Collar", "text": "A shirt with the neck left easy."},
            {"title": "Black Tie", "text": "Evening black, with a bow at the collar."},
            {"title": "Ceremony", "text": "Ivory for a morning wedding."},
        ],
    },
    "process": {
        "kicker": "The House",
        "title": "Tailoring Process",
        "lead": "From the first conversation to the final fitting.",
        "kicker_vi": "Nhà may",
        "title_vi": "Quy trình may đo",
        "lead_vi": "Từ buổi tư vấn đầu tiên đến lần thử đồ cuối cùng.",
        "appointment_vi": "Đặt lịch hẹn",
        "photo": ("story-measure", "A tape measure across a jacket pattern", "draft-measure", "tape measure on a paper pattern, 4:5"),
        "paragraphs": [
            {"en": "Every commission follows the same order. The number of fittings depends on the garment and is confirmed with you.",
             "vi": "Mỗi đơn may đều theo cùng một quy trình. Nhà may sẽ trao đổi với bạn về số lần thử, tùy theo trang phục."},
        ],
        "points": [
            {"title": "1. The conversation", "text": "Where you will wear it, and the date you need it.",
             "title_vi": "1. Tư vấn", "text_vi": "Trao đổi về dịp bạn sẽ mặc và ngày bạn cần trang phục."},
            {"title": "2. The measure", "text": "Your posture is drafted into a paper pattern kept by the house.",
             "title_vi": "2. Lấy số đo", "text_vi": "Nhà may lên rập giấy theo số đo và dáng đứng của bạn, rồi lưu lại tại tiệm."},
            {"title": "3. The cloth", "text": "Compared in daylight and in your hands.",
             "title_vi": "3. Chọn vải", "text_vi": "So sánh màu vải dưới ánh sáng tự nhiên và trực tiếp cảm nhận chất vải."},
            {"title": "4. The fitting", "text": "Balance, collar, and length are corrected before you wear it out.",
             "title_vi": "4. Thử và chỉnh đồ", "text_vi": "Nhà may chỉnh độ cân đối, cổ áo và chiều dài trước khi giao trang phục."},
        ],
    },
    "fabrics": {
        "kicker": "The House",
        "title": "Fabrics",
        "lead": "Cloth chosen for the season you will wear it in.",
        "photo": ("story-cloth", "Bolts of suiting cloth on the cutting table", "cloth-herringbone", "suiting cloth close-up, 4:5"),
        "paragraphs": [
            "Lighter weaves for the heat of the dry season, heavier wool for cooler months and evenings. The cloth library is shown at the atelier.",
        ],
        "points": [],
    },
    "journal": {
        "kicker": "The House",
        "title": "Journal",
        "lead": "News from the atelier, notes on cloth, and the occasional fitting story.",
        "photo": ("page-journal", "A notebook and swatches on the cutting table", "cloth-windowpane", "journal cover image, 4:5"),
        "paragraphs": [
            "The first articles are being written. They will appear here.",
        ],
        "points": [],
    },
    "policies": {
        "kicker": "Support",
        "title": "Policies and Guidelines",
        "lead": "Appointments, deposits, alterations, and aftercare.",
        "paragraphs": [
            "The atelier's policies will be published on this page. Until then, any question about an order can be answered at the fitting or by booking an appointment.",
        ],
        "points": [],
    },
}




def home(request):
    """Trang chủ tại địa chỉ /."""
    return render(request, "home.html", {**home_context(), "booking": booking_options()})


def page(request, slug):
    """Trang nội dung dùng chung template page.html."""
    content = PAGES.get(slug)
    if content is None:
        raise Http404("Page not found")
    media = slot(*content["photo"]) if content.get("photo") else None
    process_banner = False
    if slug == "process":
        replacement = slot("process-banner", "Máy may và kéo trên nền vải xanh", "draft-measure", "ảnh quy trình may")
        if not replacement["is_placeholder"]:
            media = replacement
            process_banner = True
    return render(request, "page.html", {"page": content, "media": media, "process_banner": process_banner})


def booking_options():
    """Dữ liệu cho form đặt lịch (dùng ở trang chủ và trang /appointment/)."""
    today = timezone.localdate()
    return {
        "slots": content.BOOKING_SLOTS,
        "services": content.BOOKING_SERVICES,
        "max_people": range(1, content.BOOKING_MAX_PEOPLE + 1),
        "min_date": today.isoformat(),
        "max_date": (today + dt.timedelta(days=content.BOOKING_DAYS_AHEAD)).isoformat(),
    }


def appointment(request):
    """Trang đặt lịch: cùng form với trang chủ (templates/partials/booking_form.html)."""
    return render(request, "appointment.html", {"booking": booking_options()})


@require_POST
def booking_check(request):
    """Bước 2: kiểm tra khung giờ. Trống → cho nhập thông tin; đã đặt → đề xuất khung gần nhất."""
    return JsonResponse(booking_logic.check(request.POST))


@require_POST
def booking_create(request):
    """Bước 3: lưu lịch hẹn (kiểm tra lại khung giờ trước khi lưu)."""
    from accounts.utils import current_account

    result = booking_logic.create(request.POST, account=current_account(request))
    return JsonResponse(result, status=201 if result.get("booked") else 200)


def _product_card(product):
    """Dữ liệu một sản phẩm cho template: màu, ảnh theo màu (ảnh là URL đầy đủ, static/ hoặc media/)."""
    colors = list(product.colors.all())
    images = list(product.images.all())
    groups = []
    for color in colors:
        groups.append({
            "pk": color.pk,
            "name": color.name, "hex": color.hex, "group": color.group,
            "images": [{"src": i.url, "alt": i.alt} for i in images if i.color_id == color.pk],
        })
    loose = [{"src": i.url, "alt": i.alt} for i in images if i.color_id is None]
    if not groups:
        groups.append({"pk": "", "name": "Mặc định", "hex": "#1a1c4e", "group": "", "images": loose})
    elif loose:
        groups[0]["images"] += loose
    # Màu chưa có ảnh thì không hiện (tránh khung trống).
    groups = [g for g in groups if g["images"]] or groups[:1]
    return {
        "pk": product.pk,
        "name": product.name,
        "slug": product.slug,
        "url": product.get_absolute_url(),
        "can_buy": product.can_buy_online,
        "category": {"name": product.category.name, "slug": product.category.slug,
                     "url": product.category.get_absolute_url()},
        "colors": groups,
    }


def _published_product(category, slug):
    from catalog.models import Product

    product = (
        Product.objects.published().select_related("category")
        .prefetch_related("colors", "images").filter(category__slug=category, slug=slug).first()
    )
    if product is None:
        raise Http404("Không tìm thấy sản phẩm")
    return product


def _cart_product_ids(request):
    from shop import cart as cart_store

    return cart_store.product_ids(request)


def product_list(request, category):
    """Trang danh sách sản phẩm của một danh mục. Dữ liệu: Admin → Sản phẩm & CMS."""
    from catalog.models import COLOR_GROUPS, Category

    cat = Category.objects.filter(slug=category, is_visible=True).first()
    if cat is None:
        raise Http404("Không tìm thấy danh mục")
    info = content.CATEGORIES.get(category, {})
    in_cart = _cart_product_ids(request)
    cards = [
        _product_card(p)
        for p in cat.products.filter(is_visible=True).prefetch_related("colors", "images").select_related("category")
    ]
    # Màu dùng chung giữa các sản phẩm cùng dòng: ảnh đầu của màu → sản phẩm "chủ" của màu đó,
    # để bấm ô màu ở thẻ thì tên + liên kết + nút giỏ đổi sang đúng sản phẩm.
    owner = {}
    for card in cards:
        owner.setdefault(card["colors"][0]["images"][0]["src"] if card["colors"][0]["images"] else None, card)
    by_type = category == "accessories"
    for card in cards:
        for color in card["colors"]:
            first = color["images"][0]["src"] if color["images"] else None
            o = owner.get(first, card)
            own_color = next((c for c in o["colors"] if c["name"] == color["name"]), o["colors"][0])
            color.update({
                "title": o["name"], "url": o["url"], "slug": o["slug"],
                "product_pk": o["pk"], "color_pk": own_color["pk"],
                "can_buy": o["can_buy"], "in_cart": o["pk"] in in_cart,
            })
        card["filter_keys"] = (
            [content.accessory_type(card["slug"])] if by_type else [c["group"] for c in card["colors"]]
        )
    if by_type:
        names = [n for _, n in content.ACCESSORY_TYPES] + ["Khác"]
        filters = [n for n in names if any(n in c["filter_keys"] for c in cards)]
    else:
        present = {c["group"] for card in cards for c in card["colors"]}
        filters = [g for g in COLOR_GROUPS if g in present]
    return render(request, "products.html", {
        "title": cat.name, "category": cat, "products": cards,
        "color_names": filters,
        "filter_label": "Loại sản phẩm" if by_type else "Màu sắc",
        "hero": info.get("hero"), "hero_pos": info.get("hero_pos", "center top"),
        "header_overlay": bool(info.get("hero") and cards),
        "poster": info.get("poster"), "poster_pos": info.get("poster_pos", "center 30%"),
    })


def product_detail(request, category, slug):
    """Trang chi tiết sản phẩm: ảnh bên trái, thông tin + chọn màu/kích cỡ bên phải, thử đồ ảo AI."""
    obj = _published_product(category, slug)
    product = {
        **_product_card(obj),
        **product_details.get_details(obj),
        "category_title": obj.category.name,
        "category_url": obj.category.get_absolute_url(),
        "in_cart": obj.pk in _cart_product_ids(request),
    }
    return render(request, "product_detail.html", {
        "product": product,
        # Thử đồ ảo AI (popup): có trên mọi trang sản phẩm.
        "tryon_ai": True,
        "tryon_max_mb": tryon_ai.max_upload_bytes() // (1024 * 1024),
        "tryon_ttl_minutes": tryon_ai.ttl_seconds() // 60,
    })


def tryon(request, category, slug):
    """
    Địa chỉ cũ của trang thử đồ riêng (bản demo đã gỡ). Thử đồ ảo giờ là popup
    trên trang chi tiết sản phẩm: chuyển về đó và tự mở popup (#thu-do-ao).
    """
    return redirect(_published_product(category, slug).get_absolute_url() + "#thu-do-ao")


# ------------------------------------------------ Thử đồ ảo bằng AI (Wearo)

def _tryon_error(err):
    return JsonResponse({"ok": False, "code": err.code, "error": err.message}, status=err.status)


@csrf_exempt
@require_POST
def tryon_generate(request, category, slug):
    # Cài upload handler trước khi CSRF đọc biểu mẫu; view bên dưới kiểm tra CSRF.
    handler = tryon_ai.TryOnUploadHandler(request)
    request.upload_handlers = [handler]
    return _tryon_generate(request, category, slug, handler)


@csrf_protect
def _tryon_generate(request, category, slug, handler):
    """
    Nhận ảnh toàn thân của khách, ghép với ảnh sản phẩm trong database và gửi
    cho Wearo. Trả JSON: {ok, result_url, download_url, delete_url, expires_minutes}.
    """
    product = _published_product(category, slug)

    tryon_ai.cleanup_expired()
    try:
        consent = request.POST.get("consent")
        if handler.too_large:
            raise tryon_ai.upload_too_large()
        if consent != "yes":
            raise tryon_ai.TryOnError(
                "Vui lòng đồng ý cho phép gửi ảnh tới Wearo để xử lý.", code="no_consent",
            )
        person = tryon_ai.validate_person_image(request.FILES.get("photo"))
        garment, _color_name = tryon_ai.product_image(product, request.POST.get("color"))
        tryon_ai.check_rate_limit(request)
        image_bytes = tryon_ai.generate(person, garment, category)
        result_id = tryon_ai.save_result(request, image_bytes)
    except tryon_ai.TryOnError as err:
        return _tryon_error(err)

    result_url = reverse("tryon_result", args=[result_id])
    return JsonResponse({
        "ok": True,
        "result_url": result_url,
        "download_url": result_url + "?download=1",
        "delete_url": reverse("tryon_delete", args=[result_id]),
        "expires_minutes": tryon_ai.ttl_seconds() // 60,
    })


def tryon_result(request, result_id):
    """Trả ảnh kết quả — chỉ cho đúng phiên đã tạo ra nó, khi còn hạn."""
    path = tryon_ai.owned_result_path(request, result_id)
    if path is None:
        raise Http404("Ảnh không tồn tại hoặc đã hết hạn")
    response = FileResponse(
        open(path, "rb"),
        content_type="image/png",
        as_attachment=request.GET.get("download") == "1",
        filename="nct-tailor-thu-do-ao.png",
    )
    response["Cache-Control"] = "private, no-store"
    response["X-Robots-Tag"] = "noindex"
    return response


@require_POST
def tryon_delete(request, result_id):
    """Khách chủ động xóa ảnh kết quả."""
    deleted = tryon_ai.delete_result(request, result_id)
    return JsonResponse({"ok": True, "deleted": deleted})


def search(request):
    """Tìm sản phẩm, danh mục, dịch vụ và trang theo từ khóa ?q= (không phân biệt dấu)."""
    from .search import search as run_search

    query = request.GET.get("q", "").strip()[:100]
    results = run_search(query) if query else {"products": [], "pages": []}
    return render(request, "search.html", {
        "query": query, **results,
        "total": len(results["products"]) + len(results["pages"]),
        "suggestions": ["Suit", "Vest cưới", "Bespoke", "May đo theo nhóm", "Sửa đồ", "Đặt lịch"],
    })
