"""
Nội dung dùng chung: menu, footer, và các khối trên trang chủ.

Sửa chữ hoặc thêm mục ở đây; template chỉ lặp qua dữ liệu.
Mỗi link là (nhãn, tên url).
"""

from .media import slot, video

# ---------------------------------------------------------------- navigation

# Menu hamburger: 5 nhóm A–E. Nhóm đầu mở sẵn, các nhóm khác bấm để mở rộng.
MENU_GROUPS = [
    {
        "title": "Trang chính",
        "open": True,
        "links": [
            ("Trang chủ", "home"),
            ("Về NCT Tailor", "atelier"),
            ("Liên hệ", "contact"),
        ],
    },
    {
        "title": "Sản phẩm",
        "links": [
            ("Vest công sở", "suits"),
            ("Vest cưới", "weddings"),
            ("Áo sơ mi", "shirts"),
            ("Áo gile", "vests"),
            ("Quần âu", "trousers"),
            ("Phụ kiện", "accessories"),
        ],
    },
    {
        "title": "Dịch vụ",
        "links": [
            ("Tất cả dịch vụ", "services"),
            ("May đo theo yêu cầu", "bespoke"),
            ("Thuê vest & trang phục", "rental"),
            ("Sửa đồ", "alterations"),
            ("May đo cá nhân", "personal_tailoring"),
            ("May đồng phục & sự kiện", "group_tailoring"),
        ],
    },
    {
        "title": "Trải nghiệm số",
        "links": [
            ("Thử đồ ảo bằng AI", "virtual_try_on"),
            ("Đặt lịch hẹn", "appointment"),
            ("Theo dõi đơn hàng", "track_order"),
            ("Hỗ trợ khách hàng", "faqs"),
        ],
    },
    {
        "title": "Nội dung thương hiệu",
        "links": [
            ("Bộ sưu tập", "collections"),
            ("Quy trình may đo", "process"),
            ("Chất liệu vải", "fabrics"),
            ("Tin tức & Blog", "journal"),
        ],
    },
]

FOOTER_COLUMNS = [
    {
        "title": "Sản phẩm",
        "links": [
            ("Vest công sở", "suits"),
            ("Vest cưới", "weddings"),
            ("Áo sơ mi", "shirts"),
            ("Áo gile", "vests"),
            ("Quần âu", "trousers"),
            ("Phụ kiện", "accessories"),
        ],
    },
    {
        "title": "Dịch vụ",
        "links": [
            ("Tất cả dịch vụ", "services"),
            ("May đo theo yêu cầu", "bespoke"),
            ("Thuê trang phục", "rental"),
            ("Sửa đồ", "alterations"),
            ("Đặt lịch hẹn", "appointment"),
        ],
    },
    {
        "title": "Hỗ trợ",
        "links": [
            ("Liên hệ", "contact"),
            ("Theo dõi đơn hàng", "track_order"),
            ("Hỗ trợ khách hàng", "faqs"),
            ("Chính sách & hướng dẫn", "policies"),
        ],
    },
    {
        "title": "Thương hiệu",
        "links": [
            ("Về chúng tôi", "atelier"),
            ("Bộ sưu tập", "collections"),
            ("Quy trình may đo", "process"),
            ("Chất liệu vải", "fabrics"),
            ("Blog", "journal"),
        ],
    },
]

# Điền URL thật khi có. URL rỗng = biểu tượng hiển thị mờ, chưa bấm được.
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
    "visits": "Tiếp khách theo lịch hẹn",
}

# Lựa chọn trong popup quốc gia / ngôn ngữ. Mặc định: Việt Nam, Tiếng Việt.
COUNTRIES = [
    ("VN", "Việt Nam"),
    ("AU", "Úc"),
    ("FR", "Pháp"),
    ("DE", "Đức"),
    ("JP", "Nhật Bản"),
    ("KR", "Hàn Quốc"),
    ("SG", "Singapore"),
    ("GB", "Vương quốc Anh"),
    ("US", "Hoa Kỳ"),
    ("OTHER", "Quốc gia khác"),
]

LANGUAGES = [
    ("vi", "Tiếng Việt"),
    ("en", "English"),
]

# Video chuyển mùa: True = vẽ thêm lớp tuyết rơi (canvas) lên trên video/cảnh tạm.
# Đặt False nếu video thật đã có sẵn tuyết.
VOYAGE_SNOW_OVERLAY = False  # video hiện tại đã có tuyết

# Tông màu của video: "light" (nền sáng → chữ navy) hoặc "dark" (nền tối → chữ kem).
VOYAGE_TONE = "light"

# Số ô ảnh trên "quả cầu" feedback. Ảnh thật: static/images/photography/feedback-1.jpg … feedback-16.jpg
FEEDBACK_COUNT = 16

# ---------------------------------------------------------------- homepage


def home_context():
    """Toàn bộ dữ liệu trang chủ. Gọi mỗi request để nhận ảnh thật mới thêm."""
    return {
        "hero": slot(
            "hero",
            "Hai quý ông trong studio rèm trắng: một người mặc suit trắng ngồi trên ghế dài, người kia mặc áo khoác đen ngồi quay lưng trước tấm gương",
            "draft-hero",
            "ảnh chiến dịch, người mẫu mặc vest đặt ở 1/3 bên phải, nền tối bên trái, ngang 16:9",
        ),
        # "light": ảnh hero có nền sáng (rèm trắng) → header trong suốt dùng chữ navy.
        # Đổi thành "dark" nếu thay bằng ảnh nền tối.
        "hero_tone": "light",
        "categories": [
            {
                "name": "Suit",
                "url_name": "suits",
                "note": "Áo và quần dựng từ số đo của bạn",
                "media": slot("category-suits", "Bộ suit hai mảnh màu xanh navy dệt xương cá, hai khuy, chụp trên nền xám nhạt", "draft-suits", "ảnh suit chính diện, dọc 4:5"),
                # ảnh bên phải: góc nghiêng phải hoặc cận chi tiết
                "detail": slot("category-suits-detail", "Cận ve áo và túi ngực của bộ suit navy dệt xương cá, cài khăn cài túi họa tiết", "draft-suits-detail", "góc nghiêng phải hoặc cận ve áo, dọc 4:5"),
                "detail_label": "Chi tiết ve áo",
            },
            {
                "name": "Áo sơ mi",
                "url_name": "shirts",
                "note": "Cổ và măng sét theo đúng cổ, cổ tay bạn",
                "media": slot("category-shirts", "Áo sơ mi xanh navy đậm gấp gọn, cổ đứng và măng sét bo tròn", "draft-shirts", "ảnh sơ mi chính diện, dọc 4:5"),
                # ảnh bên phải: góc nghiêng phải hoặc cận chi tiết
                "detail": slot("category-shirts-detail", "Cận cổ áo và nẹp khuy của sơ mi xanh navy đậm", "draft-shirts-detail", "góc nghiêng phải hoặc cận cổ áo, dọc 4:5"),
                "detail_label": "Chi tiết cổ áo",
            },
            {
                "name": "Áo gile",
                "url_name": "vests",
                "note": "Mặc cùng bộ vest hoặc mặc riêng",
                "media": slot("category-vests", "Áo gile xanh navy bốn khuy, cổ chữ V, chụp trải phẳng trên nền trắng", "draft-vests", "ảnh áo gile chính diện, dọc 4:5"),
                # ảnh bên phải: góc nghiêng phải hoặc cận chi tiết
                "detail": slot("category-vests-detail", "Áo gile đen năm khuy, cổ chữ V, chụp trải phẳng trên nền trắng", "draft-vests-detail", "góc nghiêng phải hoặc cận hàng khuy, dọc 4:5"),
                "detail_label": "Ảnh sản phẩm",
            },
            {
                "name": "Quần âu",
                "url_name": "trousers",
                "note": "Ống gọn, gấu quần theo đôi giày bạn đi",
                "media": slot("category-trousers", "Quần âu xanh navy ống đứng, ly ép thẳng, chụp trải phẳng trên nền xám nhạt", "draft-trousers", "ảnh quần âu chính diện, dọc 4:5"),
                # ảnh bên phải: góc nghiêng phải hoặc cận chi tiết
                "detail": slot("category-trousers-detail", "Cận cạp quần âu xanh navy với đỉa quần và nút cài", "draft-trousers-detail", "góc nghiêng phải hoặc cận ống quần, dọc 4:5"),
                "detail_label": "Chi tiết cạp quần",
            },
            {
                "name": "Phụ kiện",
                "url_name": "accessories",
                "note": "Cà vạt, khăn cài túi và chi tiết hoàn thiện",
                "media": slot("category-accessories", "Cà vạt xanh xám vải dệt pha, bản nhỏ, chụp trên nền xám nhạt", "draft-accessories", "ảnh phụ kiện chính diện, dọc 4:5"),
                # ảnh bên phải: góc nghiêng phải hoặc cận chi tiết
                "detail": slot("category-accessories-detail", "Cận mặt vải dệt chéo của cà vạt xanh xám", "draft-accessories-detail", "góc nghiêng phải hoặc cận chi tiết, dọc 4:5"),
                "detail_label": "Chất liệu vải",
            },
        ],
        "voyage": video("seasonal-voyage", "images/placeholders/voyage-poster.svg"),
        "voyage_snow": VOYAGE_SNOW_OVERLAY,
        "voyage_tone": VOYAGE_TONE,
        # 4 sản phẩm mẫu cho giai đoạn demo. Sau này lấy từ hệ thống sản phẩm Django.
        "collection": [
            {
                "title": "City Navy",
                "text": "Bộ vest navy kẻ ô chìm cho tuần làm việc.",
                "url_name": "suits",
                "media": slot("collection-city-navy", "Bộ suit navy kẻ ô chìm hai khuy", "draft-city-navy", "vest công sở navy, dọc 3:4"),
            },
            {
                "title": "Open Collar",
                "text": "Sơ mi navy đậm, cổ đứng gọn gàng.",
                "url_name": "shirts",
                "media": slot("collection-open-collar", "Áo sơ mi xanh navy đậm gấp gọn", "draft-open-collar", "sơ mi, dọc 3:4"),
            },
            {
                "title": "Heritage Brown",
                "text": "Vest nâu sọc hai hàng khuy, ve nhọn.",
                "url_name": "suits",
                "media": slot("collection-heritage-brown", "Bộ suit nâu sọc hai hàng khuy, ve nhọn", "draft-black-tie", "vest nâu, dọc 3:4"),
            },
            {
                "title": "Bordeaux",
                "text": "Vest đỏ rượu dệt xương cá cho buổi tối.",
                "url_name": "suits",
                "media": slot("collection-bordeaux", "Bộ suit đỏ rượu dệt xương cá hai khuy", "draft-ceremony", "vest đỏ rượu, dọc 3:4"),
            },
        ],
        "booking": slot("booking", "Thợ may đo số đo cho khách tại phòng thử", "draft-booking", "thợ may đo cho khách, gần vuông"),
        "rental": slot("rental", "Ảnh đen trắng ba người mặc vest kẻ ô và cà vạt đen", "draft-rental", "tủ vest cho thuê, gần vuông"),
        "chapters": [
            {
                "title": "Cuộc trò chuyện",
                "text": "Mọi bộ đồ bắt đầu từ câu hỏi bạn sẽ mặc nó ở đâu: văn phòng, lễ cưới hay một buổi tối dài. Hãy mang theo chiếc áo bạn hay mặc nhất, chúng tôi bắt đầu từ đó.",
                "media": slot("story-wide-atelier", "Phòng tư vấn NCT Tailor với bộ suit sọc navy hai hàng khuy trên ma-nơ-canh", "draft-conversation", "phòng tư vấn, ngang 16:9"),
            },
            {
                "title": "Số đo",
                "text": "Dáng đứng của bạn được dựng thành một bộ rập giấy riêng. Rập được lưu tại tiệm, để lần may sau bắt đầu xa hơn một bước.",
                "media": slot("story-wide-pattern", "Đôi tay thợ đặt rập lên vải navy trên bàn cắt kẻ ô", "draft-measure", "dựng rập trên bàn cắt, ngang 16:9"),
            },
            {
                "title": "Chất liệu",
                "text": "Len, linen và vải sơ mi được so sánh dưới ánh sáng tự nhiên, ngay trên tay bạn, không chọn qua một tấm ảnh nhỏ.",
                "media": slot("story-wide-cloth", "Chân vịt máy may bằng đồng chạy đường chỉ trên vải navy, bên cạnh cây kéo", "cloth-herringbone", "cận chất liệu vải, ngang 16:9"),
            },
            {
                "title": "Thử đồ",
                "text": "Độ cân, cổ áo và độ dài được đánh phấn, chỉnh sửa trước khi bộ đồ rời 334 Hải Phòng.",
                "media": slot("story-wide-cutting", "Tay thợ cầm kéo đồng cắt theo đường phấn trên vải navy", "draft-fitting", "cắt vải theo đường phấn, ngang 16:9"),
            },
        ],
        # Phần câu chuyện (templates/home/story.html, theo video mẫu). ẢNH TẠM — thay sau.
        # flash: ảnh chớp liên tục ở giữa · rounds: 4 vòng, mỗi vòng 5 ảnh (khớp 4 chương)
        # bg_intro / bg_explore: ảnh nền cho "NCT TAILOR / BIẾT VỀ" và "KHÁM PHÁ" (None = nền màu)
        "tale": {
            "bg_intro": None,
            "bg_explore": None,
            "flash": ["feedback-2", "story-measure", "service-group-tweed", "feedback-6", "story-cloth",
                      "service-bespoke-fitting", "feedback-11", "collection-city-navy", "feedback-13",
                      "service-atelier-face", "feedback-14", "service-group-sand", "story-wide-cutting",
                      "feedback-15", "service-alterations-cuff", "collection-open-collar", "feedback-16",
                      "service-bespoke-safari", "story-wide-pattern", "service-group-plaid-bw",
                      "service-atelier-seated", "service-rental-shawl-tuxedo"],
            "rounds": [
                ["feedback-1", "service-bespoke-portrait", "feedback-3", "feedback-4", "story-conversation"],
                ["story-fitting", "story-measure", "feedback-5", "service-atelier-hands", "feedback-7"],
                ["service-personal-fabric", "story-cloth", "feedback-8", "collection-heritage-brown", "feedback-9"],
                ["service-rental-couple", "feedback-10", "feedback-12", "collection-bordeaux", "service-bespoke-plaid"],
            ],
        },
        # Feedback khách hàng: CHƯA có nội dung thật. Thay quote/name trong _feedback()
        # bằng phản hồi khách đã đồng ý, và đặt ảnh vào static/images/photography/.
        "feedback": [_feedback(n) for n in range(1, FEEDBACK_COUNT + 1)],
    }


_FEEDBACK_SHAPES = ["portrait", "wide", "tall", "square"]
_FEEDBACK_PLACEHOLDERS = [
    "cloth-houndstooth", "cloth-pinstripe", "cloth-windowpane", "cloth-twill",
    "cloth-birdseye", "cloth-glen", "cloth-flannel", "cloth-herringbone",
]


# Mô tả ảnh (alt) riêng cho từng ô đã có ảnh thật. Ô chưa có: dùng mô tả chung.
# Ô và tỉ lệ khung: 1,5,9,13 vuông · 2,6,10,14 dọc 2:3 · 3,7,11,15 ngang 4:3 · 4,8,12,16 dọc 4:5
FEEDBACK_ALT = {
    2: "Quý ông mặc tuxedo đen ve satin, sơ mi trắng và nơ đen, chỉnh cổ tay áo trước rèm nhung",
    4: "Chú rể và nhóm phù rể mặc vest đen cùng bước xuống cầu thang, ảnh đen trắng",
    6: "Ba chàng trai mặc blazer navy, sơ mi trắng, cà vạt sọc và giày sneaker, chụp trên nền trắng",
    8: "Ba quý ông mặc tuxedo đen trong buổi tiệc, một người cầm máy ảnh chụp lại",
    10: "Ba quý ông mặc vest công sở, một người lớn tuổi ngồi ghế bành, hai người đứng phía sau",
    14: "Nhóm phù rể giúp chú rể thắt nơ và mang giày trước lễ cưới",
    12: "Áo tuxedo trắng, sơ mi và nơ đen treo trên tường, đôi giày da bóng đặt trên ghế gỗ",
    16: "Quý ông mặc tuxedo đen và nơ đen, cầm ly cocktail đứng trước rèm nhung vàng",
    1: "Khách hàng đeo kính mặc suit ba mảnh màu xám và cà vạt đỏ đô, ngồi trên ghế trước tủ kính của tiệm",
    3: "Khách hàng mặc suit xám và cà vạt sọc, ngồi cười trên ghế trước cửa tiệm",
    5: "Khách hàng thử suit ba mảnh màu xám than trước gương trong phòng thử của tiệm",
    7: "Khách hàng mặc suit hai hàng khuy màu xám và cà vạt đỏ đô, đứng giữa các giá áo của tiệm",
    9: "Khách hàng đeo kính mặc suit ba mảnh màu nâu đỏ, đứng dưới biển hiệu NCT Tailor",
    11: "Khách hàng đeo kính mặc suit ba mảnh màu đen và cà vạt chấm bi, đứng trong phòng khách của tiệm",
    13: "Khách hàng mặc vest đen chụp ảnh qua gương trong cửa hàng NCT Tailor",
    15: "Khách hàng mặc suit hai hàng khuy màu nâu đứng dưới biển hiệu NCT Tailor",
    6: "Khách hàng mặc áo vest navy và quần trắng ngồi trên ghế sofa da của tiệm",
    16: "Bộ suit ba mảnh màu xanh rêu trên ma-nơ-canh cạnh máy may cổ trong tủ kính của tiệm",
}

# Ô có ảnh khách chụp dọc: dùng khung dọc 4:5 thay cho khung mặc định của ô.
FEEDBACK_SHAPE_OVERRIDE = {n: "portrait" for n in (1, 3, 5, 6, 7, 9, 11, 13, 15)}


# Lời nhận xét + tên khách theo số ô. Chỉ dùng lời và ảnh khách đã đồng ý.
# Lời nhận xét giữ nguyên dấu ngoặc kép.
FEEDBACK_TEXT = {
    1: ("“I didn’t expect a tailored suit to feel this comfortable”", "John"),
    3: ("“The staff were very helpful, making it easy to choose the right fabric.”", "Johny"),
    5: ("“Các bạn chú ý khá kỹ đến những chi tiết nhỏ”", "Trần Văn Anh"),
    7: ("“Đo khá kỹ, áo nhận về vừa đúng vóc dáng”", "Cao Văn Lầu"),
    9: ("“Lần đầu may vest, nhưng mọi thứ đều khá dễ dàng”", "Tài Lộc"),
    10: ("“Từ lúc thử áo đến nhận thành phẩm đều khá hài lòng”", "Hoàng Tiến Đạt"),
    11: ("“Vải mềm, mặc cả ngày vẫn dễ chịu”", "Võ Văn Hiếu"),
    13: ("“Áo không chỉ đẹp mà còn dễ mặc, dễ vận động”", "Võ Quang Trí"),
    15: ("“Chúc quán được điểm A CAP2”", "Sáu Hai"),
    6: ("“Every fitting was handled with care and attention”", "Michael"),
    16: ("“Áo được chỉnh đúng những chỗ tôi mong muốn”", "Lê Nhật Trường"),
}


def _feedback(n):
    quote, name = FEEDBACK_TEXT.get(n, ("", ""))
    return {
        "shape": FEEDBACK_SHAPE_OVERRIDE.get(n, _FEEDBACK_SHAPES[(n * 3) % len(_FEEDBACK_SHAPES)]),
        "quote": quote,
        "name": name,
        "media": slot(
            f"feedback-{n}",
            FEEDBACK_ALT.get(n, "Khách hàng mặc trang phục NCT Tailor"),
            _FEEDBACK_PLACEHOLDERS[(n - 1) % len(_FEEDBACK_PLACEHOLDERS)],
            "ảnh khách hàng, đã được khách đồng ý",
        ),
    }


# ---------------------------------------------------------------- sản phẩm

# Sản phẩm theo danh mục (trang danh sách). Mỗi sản phẩm có một hoặc nhiều màu;
# mỗi màu có danh sách ảnh (ảnh đầu hiện sẵn, rê chuột thì lướt sang ảnh sau).
# Ảnh: static/images/products/. Chưa có giá: tiệm sẽ cập nhật.
PRODUCTS = {
    "suits": [
        {
            "name": "Suit Plume tím đậm vân xương cá Super 160's",
            "slug": "suit-do-ruou-xuong-ca",
            # Thử đồ ảo (demo): ảnh trước/sau CHUẨN BỊ SẴN, không tạo bằng AI.
            "tryon": {"before": "images/tryon/suit-do-ruou-xuong-ca-truoc.webp", "after": "images/tryon/suit-do-ruou-xuong-ca-sau.webp"},
            "colors": [
                {"name": "Tím đậm", "hex": "#4a2c33", "group": "Tím", "images": [
                    ("images/products/suit-do-ruou-xuong-ca-1.webp", "Bộ suit tím đậm vân xương cá, hai khuy"),
                    ("images/products/suit-do-ruou-xuong-ca-2.webp", "Cận ve áo và túi ngực của suit tím đậm"),
                    ("images/products/suit-do-ruou-xuong-ca-quan.webp", "Quần suit tím đậm vân xương cá nhìn từ phía sau, túi sau cài khuy"),
                ]},
            ],
        },
        {
            "name": "Suit Plume nâu sọc mảnh Super 150's",
            "slug": "suit-nau-hai-hang-khuy",
            # Thử đồ ảo (demo): ảnh trước/sau CHUẨN BỊ SẴN, không tạo bằng AI.
            "tryon": {"before": "images/tryon/suit-nau-hai-hang-khuy-truoc.svg", "after": "images/tryon/suit-nau-hai-hang-khuy-sau.svg"},
            "colors": [
                {"name": "Nâu sọc", "hex": "#6b5848", "group": "Nâu", "images": [
                    ("images/products/suit-nau-hai-hang-khuy-1.webp", "Bộ suit nâu sọc mảnh hai hàng khuy, ve nhọn"),
                    ("images/products/suit-nau-hai-hang-khuy-2.webp", "Cận ve nhọn và hàng khuy của suit nâu sọc"),
                    ("images/products/suit-nau-hai-hang-khuy-quan.webp", "Quần suit nâu sọc mảnh nhìn từ phía sau, gấu lật"),
                ]},
            ],
        },
        {
            "name": "Suit Brunico xanh midnight kẻ Glen Plaid Super 160's",
            "slug": "suit-navy-ke-o-chim",
            # Thử đồ ảo (demo): ảnh trước/sau CHUẨN BỊ SẴN, không tạo bằng AI.
            "tryon": {"before": "images/tryon/suit-navy-ke-o-chim-truoc.svg", "after": "images/tryon/suit-navy-ke-o-chim-sau.svg"},
            "colors": [
                {"name": "Xanh midnight", "hex": "#262a48", "group": "Xanh dương", "images": [
                    ("images/products/suit-navy-ke-o-chim-1.webp", "Bộ suit xanh midnight kẻ Glen Plaid, hai khuy"),
                    ("images/products/suit-navy-ke-o-chim-2.webp", "Cận ve áo và túi ngực của suit xanh midnight"),
                    ("images/products/suit-navy-ke-o-chim-quan.webp", "Quần suit xanh midnight kẻ Glen Plaid nhìn từ phía sau"),
                ]},
            ],
        },
        {
            "name": "Suit Plume hai hàng khuy màu be, len Iride",
            "slug": "suit-plume-be-hai-hang-khuy",
            "colors": [
                {"name": "Be", "hex": "#807158", "group": "Nâu", "images": [
                    ("images/products/suit-plume-be-hai-hang-khuy-1.webp", "Bộ suit màu be hai hàng khuy, ve nhọn, khuy sáng màu"),
                    ("images/products/suit-plume-be-hai-hang-khuy-2.webp", "Cận ve nhọn và hàng khuy của suit màu be"),
                    ("images/products/suit-plume-be-hai-hang-khuy-quan.webp", "Cận cạp quần màu be: đai cài khuy, ly quần và túi chéo khâu tay"),
                ]},
            ],
        },
        {
            "name": "Suit Plume Iride Màu Nâu Đậm, Len và Lụa",
            "slug": "suit-plume-nau-dam-len-lua",
            "colors": [
                {"name": "Nâu đậm", "hex": "#3c302d", "group": "Nâu", "images": [
                    ("images/products/suit-plume-nau-dam-len-lua-1.webp", "Bộ suit nâu đậm len pha lụa, hai khuy"),
                    ("images/products/suit-plume-nau-dam-len-lua-2.webp", "Cận ve áo và túi ngực của suit nâu đậm"),
                    ("images/products/suit-plume-nau-dam-len-lua-quan.webp", "Quần suit nâu đậm len pha lụa, ly quần mở, nhìn từ phía trước"),
                ]},
            ],
        },
        {
            "name": "Suit Brunico xám vân sharkskin len Escorial",
            "slug": "suit-brunico-xam-sharkskin",
            "colors": [
                {"name": "Xám", "hex": "#5a595a", "group": "Xám", "images": [
                    ("images/products/suit-brunico-xam-sharkskin-1.webp", "Bộ suit xám vân sharkskin, hai khuy"),
                    ("images/products/suit-brunico-xam-sharkskin-2.webp", "Cận ve áo và túi ngực của suit xám"),
                    ("images/products/suit-brunico-xam-sharkskin-quan.webp", "Quần suit xám sharkskin nhìn từ phía sau, túi sau cài khuy"),
                ]},
            ],
        },
        {
            "name": "Suit Brunico xám than vân xương cá Super 150's wool",
            "slug": "suit-brunico-xam-than-xuong-ca",
            "colors": [
                {"name": "Xám than", "hex": "#26282c", "group": "Đen", "images": [
                    ("images/products/suit-brunico-xam-than-xuong-ca-1.webp", "Bộ suit xám than vân xương cá, hai khuy"),
                    ("images/products/suit-brunico-xam-than-xuong-ca-2.webp", "Cận ve áo và túi ngực của suit xám than"),
                    ("images/products/suit-brunico-xam-than-xuong-ca-quan.webp", "Quần suit xám than xương cá nhìn từ phía sau"),
                ]},
            ],
        },
        {
            "name": "Suit Brunico Essential Màu Xanh Midnight, Vải Gabardine Len Super 160's",
            "slug": "suit-brunico-essential-xanh-midnight",
            "colors": [
                {"name": "Xanh midnight", "hex": "#1c1f2e", "group": "Xanh dương", "images": [
                    ("images/products/suit-brunico-essential-xanh-midnight-1.webp", "Bộ suit xanh midnight trơn vải gabardine, hai khuy"),
                    ("images/products/suit-brunico-essential-xanh-midnight-quan.webp", "Quần suit xanh midnight trơn nhìn từ phía sau, gấu lật"),
                ]},
            ],
        },
        {
            "name": "Suit Brunico Kẻ Ô Cửa Sổ Màu Xám, Len Super 160's và Lụa",
            "slug": "suit-brunico-xam-ke-o-cua-so",
            "colors": [
                {"name": "Xám kẻ ô", "hex": "#55574f", "group": "Xám", "images": [
                    ("images/products/suit-brunico-xam-ke-o-cua-so-1.webp", "Bộ suit xám kẻ ô cửa sổ, hai khuy"),
                    ("images/products/suit-brunico-xam-ke-o-cua-so-quan.webp", "Quần suit xám kẻ ô cửa sổ nhìn từ phía sau"),
                ]},
            ],
        },
        {
            "name": "Suit Brunico Xanh Navy Kẻ Carô, Len Escorial",
            "slug": "suit-brunico-navy-ke-caro",
            "colors": [
                {"name": "Navy kẻ carô", "hex": "#262838", "group": "Xanh dương", "images": [
                    ("images/products/suit-brunico-navy-ke-caro-1.webp", "Bộ suit xanh navy kẻ carô, hai khuy"),
                    ("images/products/suit-brunico-navy-ke-caro-quan.webp", "Quần suit xanh navy kẻ carô nhìn từ phía sau, gấu lật"),
                ]},
            ],
        },
        {
            "name": "Bộ Suit Nam Brunico Len Super 210's Màu Xanh Navy Kẻ Sọc Dọc",
            "slug": "suit-brunico-navy-soc-doc-210",
            "colors": [
                {"name": "Xanh navy", "hex": "#1c2233", "group": "Xanh dương", "images": [
                    ("images/products/suit-brunico-navy-soc-doc-210-1.webp", "Bộ suit Brunico xanh navy kẻ sọc dọc, ve chữ K, hai khuy"),
                    ("images/products/suit-brunico-navy-soc-doc-210-quan.webp", "Quần suit xanh navy kẻ sọc dọc, mặt trước"),
                ]},
            ],
        },
        {
            "name": "Bộ Suit Nam Brunico Len Super 160's Màu Đen Cổ Điển",
            "slug": "suit-brunico-den-160",
            "colors": [
                {"name": "Đen", "hex": "#141414", "group": "Đen", "images": [
                    ("images/products/suit-brunico-den-160-1.webp", "Bộ suit Brunico đen, ve chữ K, hai khuy, túi nắp"),
                    ("images/products/suit-brunico-den-160-quan.webp", "Quần suit đen nhìn từ phía sau, túi sau cài khuy, gấu lật"),
                ]},
            ],
        },
        {
            "name": "Bộ Suit Nam Brunico Len Super 150's Họa Tiết Xương Cá Màu Xanh Navy",
            "slug": "suit-brunico-navy-xuong-ca-150",
            "colors": [
                {"name": "Xanh navy", "hex": "#25335c", "group": "Xanh dương", "images": [
                    ("images/products/suit-brunico-navy-xuong-ca-150-1.webp", "Bộ suit Brunico xanh navy họa tiết xương cá, ve chữ K, hai khuy"),
                    ("images/products/suit-brunico-navy-xuong-ca-150-quan.webp", "Quần suit xanh navy xương cá nhìn từ phía sau, túi sau cài khuy"),
                ]},
            ],
        },
    ],
}
# Vest cưới: mỗi sản phẩm là một bộ (áo + quần)
PRODUCTS["weddings"] = [
    {
        "name": "Áo blazer Virgilio màu trắng bằng len Barathea Super 160's",
        "slug": "blazer-virgilio-trang-barathea",
        "colors": [
            {"name": "Trắng ngà", "hex": "#f1ede2", "group": "Trắng", "images": [
                ("images/products/blazer-virgilio-trang-barathea-1.webp", "Áo blazer Virgilio trắng ngà, ve nhọn bằng lụa, một khuy"),
                ("images/products/blazer-virgilio-trang-barathea-2.webp", "Người mẫu mặc blazer Virgilio trắng với quần đen và nơ đen"),
            ]},
        ],
    },
    {
        "name": "Suit Brunico màu xanh navy bằng len họa tiết Glen Plaid",
        "slug": "suit-brunico-navy-glen-plaid",
        "colors": [
            {"name": "Xanh navy", "hex": "#2c3e5c", "group": "Xanh dương", "images": [
                ("images/products/suit-brunico-navy-glen-plaid-1.webp", "Bộ suit Brunico xanh navy họa tiết Glen Plaid, ve chữ V, hai khuy"),
                ("images/products/suit-brunico-navy-glen-plaid-2.webp", "Quần suit xanh navy nhìn từ phía sau, túi sau cài khuy"),
            ]},
        ],
    },
    {
        "name": "Blazer Virgilio màu Bordeaux bằng nhung cotton",
        "slug": "blazer-virgilio-bordeaux-nhung",
        "colors": [
            {"name": "Bordeaux", "hex": "#4a1820", "group": "Tím", "images": [
                ("images/products/blazer-virgilio-bordeaux-nhung-1.webp", "Blazer Virgilio nhung cotton màu Bordeaux, ve nhọn, một khuy"),
                ("images/products/blazer-virgilio-bordeaux-nhung-2.webp", "Cận khuy bọc nhung và ve áo của blazer Bordeaux"),
            ]},
        ],
    },
    {
        "name": "Tuxedo màu đen bằng len Barathea Super 160's",
        "slug": "tuxedo-den-barathea-ve-sam",
        "colors": [
            {"name": "Đen", "hex": "#1b1b1d", "group": "Đen", "images": [
                ("images/products/tuxedo-den-barathea-ve-sam-1.webp", "Tuxedo đen ve cổ sam bằng lụa, một khuy bọc vải"),
                ("images/products/tuxedo-den-barathea-ve-sam-2.webp", "Quần tuxedo đen nhìn từ phía sau, dải satin dọc ống"),
            ]},
        ],
    },
    {
        "name": "Tuxedo Policleto màu đen bằng len Super 160's",
        "slug": "tuxedo-policleto-den",
        "colors": [
            {"name": "Đen", "hex": "#111113", "group": "Đen", "images": [
                ("images/products/tuxedo-policleto-den-1.webp", "Tuxedo Policleto đen, ve nhọn phủ satin"),
                ("images/products/tuxedo-policleto-den-2.webp", "Quần tuxedo Policleto nhìn từ phía sau, dải satin dọc ống"),
            ]},
        ],
    },
    {
        "name": "Tuxedo Policleto màu xanh midnight blue bằng len Super 160's",
        "slug": "tuxedo-policleto-midnight",
        "colors": [
            {"name": "Xanh midnight", "hex": "#1c2030", "group": "Xanh dương", "images": [
                ("images/products/tuxedo-policleto-midnight-1.webp", "Tuxedo Policleto xanh midnight, ve nhọn phủ satin đen"),
                ("images/products/tuxedo-policleto-midnight-2.webp", "Quần tuxedo xanh midnight nhìn từ phía sau, dải satin dọc ống"),
            ]},
        ],
    },
    {
        "name": "Suit ba mảnh Brunico màu xanh navy họa tiết Windowpane",
        "slug": "suit-ba-manh-brunico-navy-windowpane",
        "colors": [
            {"name": "Xanh navy", "hex": "#262b38", "group": "Xanh dương", "images": [
                ("images/products/suit-ba-manh-brunico-navy-windowpane-1.webp", "Suit ba mảnh xanh navy kẻ Windowpane, áo vest và gile"),
                ("images/products/suit-ba-manh-brunico-navy-windowpane-2.webp", "Quần suit xanh navy Windowpane nhìn từ phía sau"),
            ]},
        ],
    },
    {
        "name": "Suit Lipari màu nâu bằng len Super 160's (Double-breasted)",
        "slug": "suit-lipari-nau-hai-hang-khuy",
        "colors": [
            {"name": "Nâu", "hex": "#3b2a24", "group": "Nâu", "images": [
                ("images/products/suit-lipari-nau-hai-hang-khuy-1.webp", "Suit Lipari nâu hai hàng khuy, ve nhọn"),
                ("images/products/suit-lipari-nau-hai-hang-khuy-2.webp", "Quần suit Lipari nâu nhìn nghiêng phía trước, có ly"),
            ]},
        ],
    },
    {
        "name": "Suit Lipari màu xanh navy bằng len dệt Twill (Double-breasted)",
        "slug": "suit-lipari-navy-twill",
        "colors": [
            {"name": "Xanh navy", "hex": "#24263a", "group": "Xanh dương", "images": [
                ("images/products/suit-lipari-navy-twill-1.webp", "Suit Lipari xanh navy hai hàng khuy, ve nhọn"),
                ("images/products/suit-lipari-navy-twill-2.webp", "Quần suit Lipari xanh navy nhìn từ phía sau, túi sau cài khuy"),
            ]},
        ],
    },
    {
        "name": "Suit Nam Brunico Len Super 210's Màu Xanh Navy Họa Tiết Kẻ Ô Windowpane",
        "slug": "suit-brunico-navy-windowpane-210",
        "colors": [
            {"name": "Xanh navy", "hex": "#262a3a", "group": "Xanh dương", "images": [
                ("images/products/suit-brunico-navy-windowpane-210-1.webp", "Suit Brunico xanh navy kẻ ô Windowpane, ve chữ K, hai khuy"),
            ]},
        ],
    },
]

# Áo sơ mi: kích cỡ theo vòng cổ (pages/product_details.py → SHIRT_SIZES)
PRODUCTS["shirts"] = [
    {
        "name": "Áo Sơ Mi Nam Trắng Essential Cotton Poplin Tay French Cuff",
        "slug": "so-mi-evening-trang-french-cuff",
        "colors": [
            {"name": "Trắng", "hex": "#f6f5f1", "group": "Trắng", "images": [
                ("images/products/so-mi-evening-trang-french-cuff-1.webp", "Áo sơ mi trắng gấp gọn, nẹp che khuy, cổ tay French Cuff"),
                ("images/products/so-mi-evening-trang-french-cuff-2.webp", "Người mẫu mặc áo sơ mi trắng nhìn từ phía sau, cài khuy măng sét"),
            ]},
        ],
    },
    {
        "name": "Áo Sơ Mi Nam Evening Essential Cotton Đen Tay French Cuff",
        "slug": "so-mi-evening-den-french-cuff",
        "colors": [
            {"name": "Đen", "hex": "#151515", "group": "Đen", "images": [
                ("images/products/so-mi-evening-den-french-cuff-1.webp", "Áo sơ mi đen gấp gọn, nẹp che khuy, cổ tay French Cuff"),
                ("images/products/so-mi-evening-den-french-cuff-2.webp", "Người mẫu mặc áo sơ mi đen nhìn từ phía sau, cài khuy măng sét"),
            ]},
            {"name": "Xanh navy", "hex": "#1f2638", "group": "Xanh dương", "images": [
                ("images/products/so-mi-xanh-navy-1.webp", "Áo sơ mi xanh navy gấp gọn, cổ nhọn, khuy xà cừ"),
                ("images/products/so-mi-xanh-navy-2.webp", "Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau"),
            ]},
        ],
    },
    {
        "name": "Áo Sơ Mi Nam Evening Lụa Cao Cấp Màu Nâu Đậm",
        "slug": "so-mi-evening-lua-nau-dam",
        "colors": [
            {"name": "Nâu đậm", "hex": "#3a2a22", "group": "Nâu", "images": [
                ("images/products/so-mi-evening-lua-nau-dam-1.webp", "Áo sơ mi lụa nâu đậm gấp gọn, nẹp che khuy, cổ tay French Cuff"),
                ("images/products/so-mi-evening-lua-nau-dam-2.webp", "Người mẫu mặc áo sơ mi lụa nâu đậm nhìn từ phía sau"),
            ]},
        ],
    },
    {
        "name": "Áo Sơ Mi Nam Evening Cotton Twill Màu Nâu Đậm",
        "slug": "so-mi-evening-twill-nau-dam",
        "colors": [
            {"name": "Nâu đậm", "hex": "#3b2b28", "group": "Nâu", "images": [
                ("images/products/so-mi-evening-twill-nau-dam-1.webp", "Áo sơ mi cotton twill nâu đậm gấp gọn, nẹp che khuy"),
                ("images/products/so-mi-evening-twill-nau-dam-2.webp", "Cận chất vải cotton twill nâu đậm"),
            ]},
        ],
    },
    {
        "name": "Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Da Trời Tay French Cuff",
        "slug": "so-mi-formal-xanh-da-troi-french-cuff",
        "colors": [
            {"name": "Xanh da trời", "hex": "#c9d8f0", "group": "Xanh dương", "images": [
                ("images/products/so-mi-formal-xanh-da-troi-french-cuff-1.webp", "Áo sơ mi xanh da trời gấp gọn, cổ nhọn, cổ tay French Cuff"),
                ("images/products/so-mi-formal-xanh-da-troi-french-cuff-2.webp", "Người mẫu mặc áo sơ mi xanh da trời nhìn từ phía sau, cài khuy măng sét"),
            ]},
        ],
    },
    {
        "name": "Áo Sơ Mi Nam Formal Essential Cotton Màu Trắng Cao Cấp",
        "slug": "so-mi-formal-trang",
        "colors": [
            {"name": "Trắng", "hex": "#f7f7f5", "group": "Trắng", "images": [
                ("images/products/so-mi-formal-trang-1.webp", "Áo sơ mi trắng gấp gọn, cổ nhọn, cổ tay bo tròn"),
                ("images/products/so-mi-formal-trang-2.webp", "Người mẫu mặc áo sơ mi trắng nhìn từ phía sau"),
            ]},
        ],
    },
    # Cùng dòng với áo sơ mi đen ở trên: hai sản phẩm đều có 2 màu (navy + đen)
    {
        "name": "Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Navy Cao Cấp",
        "slug": "so-mi-xanh-navy",
        "colors": [
            {"name": "Xanh navy", "hex": "#1f2638", "group": "Xanh dương", "images": [
                ("images/products/so-mi-xanh-navy-1.webp", "Áo sơ mi xanh navy gấp gọn, cổ nhọn, khuy xà cừ"),
                ("images/products/so-mi-xanh-navy-2.webp", "Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau"),
            ]},
            {"name": "Đen", "hex": "#151515", "group": "Đen", "images": [
                ("images/products/so-mi-evening-den-french-cuff-1.webp", "Áo sơ mi đen gấp gọn, nẹp che khuy, cổ tay French Cuff"),
                ("images/products/so-mi-evening-den-french-cuff-2.webp", "Người mẫu mặc áo sơ mi đen nhìn từ phía sau, cài khuy măng sét"),
            ]},
        ],
    },
    # Hai sản phẩm cùng dòng (hồng nhạt + xanh navy), mỗi sản phẩm có 2 màu
    {
        "name": "Áo Sơ Mi Nam Formal Cotton Chambray Màu Hồng Nhạt",
        "slug": "so-mi-chambray-hong-nhat",
        "colors": [
            {"name": "Hồng nhạt", "hex": "#e3d3e6", "group": "Tím", "images": [
                ("images/products/so-mi-chambray-hong-nhat-1.webp", "Áo sơ mi chambray hồng nhạt gấp gọn, cổ Spread, khuy xà cừ"),
                ("images/products/so-mi-chambray-hong-nhat-2.webp", "Người mẫu mặc áo sơ mi hồng nhạt nhìn từ phía sau"),
            ]},
            {"name": "Xanh navy", "hex": "#7d84a3", "group": "Xanh dương", "images": [
                ("images/products/so-mi-formal-navy-slim-fit-1.webp", "Áo sơ mi xanh navy gấp gọn, cổ Spread, khuy xà cừ"),
                ("images/products/so-mi-formal-navy-slim-fit-2.webp", "Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau"),
            ]},
        ],
    },
    {
        "name": "Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Navy Dáng Slim Fit",
        "slug": "so-mi-formal-navy-slim-fit",
        "colors": [
            {"name": "Xanh navy", "hex": "#7d84a3", "group": "Xanh dương", "images": [
                ("images/products/so-mi-formal-navy-slim-fit-1.webp", "Áo sơ mi xanh navy gấp gọn, cổ Spread, khuy xà cừ"),
                ("images/products/so-mi-formal-navy-slim-fit-2.webp", "Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau"),
            ]},
            {"name": "Hồng nhạt", "hex": "#e3d3e6", "group": "Tím", "images": [
                ("images/products/so-mi-chambray-hong-nhat-1.webp", "Áo sơ mi chambray hồng nhạt gấp gọn, cổ Spread, khuy xà cừ"),
                ("images/products/so-mi-chambray-hong-nhat-2.webp", "Người mẫu mặc áo sơ mi hồng nhạt nhìn từ phía sau"),
            ]},
        ],
    },
    {
        "name": "Áo Sơ Mi Nam Formal Cotton Màu Xanh Nhạt Cao Cấp",
        "slug": "so-mi-fil-a-fil-xanh-nhat",
        "colors": [
            {"name": "Xanh nhạt", "hex": "#5f7fb8", "group": "Xanh dương", "images": [
                ("images/products/so-mi-fil-a-fil-xanh-nhat-1.webp", "Áo sơ mi Fil-à-Fil xanh nhạt gấp gọn, cổ Spread, khuy xà cừ"),
                ("images/products/so-mi-fil-a-fil-xanh-nhat-2.webp", "Người mẫu mặc áo sơ mi Fil-à-Fil xanh nhạt nhìn từ phía sau"),
            ]},
        ],
    },
]

# Quần âu: kích cỡ theo size châu Âu 44–58 (pages/product_details.py → TROUSER_*)
# Hai sản phẩm Tigullio cùng dòng (taupe + navy), mỗi sản phẩm có 2 màu
PRODUCTS["trousers"] = [
    {
        "name": "Quần Âu Nam Tigullio Chất Liệu Len Màu Taupe",
        "slug": "quan-au-tigullio-taupe",
        "colors": [
            {"name": "Taupe", "hex": "#8a7563", "group": "Nâu", "images": [
                ("images/products/quan-au-tigullio-taupe-1.webp", "Quần âu Tigullio màu taupe, mặt trước"),
                ("images/products/quan-au-tigullio-taupe-2.webp", "Cận cạp và túi quần âu Tigullio màu taupe"),
            ]},
            {"name": "Xanh navy", "hex": "#1d2233", "group": "Xanh dương", "images": [
                ("images/products/quan-au-tigullio-navy-1.webp", "Quần âu Tigullio màu xanh navy, mặt trước"),
                ("images/products/quan-au-tigullio-navy-2.webp", "Cận cạp và túi quần âu Tigullio màu xanh navy"),
            ]},
        ],
    },
    {
        "name": "Quần Âu Nam Tigullio Len Màu Xanh Navy",
        "slug": "quan-au-tigullio-navy",
        "colors": [
            {"name": "Xanh navy", "hex": "#1d2233", "group": "Xanh dương", "images": [
                ("images/products/quan-au-tigullio-navy-1.webp", "Quần âu Tigullio màu xanh navy, mặt trước"),
                ("images/products/quan-au-tigullio-navy-2.webp", "Cận cạp và túi quần âu Tigullio màu xanh navy"),
            ]},
            {"name": "Taupe", "hex": "#8a7563", "group": "Nâu", "images": [
                ("images/products/quan-au-tigullio-taupe-1.webp", "Quần âu Tigullio màu taupe, mặt trước"),
                ("images/products/quan-au-tigullio-taupe-2.webp", "Cận cạp và túi quần âu Tigullio màu taupe"),
            ]},
        ],
    },
    {
        "name": "Quần Âu Nam Elba Cotton Sea Island Và Len Màu Trắng Ngà",
        "slug": "quan-au-elba-trang-nga",
        "colors": [
            {"name": "Trắng ngà", "hex": "#efeadc", "group": "Trắng", "images": [
                ("images/products/quan-au-elba-trang-nga-1.webp", "Quần âu Elba trắng ngà hai ly, mặt trước"),
                ("images/products/quan-au-elba-trang-nga-2.webp", "Cận cạp và hai ly quần Elba trắng ngà"),
            ]},
        ],
    },
    {
        "name": "Quần Âu Nam Tigullio Len Super 130's Sharkskin Màu Taupe",
        "slug": "quan-au-tigullio-sharkskin-taupe",
        "colors": [
            {"name": "Taupe", "hex": "#8f8274", "group": "Nâu", "images": [
                ("images/products/quan-au-tigullio-sharkskin-taupe-1.webp", "Quần âu Tigullio Sharkskin màu taupe, mặt trước"),
                ("images/products/quan-au-tigullio-sharkskin-taupe-2.webp", "Cận cạp quần Tigullio Sharkskin màu taupe"),
            ]},
        ],
    },
    {
        "name": "Quần Âu Nam Tigullio Len Gabardine Mélange Màu Taupe Dáng Regular Fit",
        "slug": "quan-au-tigullio-gabardine-taupe",
        "colors": [
            {"name": "Taupe nhạt", "hex": "#b3a796", "group": "Nâu", "images": [
                ("images/products/quan-au-tigullio-gabardine-taupe-1.webp", "Quần âu Tigullio Gabardine Mélange màu taupe, mặt trước"),
                ("images/products/quan-au-tigullio-gabardine-taupe-2.webp", "Cận túi sau có khuy cài của quần Tigullio Gabardine"),
            ]},
        ],
    },
    {
        "name": "Quần Âu Nam Tigullio Vải Zefiro Màu Xanh Royal Blue Dáng Regular Fit",
        "slug": "quan-au-tigullio-zefiro-royal-blue",
        "colors": [
            {"name": "Xanh Royal Blue", "hex": "#2d4373", "group": "Xanh dương", "images": [
                ("images/products/quan-au-tigullio-zefiro-royal-blue-1.webp", "Quần âu Tigullio vải Zefiro xanh Royal Blue, mặt trước"),
                ("images/products/quan-au-tigullio-zefiro-royal-blue-2.webp", "Cận cạp và túi quần Tigullio Zefiro xanh Royal Blue"),
            ]},
        ],
    },
    {
        "name": "Quần Âu Nam Tigullio Len Màu Tím Đậm Dáng Regular Fit",
        "slug": "quan-au-tigullio-tim-dam",
        "colors": [
            {"name": "Tím đậm", "hex": "#3e2329", "group": "Tím", "images": [
                ("images/products/quan-au-tigullio-tim-dam-1.webp", "Quần âu Tigullio len tím đậm, mặt trước"),
                ("images/products/quan-au-tigullio-tim-dam-2.webp", "Cận đai điều chỉnh và túi phụ có khuy của quần Tigullio tím đậm"),
            ]},
        ],
    },
    # Hai sản phẩm Elba Zefiro cùng dòng (petroleum + taupe), mỗi sản phẩm có 2 màu
    {
        "name": "Quần Âu Nam Elba Vải Zefiro Màu Xanh Petroleum Dáng Tailored Fit",
        "slug": "quan-au-elba-zefiro-petroleum",
        "colors": [
            {"name": "Xanh Petroleum", "hex": "#3d7f8a", "group": "Xanh dương", "images": [
                ("images/products/quan-au-elba-zefiro-petroleum-1.webp", "Quần âu Elba vải Zefiro xanh Petroleum, mặt trước"),
                ("images/products/quan-au-elba-zefiro-petroleum-2.webp", "Cận cạp và ly quần Elba Zefiro xanh Petroleum"),
            ]},
            {"name": "Taupe", "hex": "#8c8578", "group": "Nâu", "images": [
                ("images/products/quan-au-elba-zefiro-taupe-1.webp", "Quần âu Elba vải Zefiro màu taupe hai ly, mặt trước"),
                ("images/products/quan-au-elba-zefiro-taupe-2.webp", "Cận cạp và hai ly quần Elba Zefiro màu taupe"),
            ]},
        ],
    },
    {
        "name": "Quần Âu Nam Elba Vải Zefiro Màu Taupe Dáng Relaxed Fit",
        "slug": "quan-au-elba-zefiro-taupe",
        "colors": [
            {"name": "Taupe", "hex": "#8c8578", "group": "Nâu", "images": [
                ("images/products/quan-au-elba-zefiro-taupe-1.webp", "Quần âu Elba vải Zefiro màu taupe hai ly, mặt trước"),
                ("images/products/quan-au-elba-zefiro-taupe-2.webp", "Cận cạp và hai ly quần Elba Zefiro màu taupe"),
            ]},
            {"name": "Xanh Petroleum", "hex": "#3d7f8a", "group": "Xanh dương", "images": [
                ("images/products/quan-au-elba-zefiro-petroleum-1.webp", "Quần âu Elba vải Zefiro xanh Petroleum, mặt trước"),
                ("images/products/quan-au-elba-zefiro-petroleum-2.webp", "Cận cạp và ly quần Elba Zefiro xanh Petroleum"),
            ]},
        ],
    },
    {
        "name": "Quần Âu Nam Elba Bằng Len Iride Màu Xanh Thép",
        "slug": "quan-au-elba-iride-xanh-thep",
        "colors": [
            {"name": "Xanh thép", "hex": "#6d7a8a", "group": "Xám", "images": [
                ("images/products/quan-au-elba-iride-xanh-thep-1.webp", "Quần âu Elba len Iride xanh thép hai ly, mặt trước"),
                ("images/products/quan-au-elba-iride-xanh-thep-2.webp", "Cận cạp nối dài có khuy và ly quần Elba xanh thép"),
            ]},
        ],
    },
]

# Phụ kiện: không có kích cỡ (pages/product_details.py → kind "accessory")
# Hai cà vạt lụa xếp ly cùng dòng, mỗi sản phẩm có 2 màu
PRODUCTS["accessories"] = [
    {
        "name": "Cà Vạt Lụa Xếp Ly Màu Xám Chì Và Hồng",
        "slug": "ca-vat-lua-xep-ly-xam-hong",
        "colors": [
            {"name": "Xám chì và hồng", "hex": "#6b6577", "group": "Tím", "images": [
                ("images/products/ca-vat-lua-xep-ly-xam-hong-1.webp", "Cà vạt lụa xếp ly sọc chéo xám chì và hồng"),
                ("images/products/ca-vat-lua-xep-ly-xam-hong-2.webp", "Cận mặt lụa xếp ly xám chì và hồng"),
            ]},
            {"name": "Xanh ngọc và xanh navy", "hex": "#3e6f86", "group": "Xanh dương", "images": [
                ("images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-1.webp", "Cà vạt lụa xếp ly sọc chéo xanh ngọc và xanh navy"),
                ("images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-2.webp", "Cận mặt lụa xếp ly xanh ngọc và xanh navy"),
            ]},
        ],
    },
    {
        "name": "Cà Vạt Lụa Xếp Ly Màu Xanh Ngọc Và Xanh Navy",
        "slug": "ca-vat-lua-xep-ly-xanh-ngoc-navy",
        "colors": [
            {"name": "Xanh ngọc và xanh navy", "hex": "#3e6f86", "group": "Xanh dương", "images": [
                ("images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-1.webp", "Cà vạt lụa xếp ly sọc chéo xanh ngọc và xanh navy"),
                ("images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-2.webp", "Cận mặt lụa xếp ly xanh ngọc và xanh navy"),
            ]},
            {"name": "Xám chì và hồng", "hex": "#6b6577", "group": "Tím", "images": [
                ("images/products/ca-vat-lua-xep-ly-xam-hong-1.webp", "Cà vạt lụa xếp ly sọc chéo xám chì và hồng"),
                ("images/products/ca-vat-lua-xep-ly-xam-hong-2.webp", "Cận mặt lụa xếp ly xám chì và hồng"),
            ]},
        ],
    },
    # Ba cà vạt Tricot cùng dòng (nâu, navy, xanh thép), mỗi sản phẩm có 3 màu
    {
        "name": "Cà Vạt Lụa Dệt Kim Tricot Màu Nâu",
        "slug": "ca-vat-tricot-nau",
        "colors": [
            {"name": "Nâu", "hex": "#3a2a20", "group": "Nâu", "images": [
                ("images/products/ca-vat-tricot-nau-1.webp", "Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn"),
                ("images/products/ca-vat-tricot-nau-2.webp", "Cận mặt dệt kim Tricot màu nâu"),
            ]},
            {"name": "Xanh navy", "hex": "#1a1f2e", "group": "Xanh dương", "images": [
                ("images/products/ca-vat-tricot-navy-1.webp", "Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn"),
                ("images/products/ca-vat-tricot-navy-2.webp", "Cận mặt dệt kim Tricot màu xanh navy"),
            ]},
            {"name": "Xanh thép", "hex": "#4b5f78", "group": "Xanh dương", "images": [
                ("images/products/ca-vat-tricot-xanh-thep-1.webp", "Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn"),
                ("images/products/ca-vat-tricot-xanh-thep-2.webp", "Cận mặt dệt kim Tricot màu xanh thép"),
            ]},
        ],
    },
    {
        "name": "Cà Vạt Lụa Dệt Kim Tricot Màu Xanh Navy",
        "slug": "ca-vat-tricot-navy",
        "colors": [
            {"name": "Xanh navy", "hex": "#1a1f2e", "group": "Xanh dương", "images": [
                ("images/products/ca-vat-tricot-navy-1.webp", "Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn"),
                ("images/products/ca-vat-tricot-navy-2.webp", "Cận mặt dệt kim Tricot màu xanh navy"),
            ]},
            {"name": "Nâu", "hex": "#3a2a20", "group": "Nâu", "images": [
                ("images/products/ca-vat-tricot-nau-1.webp", "Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn"),
                ("images/products/ca-vat-tricot-nau-2.webp", "Cận mặt dệt kim Tricot màu nâu"),
            ]},
            {"name": "Xanh thép", "hex": "#4b5f78", "group": "Xanh dương", "images": [
                ("images/products/ca-vat-tricot-xanh-thep-1.webp", "Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn"),
                ("images/products/ca-vat-tricot-xanh-thep-2.webp", "Cận mặt dệt kim Tricot màu xanh thép"),
            ]},
        ],
    },
    {
        "name": "Cà Vạt Lụa Dệt Kim Tricot Màu Xanh Thép (Steel Blue)",
        "slug": "ca-vat-tricot-xanh-thep",
        "colors": [
            {"name": "Xanh thép", "hex": "#4b5f78", "group": "Xanh dương", "images": [
                ("images/products/ca-vat-tricot-xanh-thep-1.webp", "Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn"),
                ("images/products/ca-vat-tricot-xanh-thep-2.webp", "Cận mặt dệt kim Tricot màu xanh thép"),
            ]},
            {"name": "Nâu", "hex": "#3a2a20", "group": "Nâu", "images": [
                ("images/products/ca-vat-tricot-nau-1.webp", "Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn"),
                ("images/products/ca-vat-tricot-nau-2.webp", "Cận mặt dệt kim Tricot màu nâu"),
            ]},
            {"name": "Xanh navy", "hex": "#1a1f2e", "group": "Xanh dương", "images": [
                ("images/products/ca-vat-tricot-navy-1.webp", "Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn"),
                ("images/products/ca-vat-tricot-navy-2.webp", "Cận mặt dệt kim Tricot màu xanh navy"),
            ]},
        ],
    },
    # Hai khăn cài túi dệt kim cùng dòng, mỗi sản phẩm có 2 màu
    {
        "name": "Khăn Cài Túi Áo Vest Nam Màu Nâu Xám Dệt Kim",
        "slug": "khan-cai-tui-det-kim-nau-xam",
        "colors": [
            {"name": "Nâu và xám", "hex": "#4a3a30", "group": "Nâu", "images": [
                ("images/products/khan-cai-tui-det-kim-nau-xam-1.webp", "Khăn cài túi dệt kim màu nâu viền xám"),
                ("images/products/khan-cai-tui-det-kim-nau-xam-2.webp", "Cận chất liệu dệt kim nâu và xám"),
            ]},
            {"name": "Xanh navy và xám", "hex": "#262d3d", "group": "Xanh dương", "images": [
                ("images/products/khan-cai-tui-det-kim-navy-xam-1.webp", "Khăn cài túi dệt kim xanh navy viền xám"),
                ("images/products/khan-cai-tui-det-kim-navy-xam-2.webp", "Cận chất liệu dệt kim xanh navy và xám"),
            ]},
        ],
    },
    {
        "name": "Khăn Cài Túi Áo Vest Nam Dệt Kim Màu Xanh Navy Và Xám",
        "slug": "khan-cai-tui-det-kim-navy-xam",
        "colors": [
            {"name": "Xanh navy và xám", "hex": "#262d3d", "group": "Xanh dương", "images": [
                ("images/products/khan-cai-tui-det-kim-navy-xam-1.webp", "Khăn cài túi dệt kim xanh navy viền xám"),
                ("images/products/khan-cai-tui-det-kim-navy-xam-2.webp", "Cận chất liệu dệt kim xanh navy và xám"),
            ]},
            {"name": "Nâu và xám", "hex": "#4a3a30", "group": "Nâu", "images": [
                ("images/products/khan-cai-tui-det-kim-nau-xam-1.webp", "Khăn cài túi dệt kim màu nâu viền xám"),
                ("images/products/khan-cai-tui-det-kim-nau-xam-2.webp", "Cận chất liệu dệt kim nâu và xám"),
            ]},
        ],
    },
    # Hai thắt lưng da bê vân hạt cùng dòng, mỗi sản phẩm có 2 màu
    {
        "name": "Thắt Lưng Nam Da Bê Vân Hạt Màu Nâu",
        "slug": "that-lung-da-be-van-hat-nau",
        "colors": [
            {"name": "Nâu", "hex": "#3b2620", "group": "Nâu", "images": [
                ("images/products/that-lung-da-be-van-hat-nau-1.webp", "Thắt lưng da bê vân hạt màu nâu, khóa lục giác"),
                ("images/products/that-lung-da-be-van-hat-nau-2.webp", "Người mẫu đeo thắt lưng da nâu với quần âu xám"),
            ]},
            {"name": "Đen", "hex": "#141414", "group": "Đen", "images": [
                ("images/products/that-lung-da-be-van-hat-den-1.webp", "Thắt lưng da bê vân hạt màu đen, khóa lục giác"),
                ("images/products/that-lung-da-be-van-hat-den-2.webp", "Người mẫu đeo thắt lưng da đen với quần âu xám"),
            ]},
        ],
    },
    {
        "name": "Thắt Lưng Nam Da Bê Vân Hạt Màu Đen",
        "slug": "that-lung-da-be-van-hat-den",
        "colors": [
            {"name": "Đen", "hex": "#141414", "group": "Đen", "images": [
                ("images/products/that-lung-da-be-van-hat-den-1.webp", "Thắt lưng da bê vân hạt màu đen, khóa lục giác"),
                ("images/products/that-lung-da-be-van-hat-den-2.webp", "Người mẫu đeo thắt lưng da đen với quần âu xám"),
            ]},
            {"name": "Nâu", "hex": "#3b2620", "group": "Nâu", "images": [
                ("images/products/that-lung-da-be-van-hat-nau-1.webp", "Thắt lưng da bê vân hạt màu nâu, khóa lục giác"),
                ("images/products/that-lung-da-be-van-hat-nau-2.webp", "Người mẫu đeo thắt lưng da nâu với quần âu xám"),
            ]},
        ],
    },
    # Ba thắt lưng nubuck đục lỗ cùng dòng, mỗi sản phẩm có 3 màu
    {
        "name": "Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Be",
        "slug": "that-lung-nubuck-duc-lo-be",
        "colors": [
            {"name": "Be", "hex": "#c19a6b", "group": "Nâu", "images": [
                ("images/products/that-lung-nubuck-duc-lo-be-1.webp", "Thắt lưng da nubuck đục lỗ màu be, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-be-2.webp", "Đầu dây và khóa thắt lưng nubuck màu be"),
            ]},
            {"name": "Xanh midnight", "hex": "#1c2130", "group": "Xanh dương", "images": [
                ("images/products/that-lung-nubuck-duc-lo-midnight-1.webp", "Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-midnight-2.webp", "Đầu dây và khóa thắt lưng nubuck xanh midnight"),
            ]},
            {"name": "Nâu", "hex": "#4a2e24", "group": "Nâu", "images": [
                ("images/products/that-lung-nubuck-duc-lo-nau-1.webp", "Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-nau-2.webp", "Đầu dây và khóa thắt lưng nubuck màu nâu"),
            ]},
        ],
    },
    {
        "name": "Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Xanh Midnight",
        "slug": "that-lung-nubuck-duc-lo-midnight",
        "colors": [
            {"name": "Xanh midnight", "hex": "#1c2130", "group": "Xanh dương", "images": [
                ("images/products/that-lung-nubuck-duc-lo-midnight-1.webp", "Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-midnight-2.webp", "Đầu dây và khóa thắt lưng nubuck xanh midnight"),
            ]},
            {"name": "Be", "hex": "#c19a6b", "group": "Nâu", "images": [
                ("images/products/that-lung-nubuck-duc-lo-be-1.webp", "Thắt lưng da nubuck đục lỗ màu be, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-be-2.webp", "Đầu dây và khóa thắt lưng nubuck màu be"),
            ]},
            {"name": "Nâu", "hex": "#4a2e24", "group": "Nâu", "images": [
                ("images/products/that-lung-nubuck-duc-lo-nau-1.webp", "Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-nau-2.webp", "Đầu dây và khóa thắt lưng nubuck màu nâu"),
            ]},
        ],
    },
    {
        "name": "Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Nâu",
        "slug": "that-lung-nubuck-duc-lo-nau",
        "colors": [
            {"name": "Nâu", "hex": "#4a2e24", "group": "Nâu", "images": [
                ("images/products/that-lung-nubuck-duc-lo-nau-1.webp", "Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-nau-2.webp", "Đầu dây và khóa thắt lưng nubuck màu nâu"),
            ]},
            {"name": "Be", "hex": "#c19a6b", "group": "Nâu", "images": [
                ("images/products/that-lung-nubuck-duc-lo-be-1.webp", "Thắt lưng da nubuck đục lỗ màu be, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-be-2.webp", "Đầu dây và khóa thắt lưng nubuck màu be"),
            ]},
            {"name": "Xanh midnight", "hex": "#1c2130", "group": "Xanh dương", "images": [
                ("images/products/that-lung-nubuck-duc-lo-midnight-1.webp", "Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc"),
                ("images/products/that-lung-nubuck-duc-lo-midnight-2.webp", "Đầu dây và khóa thắt lưng nubuck xanh midnight"),
            ]},
        ],
    },
    {
        "name": "Kính Mát Nam Gọng Titan Hai Cầu",
        "slug": "kinh-mat-titan-hai-cau-vuong",
        "colors": [
            {"name": "Bạc, tròng đen", "hex": "#c9c9cc", "group": "Xám", "images": [
                ("images/products/kinh-mat-titan-hai-cau-vuong-1.webp", "Kính mát dáng vuông gọng titan bạc hai cầu, tròng đen, nhìn chính diện"),
                ("images/products/kinh-mat-titan-hai-cau-vuong-2.webp", "Kính mát gọng titan bạc nhìn nghiêng"),
            ]},
        ],
    },
    {
        "name": "Kính Mát Nam Gọng Titan Hai Cầu Phối Màu Vàng Và Xám Đậm",
        "slug": "kinh-mat-titan-phi-cong-vang",
        "colors": [
            {"name": "Vàng, tròng xám đậm", "hex": "#d8c58f", "group": "Nâu", "images": [
                ("images/products/kinh-mat-titan-phi-cong-vang-1.webp", "Kính mát dáng phi công gọng titan vàng, tròng xám đậm, nhìn chính diện"),
                ("images/products/kinh-mat-titan-phi-cong-vang-2.webp", "Kính mát phi công gọng titan vàng nhìn nghiêng"),
            ]},
        ],
    },
]

for _cat in ("weddings", "shirts", "vests", "trousers", "accessories"):
    PRODUCTS.setdefault(_cat, [])  # chưa có sản phẩm: trang danh sách hiện "đang cập nhật"

# Danh mục sản phẩm: (url name trang danh sách, tên hiển thị, url name trang chi tiết).
# Header (Suits / Shirts / Weddings) và menu (Vest công sở / Áo sơ mi / Vest cưới…) cùng
# trỏ về url name trang danh sách nên luôn mở cùng một trang.
# Phụ kiện: bộ lọc theo loại sản phẩm (không theo màu). Loại suy ra từ đầu slug.
ACCESSORY_TYPES = [
    ("ca-vat-", "Cà vạt"),
    ("khan-", "Khăn cài túi"),
    ("that-lung-", "Thắt lưng"),
    ("kinh-", "Kính mát"),
]


def accessory_type(slug):
    for prefix, name in ACCESSORY_TYPES:
        if slug.startswith(prefix):
            return name
    return "Khác"


# hero: ảnh ngang đầu trang danh sách; poster: ảnh lớn chiếm 2 ô, chen sau 2 hàng sản phẩm.
# ẢNH TẠM (lấy từ static/images/photography) — thay bằng ảnh chiến dịch khi có.
CATEGORIES = {
    "suits": {"title": "Suit", "detail": "suit_detail",
              "hero": "images/photography/hero-suits.webp",
              "poster": "images/photography/poster-suits.webp"},
    "weddings": {"title": "Vest cưới", "detail": "wedding_detail",
                 "hero": "images/photography/hero-weddings.webp", "hero_pos": "42% top",
                 "poster": "images/photography/poster-weddings.webp"},
    "shirts": {"title": "Áo sơ mi", "detail": "shirt_detail",
               "hero": "images/photography/hero-shirts.webp", "hero_pos": "25% top",
               "poster": "images/photography/poster-shirts.webp", "poster_pos": "center 15%"},
    "vests": {"title": "Áo gile", "detail": "vest_detail",
              "hero": "images/photography/story-wide-pattern.webp",
              "poster": "images/photography/service-group-sand.webp"},
    "trousers": {"title": "Quần âu", "detail": "trouser_detail",
                 "hero": "images/photography/hero-trousers.webp", "hero_pos": "58% top",
                 "poster": "images/photography/poster-trousers.webp", "poster_pos": "center 62%"},
    "accessories": {"title": "Phụ kiện", "detail": "accessory_detail",
                    "hero": "images/photography/hero-accessories.webp", "hero_pos": "64% top",
                    "poster": "images/photography/poster-accessories.webp"},
}

# Nhóm màu trong bộ lọc "Màu sắc" (theo thứ tự hiển thị). Mỗi màu sản phẩm có "group" thuộc danh sách này.
COLOR_GROUPS = ["Đen", "Trắng", "Xanh dương", "Nâu", "Xám", "Tím"]

# ---------------------------------------------------------------- đặt lịch

# Khung giờ nhận khách (sửa theo giờ mở cửa thật của tiệm). Mỗi khung nhận 1 lượt đặt.
BOOKING_SLOTS = ["09:00", "10:00", "11:00", "13:30", "14:30", "15:30", "16:30", "17:30", "18:30"]
BOOKING_SERVICES = [
    ("bespoke", "May đo vest"),
    ("shirt", "May sơ mi"),
    ("wedding", "Vest cưới"),
    ("rental", "Thuê trang phục"),
    ("alteration", "Sửa đồ"),
    ("consult", "Tư vấn chọn vải"),
]
BOOKING_MAX_PEOPLE = 10
BOOKING_DAYS_AHEAD = 60


def get_product(category, slug):
    """Tìm sản phẩm theo danh mục + slug. Không có thì trả None."""
    for p in PRODUCTS.get(category, []):
        if p["slug"] == slug:
            return p
    return None
