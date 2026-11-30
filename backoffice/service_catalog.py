"""
Nội dung và cấu hình form của 3 trang Đặt dịch vụ Online:
May đo cá nhân (gồm phương pháp Bespoke), May đo theo nhóm, Chỉnh sửa & hậu mãi.

Mỗi dịch vụ có:
- phần giới thiệu, ảnh, lợi ích, quy trình, câu hỏi thường gặp;
- cấu hình form: các nhóm trường (sections) và trường riêng của dịch vụ.

Sửa chữ ở đây; bố cục ở templates/services/service_page.html;
trường nhập ở backoffice/public_forms.py.
"""

from pages.media import slot


def _photo(name, alt, placeholder="draft-fitting"):
    """Ảnh thật trong static/images/photography/ (tự dùng ảnh tạm nếu thiếu file)."""
    return slot(name, alt, placeholder, alt)


# Thứ tự hiển thị trên thanh chuyển dịch vụ và trang tổng /services/.
# NCT Tailor có 3 dịch vụ chính; Bespoke là một phương pháp bên trong
# May đo cá nhân. NCT không cho thuê trang phục.
SERVICE_ORDER = [
    "personal-tailoring",
    "group-tailoring",
    "alterations",
]

# Địa chỉ cũ (trước khi gộp dịch vụ) → slug dịch vụ hiện tại.
LEGACY_SLUGS = {
    "bespoke": "personal-tailoring",
    "rental": "personal-tailoring",
}


SERVICES = {
    # ------------------------------------------------------------------ 01 MAY ĐO CÁ NHÂN
    "personal-tailoring": {
        "slug": "personal-tailoring",
        "name_en": "Personal Tailoring",
        "url_name": "personal_tailoring",
        "service_type": "personal",
        "number": "01",
        "short": "May đo cá nhân",
        "title": "May đo cá nhân",
        "kicker": "Personal Tailoring",
        "lead": (
            "Trang phục được may theo số đo, vóc dáng và nhịp sống của riêng bạn — "
            "từ một bộ vest công sở đến bộ Bespoke dựng rập riêng hoàn toàn."
        ),
        "card_text": "May theo số đo riêng, một thợ đồng hành — và Bespoke cho bộ đồ cao cấp nhất.",
        "facts": [
            ("Phương pháp", "May đo tiêu chuẩn hoặc Bespoke"),
            ("Đồng hành", "Một thợ phụ trách xuyên suốt"),
            ("Hồ sơ", "Số đo & rập lưu tại xưởng"),
        ],
        "hero": _photo("service-bespoke-safari", "Áo safari xanh rêu thắt đai may đo, phối quần kem, trên ma-nơ-canh tại NCT Tailor"),
        "hero_position": "center 30%",
        "gallery": [
            _photo("service-bespoke-portrait", "Ảnh đen trắng hai người đàn ông mặc suit tối màu, một người chỉnh cà vạt"),
            _photo("service-personal-fabric", "Khách hàng mặc vest xám chọn vải sọc cùng thợ tư vấn tại NCT Tailor"),
            _photo("service-bespoke-fitting", "Nhân viên NCT chỉnh cổ áo vest trắng cho khách trong buổi thử đồ"),
        ],
        "intro_title": "Một bộ đồ chỉ thuộc về bạn",
        "intro": [
            "NCT Tailor không dùng size may sẵn để thay cho bờ vai của bạn. Thợ đo và ghi lại dáng đứng, độ dốc vai, "
            "thói quen cài khuy, rồi lưu thành hồ sơ riêng — người thợ phụ trách nhớ bạn thích vai mềm hay vai đứng, "
            "quần một ly hay không ly.",
            "Bạn chọn vải, kiểu ve, túi, xẻ tà và lót trong. Mỗi lần đặt may tiếp theo bắt đầu từ những gì đã biết; "
            "khi muốn một bộ đồ hoàn hảo đến từng milimet, hãy chọn Bespoke.",
        ],
        # Hai phương pháp may đo bên trong dịch vụ (khối "Chọn phương pháp" trên trang).
        "methods_title": "Hai phương pháp, một người thợ",
        "methods_intro": "Cả hai đều may theo số đo của bạn. Bespoke là phương pháp cao cấp nhất của NCT Tailor.",
        "methods": [
            {
                "name": "May đo tiêu chuẩn",
                "kicker": "Made-to-measure",
                "text": "Trang phục được cắt may theo số đo của bạn, chỉnh dáng trong buổi thử trước khi hoàn thiện.",
                "points": [
                    "Đo trực tiếp và lưu hồ sơ số đo",
                    "Chọn vải, kiểu ve, túi và khuy",
                    "Thử đồ và chỉnh trước khi nhận",
                ],
                "fit": "Phù hợp vest công sở, sơ mi, quần âu mặc hằng ngày.",
            },
            {
                "name": "Bespoke",
                "kicker": "Phương pháp cao cấp",
                "text": "Thợ cả dựng rập giấy riêng từ đầu cho dáng người của bạn, may lược để thử và chỉnh qua nhiều buổi.",
                "points": [
                    "Rập giấy dựng riêng, lưu tại xưởng",
                    "May lược, thử và chỉnh qua nhiều buổi",
                    "Tùy chỉnh từng chi tiết, kể cả lót trong",
                ],
                "fit": "Dành cho vest cưới, dạ tiệc và bộ đồ bạn muốn giữ lâu năm.",
                "featured": True,
            },
        ],
        "benefits": [
            ("person", "Một thợ phụ trách riêng", "Người hiểu dáng người và gu của bạn qua từng lần may."),
            ("pattern", "Số đo & rập lưu tại xưởng", "Lần may sau bắt đầu từ hồ sơ đã chỉnh, nhanh và chính xác hơn."),
            ("fabric", "Vải chọn tận tay", "So vải dưới ánh sáng tự nhiên, không chọn qua ảnh thu nhỏ."),
            ("needle", "Thử đồ & chỉnh dáng", "Cân áo, dài tay, cổ áo được sửa trước khi bạn nhận đồ."),
        ],
        "steps": [
            ("Gửi yêu cầu", "Điền form bên dưới: loại trang phục, dịp mặc, thời gian cần nhận."),
            ("Tư vấn & đo", "Gặp tại cửa hàng, tại nhà/văn phòng hoặc gọi video; thợ đo và ghi hồ sơ."),
            ("Chọn phương pháp & vải", "May đo tiêu chuẩn hoặc Bespoke, chọn vải và từng chi tiết."),
            ("Cắt may & thử đồ", "Chỉnh độ cân, chiều dài trên người bạn — Bespoke thử qua nhiều buổi may lược."),
            ("Hoàn thiện & bàn giao", "Hoàn thiện đường may, là ủi và bàn giao trang phục."),
        ],
        "faqs": [
            ("Bespoke khác may đo tiêu chuẩn thế nào?",
             "Bespoke dựng rập giấy riêng từ đầu và thử qua nhiều buổi may lược, nên cần nhiều thời gian hơn. "
             "Nếu chưa chắc, hãy chọn “Chưa chắc — cần tư vấn”, thợ sẽ gợi ý sau buổi đo."),
            ("Tôi chưa biết số đo có gửi yêu cầu được không?",
             "Được. Chọn “Chưa có — nhờ NCT đo giúp”, thợ sẽ đo trực tiếp. Số đo gửi online chỉ để tham khảo."),
            ("Bao lâu thì nhận được đồ?",
             "Thời gian được xác nhận sau buổi đo, khi đã chọn phương pháp, vải và biết ngày bạn cần mặc."),
            ("Tư vấn tại nhà áp dụng ở đâu?",
             "Nhân viên sẽ xác nhận khu vực và lịch hẹn khi liên hệ với bạn."),
            ("Gửi yêu cầu online có phải đặt cọc không?",
             "Không. Đây chỉ là yêu cầu tư vấn; báo giá và lịch may được xác nhận khi nhân viên liên hệ."),
        ],
        "form": {
            "title": "Đặt may đo cá nhân",
            "intro": "Cho chúng tôi biết bạn muốn may gì và cho dịp nào. Số đo không bắt buộc.",
            "fields": ["garments", "tailoring_method", "consult_format", "address", "preferred_date"],
            "extra": ["occasion", "fabric", "budget", "style_pref", "preferred_time", "product_name"],
            "measurements": "optional",
            "date_label": "Ngày cần nhận trang phục",
            "date_help": "Nên đặt trước vài tuần; Bespoke cần thêm thời gian cho các buổi thử.",
            "date_required": False,
            "time_label": "Giờ hẹn mong muốn",
            "address_label": "Địa chỉ gặp mặt",
            "address_help": "Chỉ cần khi bạn chọn tư vấn tại nhà hoặc văn phòng.",
            "product_label": "Mẫu tham khảo (nếu có)",
            "product_placeholder": "Ví dụ: Suit navy kẻ ô chìm, hoặc dán link ảnh mẫu",
            "description_placeholder": "Kiểu dáng, màu sắc, chi tiết ve áo, túi, lót, công việc hay các dịp hay mặc vest…",
        },
    },

    # ------------------------------------------------------------------ 02 MAY ĐO THEO NHÓM
    "group-tailoring": {
        "slug": "group-tailoring",
        "name_en": "Group Tailoring",
        "url_name": "group_tailoring",
        "service_type": "corporate",
        "number": "02",
        "short": "May đo theo nhóm",
        "title": "May đo theo nhóm",
        "kicker": "Group Tailoring",
        "lead": (
            "Trang phục đồng bộ cho đội ngũ phù rể, doanh nghiệp hay sự kiện — "
            "mỗi người vẫn được đo và may vừa riêng."
        ),
        "card_text": "Đồng bộ cho phù rể, doanh nghiệp, sự kiện — vừa từng người.",
        "facts": [
            ("Quy mô", "Từ 2 người trở lên"),
            ("Đồng bộ", "Cùng vải, cùng chi tiết"),
            ("Đo đạc", "Tại cửa hàng hoặc tại đơn vị"),
        ],
        "hero": _photo("service-group-tweed", "Bốn người mặc vest tweed tông nâu đồng bộ quanh bàn bản đồ"),
        "hero_position": "40% center",
        "gallery": [
            _photo("service-group-sand", "Ba người mặc suit tối màu và áo cổ lọ đứng trên nền cát trắng"),
            _photo("service-group-plaid-bw", "Ảnh đen trắng ba người mặc vest kẻ ô và cà vạt đen"),
            _photo("service-group-sofa", "Hai người mặc suit xám than bên ghế sofa da đen"),
        ],
        "intro_title": "Đồng bộ mà vẫn vừa vặn từng người",
        "intro": [
            "Dù là đội phù rể năm người hay đồng phục cho cả văn phòng, mỗi thành viên đều được đo riêng. "
            "Vải, màu và chi tiết được giữ thống nhất để cả nhóm đứng cạnh nhau thật chỉn chu.",
            "Cho chúng tôi biết số lượng người, loại trang phục và ngày sự kiện. NCT sẽ đề xuất phương án vải, "
            "lịch đo cho cả nhóm và có thể cử thợ đến đo tại đơn vị của bạn.",
        ],
        "benefits": [
            ("group", "Đo riêng từng người", "Đồng bộ về kiểu dáng nhưng vừa vặn với từng vóc dáng."),
            ("fabric", "Vải & chi tiết thống nhất", "Cùng lô vải, cùng màu chỉ, cùng kiểu khuy."),
            ("calendar", "Lịch trình rõ ràng", "Lịch đo, thử và giao được lên kế hoạch theo ngày sự kiện."),
            ("pin", "Đo tại đơn vị", "Thợ có thể đến văn phòng hoặc địa điểm của bạn."),
        ],
        "steps": [
            ("Gửi yêu cầu nhóm", "Số lượng người, loại trang phục, ngày sự kiện."),
            ("Đề xuất phương án", "NCT gửi gợi ý vải, kiểu dáng và lịch trình."),
            ("Đo từng thành viên", "Tại cửa hàng hoặc tại địa điểm của bạn."),
            ("May & thử đồ", "May đồng bộ, thử và chỉnh cho từng người."),
            ("Bàn giao", "Giao đủ trang phục trước ngày sự kiện."),
        ],
        "faqs": [
            ("Có cần gửi số đo của từng người không?",
             "Không. Mỗi thành viên sẽ được đo trực tiếp để đảm bảo vừa vặn."),
            ("Thành viên ở xa có tham gia được không?",
             "Nhân viên sẽ trao đổi phương án đo phù hợp cho từng trường hợp khi liên hệ với bạn."),
            ("Bao lâu trước sự kiện nên liên hệ?",
             "Càng sớm càng tốt để đủ thời gian đo, thử và chỉnh cho cả nhóm."),
        ],
        "form": {
            "title": "Gửi yêu cầu cho nhóm",
            "intro": "Không cần số đo từng người — chúng tôi sẽ đo trực tiếp từng thành viên.",
            "fields": ["headcount", "preferred_date", "garments"],
            "extra": ["group_type", "organization", "onsite_measure", "address"],
            "measurements": "none",
            "date_label": "Ngày sự kiện",
            "date_help": "Ngày cả nhóm cần mặc trang phục.",
            "date_required": True,
            "address_label": "Địa chỉ đo tại đơn vị",
            "address_help": "Chỉ cần khi bạn muốn thợ đến đo tại địa điểm của bạn.",
            "description_placeholder": "Màu chủ đạo, logo thêu, ngân sách dự kiến, khung thời gian đo phù hợp…",
        },
    },

    # ------------------------------------------------------------------ 03 CHỈNH SỬA & HẬU MÃI
    "alterations": {
        "slug": "alterations",
        "name_en": "Alterations & Aftercare",
        "url_name": "alterations",
        "service_type": "alteration",
        "number": "03",
        "short": "Chỉnh sửa & hậu mãi",
        "title": "Chỉnh sửa & hậu mãi",
        "kicker": "Alterations & Aftercare",
        "lead": (
            "Lên lai, bóp eo, chỉnh vai, thay lót, là hơi phục hồi phom — "
            "để bộ đồ bạn yêu thích vừa vặn và chỉn chu như lúc mới."
        ),
        "card_text": "Chỉnh sửa, bảo dưỡng và chăm sóc trang phục bởi thợ may vest.",
        "facts": [
            ("Nhận sửa", "Vest, quần âu, sơ mi, gile"),
            ("Hậu mãi", "Chỉnh lại & bảo dưỡng đồ may tại NCT"),
            ("Không cần", "Tự đo số đo trước"),
        ],
        "hero": _photo("service-alterations-cuff", "Cận cảnh tay áo vest hai hàng khuy xám than và cổ tay sơ mi trắng"),
        "hero_position": "center 45%",
        "gallery": [
            _photo("service-alterations-pinstripe", "Người đàn ông mặc suit hai hàng khuy sọc navy tựa cột đèn"),
            _photo("category-vests-detail", "Áo gile đen may đo"),
            _photo("category-shirts-detail", "Cận cảnh cổ áo sơ mi navy"),
        ],
        "intro_title": "Vừa vặn là một chi tiết, không phải may mắn",
        "intro": [
            "Một chiếc áo đẹp có thể trở nên lệch dáng sau vài năm hoặc khi vóc người thay đổi. Thợ của NCT Tailor "
            "chỉnh sửa theo đúng cấu trúc đường may vest, giữ nguyên phom và chất vải.",
            "Với đồ may tại NCT, chúng tôi đối chiếu hồ sơ số đo và rập đã lưu để chỉnh lại, thay khuy, thay lót "
            "hay là hơi phục hồi phom. Bạn không cần tự đo — thợ sẽ cho bạn mặc thử và ghim trực tiếp trên người.",
        ],
        "benefits": [
            ("needle", "Thợ may vest chuyên nghiệp", "Sửa theo cấu trúc áo, không làm mất phom."),
            ("pin", "Ghim trực tiếp trên người", "Mặc thử để xác định chính xác phần cần chỉnh."),
            ("pattern", "Hậu mãi theo hồ sơ", "Đồ may tại NCT được chỉnh dựa trên số đo và rập đã lưu."),
            ("hanger", "Nhận cả đồ ngoài NCT", "Sửa cả trang phục không may tại NCT Tailor."),
        ],
        "steps": [
            ("Gửi yêu cầu", "Chọn món đồ và phần cần sửa hoặc bảo dưỡng, hẹn ngày mang đến."),
            ("Mặc thử & ghim", "Thợ kiểm tra trên người và ghim vị trí cần chỉnh."),
            ("Báo giá & hẹn trả", "Bạn nhận báo giá và ngày lấy đồ trước khi thợ bắt đầu."),
            ("Nhận đồ", "Thử lại lần cuối và nhận trang phục đã chỉnh."),
        ],
        "faqs": [
            ("Tôi có cần nhập số đo không?",
             "Không. Sửa đồ cần mặc thử trực tiếp nên bạn không phải nhập số đo."),
            ("Có nhận sửa đồ không may tại NCT không?",
             "Có. Hãy chọn “Không” ở câu hỏi “Đồ được may tại NCT Tailor?” để thợ chuẩn bị trước."),
            ("Hậu mãi cho đồ may tại NCT gồm những gì?",
             "Chỉnh lại khi vóc dáng thay đổi, thay khuy, thay lót, sửa đường may và là hơi phục hồi phom. "
             "Chi phí (nếu có) được báo trước khi thợ bắt đầu."),
            ("Chi phí sửa được báo khi nào?",
             "Sau khi thợ kiểm tra món đồ tại cửa hàng, trước khi bắt đầu chỉnh sửa."),
        ],
        "form": {
            "title": "Đặt lịch chỉnh sửa & hậu mãi",
            "intro": "Cho biết món đồ và phần cần chỉnh. Không cần nhập số đo — thợ sẽ ghim trực tiếp khi bạn mặc thử.",
            "fields": ["alteration_items", "alteration_works", "item_count"],
            "extra": ["bought_at_nct", "preferred_date", "preferred_time"],
            "measurements": "none",
            "date_label": "Ngày mang đồ đến",
            "date_help": "Nhân viên sẽ gọi xác nhận trước khi bạn đến.",
            "date_required": False,
            "time_label": "Giờ dự kiến",
            "description_placeholder": "Ví dụ: quần dài quá 2cm, áo rộng phần eo, muốn thay khuy sừng, là lại bộ vest cưới…",
        },
    },
}


def get_service(slug):
    return SERVICES.get(slug)


def service_nav():
    """Danh sách ngắn cho thanh chuyển dịch vụ."""
    return [
        {
            "slug": SERVICES[s]["slug"],
            "url_name": SERVICES[s]["url_name"],
            "short": SERVICES[s]["short"],
            "number": SERVICES[s]["number"],
            "card_text": SERVICES[s]["card_text"],
            "kicker": SERVICES[s]["kicker"],
            "hero": SERVICES[s]["hero"],
            "hero_position": SERVICES[s].get("hero_position", "center 25%"),
            "name_en": SERVICES[s]["name_en"],
            "title": SERVICES[s]["title"],
            "lead": SERVICES[s]["lead"],
            "facts": SERVICES[s]["facts"],
        }
        for s in SERVICE_ORDER
    ]


# ---------------------------------------------------------------- ảnh cho Lợi ích & Quy trình
# Mỗi lợi ích là một thẻ ảnh (chữ đè lên ảnh); quy trình nằm trên một ảnh lớn.
BENEFIT_PHOTOS = {
    "personal-tailoring": ["service-atelier-seated", "category-suits-detail", "service-atelier-hands", "service-bespoke-plaid"],
    "group-tailoring": ["feedback-14", "category-suits-detail", "feedback-3", "feedback-1"],
    "alterations": ["feedback-16", "service-bespoke-fitting", "category-accessories-detail", "feedback-5"],
}

PROCESS_PHOTOS = {
    "personal-tailoring": ("service-atelier-hands", "center 40%"),
    "group-tailoring": ("feedback-4", "center 35%"),
    "alterations": ("category-trousers-detail", "center"),
}


def _decorative(name):
    """Ảnh nền trang trí: chữ trên ảnh đã nói đủ nội dung nên alt để trống."""
    photo = slot(name, "", "draft-fitting", name)
    photo["alt"] = ""
    return photo


for _slug, _service in SERVICES.items():
    _service["benefit_cards"] = [
        {"icon": icon, "title": title, "text": text, "photo": _decorative(name)}
        for (icon, title, text), name in zip(_service["benefits"], BENEFIT_PHOTOS[_slug])
    ]
    _name, _pos = PROCESS_PHOTOS[_slug]
    _service["process_photo"] = _decorative(_name)
    _service["process_position"] = _pos
