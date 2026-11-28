"""
Các view của NCT Tailor.

Trang chủ và các trang điều hướng dùng template tĩnh.
Chưa có model, nên chưa ghi gì vào database.
"""

from django.http import Http404
from django.shortcuts import render


# Nội dung các trang chữ. Sửa chữ ở đây, sửa bố cục ở templates/page.html.
PAGES = {
    "suits": {
        "kicker": "Collection",
        "title": "Suits",
        "lead": "Jackets and trousers cut from your measurements, with a clean shoulder and a hem set to your shoe.",
        "image": "images/category-suits.svg",
        "image_alt": "Placeholder illustration of a tailored suit",
        "image_note": "Ảnh tạm — thay bằng static/images/category-suits.jpg",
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
        "image": "images/category-shirts.svg",
        "image_alt": "Placeholder illustration of a dress shirt",
        "image_note": "Ảnh tạm — thay bằng static/images/category-shirts.jpg",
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
        "image": "images/category-wedding.svg",
        "image_alt": "Placeholder illustration of a wedding suit",
        "image_note": "Ảnh tạm — thay bằng static/images/category-wedding.jpg",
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
        "image": "images/brand.svg",
        "image_alt": "Placeholder illustration of a jacket in the atelier",
        "image_note": "Ảnh tạm — thay bằng static/images/brand.jpg",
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
        "image": "images/brand.svg",
        "image_alt": "Placeholder illustration of the NCT Tailor atelier",
        "image_note": "Ảnh tạm — thay bằng static/images/brand.jpg",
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
        "image": "images/category-suits.svg",
        "image_alt": "Placeholder illustration of a suit prepared for alteration",
        "image_note": "Ảnh tạm — thay bằng static/images/category-suits.jpg",
        "paragraphs": [
            "Length, sleeve, and waist are checked at the fitting. If a finished jacket needs a further adjustment, bring it back to 334 Hải Phòng and we will schedule the work.",
        ],
        "points": [],
    },
    "faqs": {
        "kicker": "Support",
        "title": "Questions",
        "lead": "A few practical notes before you book. Wording here can be edited as the atelier’s policies settle.",
        "image": "",
        "image_alt": "",
        "image_note": "",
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
}


# Gợi ý khi khách gõ ô Search. Lọc theo tên và câu mô tả.
SEARCH_CATALOG = [
    {"name": "Suits", "url_name": "suits", "blurb": "Jackets and trousers, made to measure."},
    {"name": "Shirts", "url_name": "shirts", "blurb": "Cotton shirts cut to your collar and cuff."},
    {"name": "Wedding Suits", "url_name": "weddings", "blurb": "Ceremony and evening tailoring."},
    {"name": "Bespoke Tailoring", "url_name": "bespoke", "blurb": "A personal pattern, cloth, and fitting."},
    {"name": "The Atelier", "url_name": "atelier", "blurb": "NCT Tailor, 334 Hải Phòng, Đà Nẵng."},
    {"name": "Book an Appointment", "url_name": "appointment", "blurb": "Reserve a fitting at the atelier."},
]


def home(request):
    """Trang chủ tại địa chỉ /."""
    return render(request, "home.html")


def page(request, slug):
    """Trang nội dung dùng chung template page.html."""
    content = PAGES.get(slug)
    if content is None:
        raise Http404("Page not found")
    return render(request, "page.html", {"page": content})


def appointment(request):
    """
    Form đặt lịch.

    Dữ liệu chỉ được đọc để hiển thị lại lời nhắn.
    Không lưu vào database.
    """
    form = {
        "name": "",
        "phone": "",
        "email": "",
        "date": "",
        "note": "",
    }
    error = ""
    submitted = False

    if request.method == "POST":
        for key in form:
            form[key] = request.POST.get(key, "").strip()
        if not form["name"] or not form["phone"]:
            error = "Please add your name and phone so the atelier can reach you."
        else:
            submitted = True

    return render(
        request,
        "appointment.html",
        {"form": form, "error": error, "submitted": submitted},
    )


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
