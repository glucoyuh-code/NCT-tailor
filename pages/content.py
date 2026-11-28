"""
Nội dung dùng chung: menu, footer, và các khối trên trang chủ.

Sửa chữ hoặc thêm mục ở đây; template chỉ lặp qua dữ liệu.
Mỗi link là (nhãn, tên url, anchor tùy chọn).
"""

from .media import slot, video

# ---------------------------------------------------------------- navigation

MENU_MAIN = [
    ("Home", "home"),
    ("About NCT Tailor", "atelier"),
    ("Contact", "contact"),
]

MENU_GROUPS = [
    {
        "title": "Products",
        "links": [
            ("Business Suits", "suits"),
            ("Wedding Suits", "weddings"),
            ("Shirts", "shirts"),
            ("Vests", "vests"),
            ("Trousers", "trousers"),
            ("Accessories", "accessories"),
        ],
    },
    {
        "title": "Services",
        "links": [
            ("Bespoke Tailoring", "bespoke"),
            ("Suit & Outfit Rental", "rental"),
            ("Alterations", "alterations"),
            ("Personal Tailoring", "personal_tailoring"),
            ("Group & Event Tailoring", "group_tailoring"),
        ],
    },
    {
        "title": "Digital experience",
        "links": [
            ("AI Virtual Try-On", "virtual_try_on"),
            ("Book an Appointment", "appointment"),
            ("Track Your Order", "track_order"),
            ("Customer Support", "faqs"),
        ],
    },
    {
        "title": "From the house",
        "links": [
            ("Collections", "collections"),
            ("Tailoring Process", "process"),
            ("Fabrics", "fabrics"),
            ("News & Journal", "journal"),
        ],
    },
]

FOOTER_COLUMNS = [
    {
        "title": "Products",
        "links": [
            ("Business Suits", "suits"),
            ("Wedding Suits", "weddings"),
            ("Shirts", "shirts"),
            ("Vests", "vests"),
            ("Trousers", "trousers"),
            ("Accessories", "accessories"),
        ],
    },
    {
        "title": "Services",
        "links": [
            ("Bespoke Tailoring", "bespoke"),
            ("Suit Rental", "rental"),
            ("Alterations", "alterations"),
            ("Book an Appointment", "appointment"),
        ],
    },
    {
        "title": "Support",
        "links": [
            ("Contact", "contact"),
            ("Track Your Order", "track_order"),
            ("Customer Support", "faqs"),
            ("Policies and Guidelines", "policies"),
        ],
    },
    {
        "title": "About NCT Tailor",
        "links": [
            ("About Us", "atelier"),
            ("Collections", "collections"),
            ("Tailoring Process", "process"),
            ("Fabrics", "fabrics"),
            ("Journal", "journal"),
        ],
    },
]

# Điền URL thật khi có. URL rỗng = biểu tượng hiển thị nhưng chưa bấm được.
SOCIAL_LINKS = [
    {"name": "Instagram", "icon": "instagram", "url": ""},
    {"name": "Facebook", "icon": "facebook", "url": ""},
    {"name": "TikTok", "icon": "tiktok", "url": ""},
    {"name": "YouTube", "icon": "youtube", "url": ""},
]

STORE = {
    "name": "NCT Tailor",
    "street": "334 Hải Phòng",
    "city": "Đà Nẵng, Việt Nam",
    "visits": "Visits by appointment",
}

# Lựa chọn trong hộp quốc gia / ngôn ngữ.
COUNTRIES = [
    ("VN", "Vietnam"),
    ("AU", "Australia"),
    ("FR", "France"),
    ("DE", "Germany"),
    ("JP", "Japan"),
    ("KR", "South Korea"),
    ("SG", "Singapore"),
    ("GB", "United Kingdom"),
    ("US", "United States"),
    ("OTHER", "Other country"),
]

LANGUAGES = [
    ("vi", "Tiếng Việt"),
    ("en", "English"),
]

# ---------------------------------------------------------------- homepage


def home_context():
    """Toàn bộ dữ liệu trang chủ. Gọi mỗi request để nhận ảnh thật mới thêm."""
    return {
        "hero": slot(
            "hero",
            "A man in a navy bespoke suit standing in the NCT Tailor atelier",
            "draft-hero",
            "campaign portrait, model in a navy suit placed in the right third, dark negative space on the left, 16:9 or wider",
        ),
        "categories": [
            {
                "name": "Suits",
                "url_name": "suits",
                "note": "Jackets and trousers drafted to your measure",
                "media": slot("category-suits", "A navy two-piece suit on a model", "draft-suits", "editorial suit portrait, 4:5"),
            },
            {
                "name": "Shirts",
                "url_name": "shirts",
                "note": "Collars and cuffs cut to your neck and wrist",
                "media": slot("category-shirts", "A white made-to-measure shirt, collar detail", "draft-shirts", "shirt and collar detail, 4:5"),
            },
            {
                "name": "Vests",
                "url_name": "vests",
                "note": "Waistcoats to wear with the suit or alone",
                "media": slot("category-vests", "A tailored waistcoat worn over a white shirt", "draft-vests", "waistcoat on a model, 4:5"),
            },
            {
                "name": "Trousers",
                "url_name": "trousers",
                "note": "A clean leg, finished to the shoe you wear",
                "media": slot("category-trousers", "Tailored trousers with a pressed crease", "draft-trousers", "trouser leg and break, 4:5"),
            },
            {
                "name": "Accessories",
                "url_name": "accessories",
                "note": "Ties, pocket squares, and the small finish",
                "media": slot("category-accessories", "A silk tie, pocket square and cufflinks", "draft-accessories", "accessory still life, 4:5"),
            },
        ],
        "voyage": video("seasonal-voyage", "images/placeholders/voyage-poster.svg"),
        "collection": [
            {
                "title": "The City Navy",
                "text": "A two-piece for the working week.",
                "url_name": "suits",
                "media": slot("collection-city-navy", "The City Navy two-piece suit", "draft-city-navy", "navy business suit, full length, 3:4"),
            },
            {
                "title": "Open Collar",
                "text": "A shirt with the neck left easy.",
                "url_name": "shirts",
                "media": slot("collection-open-collar", "An open-collar shirt worn without a tie", "draft-open-collar", "open-collar shirt, 3:4"),
            },
            {
                "title": "Black Tie",
                "text": "Evening black, with a bow at the collar.",
                "url_name": "weddings",
                "media": slot("collection-black-tie", "A black dinner suit with a bow tie", "draft-black-tie", "dinner suit with bow tie, 3:4"),
            },
            {
                "title": "Ceremony",
                "text": "Ivory for a morning wedding.",
                "url_name": "weddings",
                "media": slot("collection-ceremony", "An ivory wedding jacket", "draft-ceremony", "ivory wedding jacket, 3:4"),
            },
        ],
        "booking": slot("booking", "A tailor measuring a client in the fitting room", "draft-booking", "tailor measuring a client, 4:5"),
        "rental": slot("rental", "Rental suits hanging in the atelier", "draft-rental", "rental wardrobe on hangers, 4:5"),
        "chapters": [
            {
                "title": "The conversation",
                "text": "We begin with where you will wear it: an office, a ceremony, a long evening. Bring a jacket you already reach for and we start from there.",
                "media": slot("story-conversation", "A client and tailor talking in the fitting room", "draft-conversation", "client and tailor in conversation, 4:5"),
            },
            {
                "title": "The measure",
                "text": "Your posture is drafted into a paper pattern. It stays with the house, so the next commission starts further along.",
                "media": slot("story-measure", "A tape measure across a jacket pattern", "draft-measure", "tape measure on a paper pattern, 4:5"),
            },
            {
                "title": "The cloth",
                "text": "Wool, linen, and shirting are compared in daylight and in your hands, never chosen from a thumbnail.",
                "media": slot("story-cloth", "Bolts of suiting cloth on the cutting table", "cloth-herringbone", "suiting cloth close-up, 4:5"),
            },
            {
                "title": "The fitting",
                "text": "Balance, collar, and length are chalked and corrected before the garment leaves 334 Hải Phòng.",
                "media": slot("story-fitting", "Chalk marks on a basted jacket during a fitting", "draft-fitting", "basted jacket with chalk marks, 4:5"),
            },
        ],
        # Phản hồi khách hàng: CHƯA có nội dung thật. Thay quote/name bằng
        # phản hồi đã được khách đồng ý, và đặt ảnh vào static/images/photography/.
        "feedback": [
            _feedback(1, "cloth-houndstooth", "tall"),
            _feedback(2, "cloth-pinstripe", "square"),
            _feedback(3, "cloth-windowpane", "portrait"),
            _feedback(4, "cloth-twill", "wide"),
            _feedback(5, "cloth-birdseye", "tall"),
            _feedback(6, "cloth-glen", "portrait"),
            _feedback(7, "cloth-flannel", "square"),
        ],
    }


def _feedback(n, placeholder, shape):
    return {
        "shape": shape,
        "quote": "",  # ví dụ: "The jacket finally sits on my shoulder."
        "name": "",  # ví dụ: "Minh, groom, 2026"
        "media": slot(
            f"feedback-{n}",
            "A client wearing an NCT Tailor suit",
            placeholder,
            "client photograph shared with consent",
        ),
    }
