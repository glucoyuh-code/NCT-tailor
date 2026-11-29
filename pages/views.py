"""
Các view của NCT Tailor.

Trang chủ và các trang điều hướng dùng template tĩnh.
Chưa có model, nên chưa ghi gì vào database.
"""

import datetime as dt

from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import booking as booking_logic
from . import content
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
    "bespoke": {
        "kicker": "Services",
        "title": "Bespoke Tailoring",
        "lead": "Each garment begins with a conversation, a tape measure, and a cloth you can hold.",
        "photo": ("page-bespoke", "A basted jacket during a bespoke fitting", "draft-fitting", "basted jacket at a fitting, 4:5"),
        "paragraphs": [
            "NCT Tailor does not ask a ready-made size to stand in for your shoulder. We draft the pattern from your posture, baste the garment, and adjust it at a fitting.",
        ],
        "points": [
            {"title": "Your pattern", "text": "Kept in the atelier so the next jacket starts further along."},
            {"title": "Your cloth", "text": "Compared in daylight, not chosen from a thumbnail."},
            {"title": "Your fitting", "text": "Balance, length, and collar are corrected before you wear it out."},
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
    "alterations": {
        "kicker": "Support",
        "title": "Alterations",
        "lead": "A new garment includes time to correct the balance. Later changes are arranged at the atelier.",
        "photo": ("page-alterations", "A tailor adjusting a sleeve", "draft-measure", "a sleeve being adjusted, 4:5"),
        "paragraphs": [
            "Length, sleeve, and waist are checked at the fitting. If a finished jacket needs a further adjustment, bring it back to 334 Hải Phòng and we will schedule the work.",
        ],
        "points": [],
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
    "rental": {
        "kicker": "Services",
        "title": "Suit Rental",
        "lead": "Wear a tailored suit for a single occasion: a wedding, a gala, a ceremony.",
        "photo": ("rental", "Rental suits hanging in the atelier", "draft-rental", "rental wardrobe on hangers, 4:5"),
        "paragraphs": [
            "Rental pieces are chosen and tried at the atelier. Terms, sizes, and the current wardrobe will be listed here once the service details are confirmed.",
        ],
        "points": [
            {"title": "How to start", "text": "Book an appointment and mention the date of your event."},
        ],
    },
    "personal-tailoring": {
        "kicker": "Services",
        "title": "Personal Tailoring",
        "lead": "One tailor who knows your measurements, your preferences, and your calendar.",
        "photo": ("page-personal", "A tailor and client reviewing cloth together", "draft-conversation", "tailor and client with cloth, 4:5"),
        "paragraphs": [
            "Your pattern and notes stay at the house. Each new commission begins from what we already know about the way you stand and the clothes you wear most.",
        ],
        "points": [],
    },
    "group-tailoring": {
        "kicker": "Services",
        "title": "Group & Event Tailoring",
        "lead": "Coordinated tailoring for a wedding party, a team, or an event.",
        "photo": ("page-group", "A wedding party in coordinated suits", "draft-city-navy", "a group in coordinated suits, 4:5"),
        "paragraphs": [
            "Each person is measured individually, and the cloth and details are kept consistent across the group. Tell us the number of people and the date when you book.",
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
        "lead": "Appointments, deposits, alterations, and rental terms.",
        "paragraphs": [
            "The atelier's policies will be published on this page. Until then, any question about an order can be answered at the fitting or by booking an appointment.",
        ],
        "points": [],
    },
}


# Gợi ý khi khách gõ ô Search. Lọc theo tên và câu mô tả.
SEARCH_CATALOG = [
    {"name": "Suits", "url_name": "suits", "blurb": "Jackets and trousers, made to measure."},
    {"name": "Shirts", "url_name": "shirts", "blurb": "Cotton shirts cut to your collar and cuff."},
    {"name": "Wedding Suits", "url_name": "weddings", "blurb": "Ceremony and evening tailoring."},
    {"name": "Bespoke Tailoring", "url_name": "bespoke", "blurb": "A personal pattern, cloth, and fitting."},
    {"name": "The Atelier", "url_name": "atelier", "blurb": "NCT Tailor, 334 Hải Phòng, Đà Nẵng."},
    {"name": "Book an Appointment", "url_name": "appointment", "blurb": "Reserve a fitting at the atelier."},
    {"name": "Vests", "url_name": "vests", "blurb": "Waistcoats for the suit or worn alone."},
    {"name": "Trousers", "url_name": "trousers", "blurb": "Trousers drafted to your seat and rise."},
    {"name": "Accessories", "url_name": "accessories", "blurb": "Ties, pocket squares, cufflinks."},
    {"name": "Suit Rental", "url_name": "rental", "blurb": "A tailored suit for one occasion."},
    {"name": "Fabrics", "url_name": "fabrics", "blurb": "Wool, linen, and shirting cloth."},
    {"name": "Tailoring Process", "url_name": "process", "blurb": "Conversation, measure, cloth, fitting."},
    {"name": "Contact", "url_name": "contact", "blurb": "334 Hải Phòng, Đà Nẵng."},
]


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
    result = booking_logic.create(request.POST)
    return JsonResponse(result, status=201 if result.get("booked") else 200)


def product_list(request, category, title):
    """Trang danh sách sản phẩm của một danh mục (hiện có: suits)."""
    products = []
    for p in content.PRODUCTS.get(category, []):
        colors = [
            {"name": c["name"], "hex": c["hex"],
             "images": [{"src": src, "alt": alt} for src, alt in c["images"]]}
            for c in p["colors"]
        ]
        products.append({"name": p["name"], "slug": p["slug"], "colors": colors})
    color_names = sorted({c["name"] for p in products for c in p["colors"]})
    return render(request, "products.html", {
        "title": title, "products": products, "color_names": color_names,
    })


def _product_view_data(product):
    return {
        "name": product["name"],
        "slug": product["slug"],
        "colors": [
            {"name": c["name"], "hex": c["hex"],
             "images": [{"src": src, "alt": alt} for src, alt in c["images"]]}
            for c in product["colors"]
        ],
        "tryon": product.get("tryon"),
    }


def product_detail(request, category, slug):
    """Trang chi tiết sản phẩm: ảnh, màu, nút đặt lịch và nút thử đồ ảo."""
    product = content.get_product(category, slug)
    if product is None:
        raise Http404("Không tìm thấy sản phẩm")
    return render(request, "product_detail.html", {"product": _product_view_data(product)})


def tryon(request, category, slug):
    """
    Thử đồ ảo (bản demo): tải ảnh → cắt ảnh → xem kết quả.
    Ảnh của khách chỉ xử lý trong trình duyệt, không gửi lên máy chủ.
    Kết quả là cặp ảnh minh họa chuẩn bị sẵn, không phải AI xử lý ảnh khách.
    """
    product = content.get_product(category, slug)
    if product is None or not product.get("tryon"):
        raise Http404("Sản phẩm này chưa có thử đồ ảo")
    return render(request, "tryon.html", {"product": _product_view_data(product)})


def cart(request):
    """Giỏ hàng. Chưa có chức năng mua hàng online, nên giỏ luôn trống."""
    return render(request, "cart.html")


def track_order(request):
    """Form tra cứu đơn. Chưa có bảng đơn hàng nên chỉ trả lời mẫu."""
    code = ""
    email = ""
    checked = False

    if request.method == "POST":
        code = request.POST.get("code", "").strip()
        email = request.POST.get("email", "").strip()
        checked = True

    return render(
        request,
        "track_order.html",
        {"code": code, "email": email, "checked": checked},
    )


def account(request):
    """Form tài khoản mẫu. Không tạo user và không lưu mật khẩu."""
    email = ""
    notice = ""

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        notice = (
            "Accounts are not open yet, so nothing was saved. "
            "You can still book a fitting without an account."
        )

    return render(request, "account.html", {"email": email, "notice": notice})


def search(request):
    """Tìm trong danh sách trang tĩnh theo từ khóa ?q=."""
    query = request.GET.get("q", "").strip()
    if query:
        needle = query.lower()
        results = [
            item
            for item in SEARCH_CATALOG
            if needle in item["name"].lower() or needle in item["blurb"].lower()
        ]
    else:
        results = []

    return render(
        request,
        "search.html",
        {"query": query, "results": results},
    )
