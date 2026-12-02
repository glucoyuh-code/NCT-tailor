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
from django.views.decorators.http import require_POST

from . import booking as booking_logic
from . import content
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
    "shirts": {
        "kicker": "Collection",
        "title": "Shirts",
        "lead": "Shirts cut to your neck, cuff, and posture, so the collar stays put through the day.",
        "photo": ("category-shirts", "A white made-to-measure shirt, collar detail", "draft-shirts", "shirt and collar detail, 4:5"),
        "paragraphs": [
            "A made-to-measure shirt starts with the collar shape and the cuff you actually button. We cut the body to your torso rather than grading up a stock size.",
        ],
        "points": [
            {"title": "Collars", "text": "Classic, semi-spread, or a softer open collar."},
            {"title": "Cuffs", "text": "Single, French, or a working button cuff."},
            {"title": "Cloth", "text": "Crisp cotton for the office and a lighter weave for Da Nang heat."},
        ],
    },
    "weddings": {
        "kicker": "Collection",
        "title": "Wedding Suits",
        "lead": "Ceremony tailoring for the groom and the wedding party, cut with time to refine the fit.",
        "photo": ("page-weddings", "A groom in a tailored wedding suit", "draft-ceremony", "groom in a wedding suit, 4:5"),
        "paragraphs": [
            "Tell us the hour, the place, and the formality. We propose a cloth and a silhouette, then fit the suit before the day itself.",
        ],
        "points": [
            {"title": "Ceremony", "text": "Ivory, navy, or black, with a boutonniere that does not crush the lapel."},
            {"title": "Evening", "text": "A darker jacket when the wedding continues after sunset."},
            {"title": "Party", "text": "Coordinated cloth for groomsmen, each cut to his own measure."},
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
    "vests": {
        "kicker": "Collection",
        "title": "Vests",
        "lead": "Waistcoats cut to sit cleanly under a jacket, or to stand on their own.",
        "photo": ("category-vests", "A tailored waistcoat worn over a white shirt", "draft-vests", "waistcoat on a model, 4:5"),
        "paragraphs": [
            "A waistcoat is drafted with the suit so the points meet the trouser waist. It can also be made alone, in a cloth that contrasts with the jacket.",
        ],
        "points": [
            {"title": "Three-piece", "text": "Cut from the same cloth as the suit."},
            {"title": "Odd waistcoat", "text": "A contrasting cloth for weddings and evenings."},
        ],
    },
    "trousers": {
        "kicker": "Collection",
        "title": "Trousers",
        "lead": "A clean leg, a waist that stays put, and a hem set to the shoe you wear.",
        "photo": ("category-trousers", "Tailored trousers with a pressed crease", "draft-trousers", "trouser leg and break, 4:5"),
        "paragraphs": [
            "Trousers are drafted from your seat, rise, and the break you prefer. They can be made with a suit or as a separate pair.",
        ],
        "points": [
            {"title": "Front", "text": "Flat front or a single pleat."},
            {"title": "Finish", "text": "Plain hem or turn-up, set at the fitting."},
        ],
    },
    "accessories": {
        "kicker": "Collection",
        "title": "Accessories",
        "lead": "Ties, pocket squares, and the small details that finish a suit.",
        "photo": ("category-accessories", "A silk tie, pocket square and cufflinks", "draft-accessories", "accessory still life, 4:5"),
        "paragraphs": [
            "Ask about accessories at your fitting, so the tie and the pocket square are chosen against the cloth of the suit.",
        ],
        "points": [],
    },
    "virtual-try-on": {
        "kicker": "Digital",
        "title": "Thử đồ ảo",
        "lead": "Bản demo: tải và cắt ảnh của bạn, rồi xem cặp ảnh minh họa trước/sau chuẩn bị sẵn cho 3 mẫu suit.",
        "photo": ("page-try-on", "A suit shown on a phone screen", "draft-measure", "virtual try-on interface, 4:5"),
        "paragraphs": [
            "Thử đồ bằng AI đang được phát triển. Bản demo hiện có cho 3 mẫu suit: Suit hai hàng khuy nâu sọc, Suit đỏ rượu dệt xương cá và Suit navy kẻ ô chìm. Vào trang sản phẩm và chọn \"Thử đồ ảo (demo)\".",
            "Kết quả trong bản demo là ảnh minh họa chuẩn bị sẵn, không được tạo từ ảnh của bạn. Ảnh bạn tải lên chỉ nằm trên trình duyệt.",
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
        "photo": ("story-measure", "A tape measure across a jacket pattern", "draft-measure", "tape measure on a paper pattern, 4:5"),
        "paragraphs": [
            "Every commission follows the same order. The number of fittings depends on the garment and is confirmed with you.",
        ],
        "points": [
            {"title": "1. The conversation", "text": "Where you will wear it, and the date you need it."},
            {"title": "2. The measure", "text": "Your posture is drafted into a paper pattern kept by the house."},
            {"title": "3. The cloth", "text": "Compared in daylight and in your hands."},
            {"title": "4. The fitting", "text": "Balance, collar, and length are corrected before you wear it out."},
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
    return render(request, "page.html", {"page": content, "media": media})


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
    """Dữ liệu một sản phẩm cho template (giữ nguyên cấu trúc cũ của PRODUCTS)."""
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
        groups.append({"name": "Mặc định", "hex": "#1a1c4e", "group": "", "images": loose})
    elif loose:
        groups[0]["images"] += loose
    # Màu chưa có ảnh thì không hiện (tránh khung trống).
    groups = [g for g in groups if g["images"]] or groups[:1]
    return {
        "pk": product.pk,
        "name": product.name,
        "slug": product.slug,
        "url": product.get_absolute_url(),
        "price": product.price,
        "can_buy": product.can_buy_online,
        "description": product.description,
        "category": {"name": product.category.name, "url": product.category.get_absolute_url()},
        "colors": groups,
        "tryon": {"before": product.tryon_before, "after": product.tryon_after} if product.has_tryon else None,
        "tryon_url": product.get_tryon_url() if product.has_tryon else "",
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


def product_list(request, category, title=None):
    """Trang danh sách sản phẩm của một danh mục. Dữ liệu: Admin → Sản phẩm & CMS."""
    from catalog.models import COLOR_GROUPS, Category

    cat = Category.objects.filter(slug=category, is_visible=True).first()
    if cat is None:
        raise Http404("Không tìm thấy danh mục")
    products = [
        _product_card(p)
        for p in cat.products.filter(is_visible=True).prefetch_related("colors", "images").select_related("category")
    ]
    present = {c["group"] for p in products for c in p["colors"]}
    return render(request, "products.html", {
        "title": title or cat.name, "category": cat, "products": products,
        "color_names": [g for g in COLOR_GROUPS if g in present],
    })


def product_detail(request, category, slug):
    """Trang chi tiết sản phẩm: ảnh, màu, giá, nút đặt lịch / thêm vào giỏ, thử đồ ảo."""
    return render(request, "product_detail.html", {
        "product": _product_card(_published_product(category, slug)),
        # Thử đồ ảo AI (popup): có cho mọi sản phẩm thuộc danh mục cho phép.
        "tryon_ai": category in tryon_ai.CATEGORIES,
        "tryon_max_mb": tryon_ai.max_upload_bytes() // (1024 * 1024),
        "tryon_ttl_minutes": tryon_ai.ttl_seconds() // 60,
    })


def tryon(request, category, slug):
    """
    Thử đồ ảo.
    - Danh mục có thử đồ AI (suits): không còn trang riêng — chuyển về trang
      chi tiết sản phẩm và tự mở popup (#thu-do-ao).
    - Danh mục khác: giữ bản demo cũ (cặp ảnh minh họa chuẩn bị sẵn).
    """
    obj = _published_product(category, slug)
    if category in tryon_ai.CATEGORIES:
        return redirect(obj.get_absolute_url() + "#thu-do-ao")
    product = _product_card(obj)
    if not product["tryon"]:
        raise Http404("Sản phẩm này chưa có thử đồ ảo")
    return render(request, "tryon.html", {"product": product})


# ------------------------------------------------ Thử đồ ảo bằng AI (Gemini)

def _tryon_error(err):
    return JsonResponse({"ok": False, "code": err.code, "error": err.message}, status=err.status)


@require_POST
def tryon_generate(request, category, slug):
    """
    Nhận ảnh toàn thân của khách, ghép với ảnh sản phẩm trong database và gửi
    cho Gemini. Trả JSON: {ok, result_url, download_url, delete_url, expires_minutes}.
    """
    if category not in tryon_ai.CATEGORIES:
        raise Http404("Sản phẩm này chưa có thử đồ ảo")
    product = _published_product(category, slug)

    tryon_ai.cleanup_expired()
    try:
        if request.POST.get("consent") != "yes":
            raise tryon_ai.TryOnError(
                "Vui lòng đồng ý cho phép gửi ảnh tới Google AI để xử lý.", code="no_consent",
            )
        person = tryon_ai.validate_person_image(request.FILES.get("photo"))
        garment, color_name = tryon_ai.product_image(product, request.POST.get("color"))
        tryon_ai.check_rate_limit(request)
        prompt = tryon_ai.build_prompt(product.name, color_name)
        image_bytes, _mime = tryon_ai.generate(person, garment, prompt)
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
