"""
Nội dung và cấu hình form của 5 trang Đặt dịch vụ Online.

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


# Thứ tự hiển thị trên thanh chuyển dịch vụ và trang tổng /service-request/.
SERVICE_ORDER = [
    "bespoke",
    "rental",
    "alterations",
    "personal-tailoring",
    "group-tailoring",
]


SERVICES = {
    # ------------------------------------------------------------------ BESPOKE
    "bespoke": {
        "slug": "bespoke",
        "name_en": "Bespoke Tailoring",
        "url_name": "bespoke",
        "service_type": "bespoke",
        "number": "01",
        "short": "May đo Bespoke",
        "title": "May đo Bespoke",
        "kicker": "Bespoke Tailoring",
        "lead": (
            "Bộ trang phục được dựng từ rập riêng theo vóc dáng của bạn, "
            "chọn vải tận tay và hoàn thiện qua từng buổi thử."
        ),
        "card_text": "Rập riêng, vải chọn tận tay, thử đồ trước khi hoàn thiện.",
        "facts": [
            ("Rập", "Dựng riêng, lưu tại xưởng"),
            ("Vải", "Chọn trực tiếp dưới ánh sáng tự nhiên"),
            ("Thử đồ", "Chỉnh dáng trước khi hoàn thiện"),
        ],
        "hero": _photo("service-bespoke-safari", "Áo safari xanh rêu thắt đai may đo, phối quần kem, trên ma-nơ-canh tại NCT Tailor"),
        "hero_position": "center 30%",
        "gallery": [
            _photo("service-bespoke-portrait", "Ảnh đen trắng hai người đàn ông mặc suit tối màu, một người chỉnh cà vạt"),
            _photo("service-bespoke-plaid", "Khách hàng mặc áo blazer kẻ ô nâu xám may đo tại cửa hàng NCT Tailor"),
            _photo("service-bespoke-fitting", "Nhân viên NCT chỉnh cổ áo vest trắng cho khách trong buổi thử đồ"),
        ],
        "intro_title": "Một bộ đồ chỉ thuộc về bạn",
        "intro": [
            "NCT Tailor không dùng size may sẵn để thay cho bờ vai của bạn. Thợ cả đo và ghi lại dáng đứng, độ dốc vai, "
            "thói quen cài khuy, rồi dựng rập giấy riêng cho bạn.",
            "Bạn chọn vải, kiểu ve, túi, xẻ tà và lót trong. Áo được may lược để thử, chỉnh lại độ cân, chiều dài và cổ áo "
            "trước khi hoàn thiện — để bộ đồ đứng dáng ngay từ lần mặc đầu tiên.",
        ],
        "benefits": [
            ("pattern", "Rập riêng lưu tại xưởng", "Lần may sau bắt đầu từ rập đã chỉnh, nhanh và chính xác hơn."),
            ("fabric", "Vải chọn tận tay", "So vải dưới ánh sáng tự nhiên, không chọn qua ảnh thu nhỏ."),
            ("needle", "Thử đồ & chỉnh dáng", "Cân áo, dài tay, cổ áo được sửa trước khi bạn nhận đồ."),
            ("detail", "Tùy chỉnh từng chi tiết", "Ve áo, túi, khuy, xẻ tà và lót trong theo ý bạn."),
        ],
        "steps": [
            ("Gửi yêu cầu", "Điền form bên dưới: loại trang phục, dịp mặc, thời gian cần nhận."),
            ("Tư vấn & đo", "NCT liên hệ xác nhận, hẹn buổi đo và chọn vải tại cửa hàng."),
            ("Dựng rập & may lược", "Thợ cả dựng rập riêng và may lược để thử dáng."),
            ("Thử đồ", "Chỉnh độ cân, chiều dài và các chi tiết trên người bạn."),
            ("Hoàn thiện & bàn giao", "Hoàn thiện đường may, là ủi và bàn giao trang phục."),
        ],
        "faqs": [
            ("Tôi chưa biết số đo có gửi yêu cầu được không?",
             "Được. Chọn “Chưa có — nhờ NCT đo giúp”, thợ sẽ đo trực tiếp tại cửa hàng."),
            ("Bao lâu thì nhận được đồ?",
             "Thời gian được xác nhận sau buổi đo, khi đã chọn vải và biết ngày bạn cần mặc."),
            ("Gửi yêu cầu online có phải đặt cọc không?",
             "Không. Đây chỉ là yêu cầu tư vấn; báo giá và lịch may được xác nhận khi nhân viên liên hệ."),
        ],
        "form": {
            "title": "Đặt may Bespoke",
            "intro": "Cho chúng tôi biết bạn muốn may gì và cho dịp nào. Số đo không bắt buộc.",
            "sections": [
                {
                    "title": "Trang phục bạn muốn may",
                    "hint": "Chọn một hoặc nhiều món",
                    "fields": ["garments", "occasion", "fabric", "budget", "product_name"],
                },
                {
                    "title": "Thời gian",
                    "hint": "Ngày cần nhận để chúng tôi lên lịch thử đồ phù hợp",
                    "fields": ["preferred_date"],
                },
            ],
            "measurements": "optional",
            "date_label": "Ngày cần nhận trang phục",
            "date_help": "Nên đặt trước tối thiểu vài tuần để có thời gian thử đồ.",
            "date_required": False,
            "product_label": "Mẫu tham khảo (nếu có)",
            "product_placeholder": "Ví dụ: Suit navy kẻ ô chìm, hoặc dán link ảnh mẫu",
            "description_label": "Mong muốn của bạn",
            "description_placeholder": "Kiểu dáng, màu sắc, chi tiết ve áo, túi, lót… hoặc bất kỳ điều gì bạn muốn chia sẻ.",
        },
    },

    # ------------------------------------------------------------------ RENTAL
    "rental": {
        "slug": "rental",
        "name_en": "Suit Rental",
        "url_name": "rental",
        "service_type": "rental",
        "number": "02",
        "short": "Thuê Suit",
        "title": "Thuê Suit & Trang phục",
        "kicker": "Suit Rental",
        "lead": (
            "Một bộ vest được may chỉn chu cho đúng một dịp: tiệc cưới, dạ tiệc, "
            "lễ tốt nghiệp hay buổi chụp hình."
        ),
        "card_text": "Vest may sẵn chất lượng cao, chỉnh vừa trước ngày sự kiện.",
        "facts": [
            ("Phù hợp", "Tiệc cưới, dạ tiệc, sự kiện"),
            ("Chọn size", "Theo chiều cao & cân nặng"),
            ("Chỉnh vừa", "Thử và chỉnh nhẹ tại cửa hàng"),
        ],
        "hero": _photo("service-rental-shawl-tuxedo", "Áo dinner jacket ve sam xanh xám, sơ mi xếp ly và nơ đen tại cửa hàng"),
        "hero_position": "center 35%",
        "gallery": [
            _photo("feedback-2", "Khách hàng mặc tuxedo đen thắt nơ trong buổi chụp hình"),
            _photo("feedback-12", "Áo dinner jacket trắng và giày da đặt cạnh ghế gỗ"),
            _photo("service-rental-couple", "Chú rể mặc suit hai hàng khuy màu cam đất đi cạnh cô dâu váy trắng"),
        ],
        "intro_title": "Lịch lãm cho một ngày quan trọng",
        "intro": [
            "Không phải dịp nào cũng cần may một bộ đồ mới. Dịch vụ thuê của NCT Tailor gồm các mẫu vest, tuxedo "
            "và trang phục dạ tiệc được may từ vải tốt, giữ phom chuẩn sau mỗi lần cho thuê.",
            "Gửi chiều cao, cân nặng và ngày sự kiện — nhân viên sẽ chuẩn bị sẵn các size phù hợp để bạn thử, "
            "và chỉnh nhẹ lai quần, tay áo khi cần.",
        ],
        "benefits": [
            ("hanger", "Mẫu được chọn lọc", "Vest công sở, vest cưới, tuxedo và áo gile phối sẵn."),
            ("ruler", "Size gợi ý trước", "Từ chiều cao và cân nặng, chúng tôi chuẩn bị size phù hợp."),
            ("needle", "Chỉnh nhẹ cho vừa", "Lai quần và tay áo được điều chỉnh trước ngày nhận."),
            ("spark", "Giặt hấp chuyên nghiệp", "Mỗi bộ được làm sạch và là phẳng trước khi giao."),
        ],
        "steps": [
            ("Chọn mẫu & gửi thông số", "Chọn mẫu bạn thích, nhập chiều cao, cân nặng và ngày cần thuê."),
            ("Xác nhận size", "NCT liên hệ gợi ý size và giữ mẫu cho ngày của bạn."),
            ("Thử đồ tại cửa hàng", "Thử và chỉnh nhẹ lai quần, tay áo nếu cần."),
            ("Nhận & hoàn trả", "Nhận đồ trước sự kiện và hoàn trả theo lịch đã hẹn."),
        ],
        "faqs": [
            ("Tôi có cần biết size áo của mình không?",
             "Không bắt buộc. Chiều cao và cân nặng là đủ để chúng tôi chuẩn bị size thử."),
            ("Có thể giữ mẫu trước bao lâu?",
             "Nhân viên sẽ xác nhận tình trạng mẫu và thời gian giữ khi liên hệ với bạn."),
            ("Điều khoản thuê như thế nào?",
             "Giá thuê, đặt cọc và điều khoản được xác nhận trực tiếp trước khi bạn nhận đồ."),
        ],
        "form": {
            "title": "Đặt thuê trang phục",
            "intro": "Chọn mẫu và ngày cần thuê. Chiều cao, cân nặng giúp chúng tôi chuẩn bị đúng size.",
            "sections": [
                {
                    "title": "Mẫu & dịp sử dụng",
                    "hint": "Chưa chọn được mẫu? Hãy chọn “Cần tư vấn”",
                    "fields": ["product_name", "rental_event", "quantity"],
                },
                {
                    "title": "Thời gian thuê",
                    "hint": "Ngày nhận đồ và ngày dự kiến hoàn trả",
                    "fields": ["preferred_date", "return_date"],
                },
            ],
            "measurements": "rental",
            "date_label": "Ngày nhận đồ",
            "date_help": "Thường là 1–2 ngày trước sự kiện.",
            "date_required": True,
            "description_label": "Ghi chú thêm",
            "description_placeholder": "Màu sắc mong muốn, phụ kiện cần thuê kèm (nơ, cà vạt, gile…), dáng người…",
        },
    },

    # ------------------------------------------------------------------ ALTERATIONS
    "alterations": {
        "slug": "alterations",
        "name_en": "Alterations",
        "url_name": "alterations",
        "service_type": "alteration",
        "number": "03",
        "short": "Sửa đồ",
        "title": "Sửa & chỉnh trang phục",
        "kicker": "Alterations",
        "lead": (
            "Lên lai, bóp eo, chỉnh vai, thay lót — để bộ đồ bạn yêu thích "
            "vừa vặn trở lại như lúc mới."
        ),
        "card_text": "Chỉnh lai, eo, tay áo và thay lót bởi thợ may vest.",
        "facts": [
            ("Nhận sửa", "Vest, quần âu, sơ mi, gile"),
            ("Cách làm", "Mặc thử & ghim trực tiếp"),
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
            "Bạn không cần tự đo. Chỉ cần cho biết món đồ và phần cần sửa — khi mang đến cửa hàng, thợ sẽ cho bạn "
            "mặc thử và ghim trực tiếp trên người.",
        ],
        "benefits": [
            ("needle", "Thợ may vest chuyên nghiệp", "Sửa theo cấu trúc áo, không làm mất phom."),
            ("pin", "Ghim trực tiếp trên người", "Mặc thử để xác định chính xác phần cần chỉnh."),
            ("fabric", "Giữ chất vải nguyên bản", "Chỉ dùng chỉ, lót, khuy phù hợp với vải gốc."),
            ("hanger", "Nhận cả đồ ngoài NCT", "Sửa cả trang phục không may tại NCT Tailor."),
        ],
        "steps": [
            ("Gửi yêu cầu", "Chọn món đồ và phần cần sửa, hẹn ngày mang đến."),
            ("Mặc thử & ghim", "Thợ kiểm tra trên người và ghim vị trí cần chỉnh."),
            ("Báo giá & hẹn trả", "Bạn nhận báo giá và ngày lấy đồ trước khi thợ bắt đầu."),
            ("Nhận đồ", "Thử lại lần cuối và nhận trang phục đã chỉnh."),
        ],
        "faqs": [
            ("Tôi có cần nhập số đo không?",
             "Không. Sửa đồ cần mặc thử trực tiếp nên bạn không phải nhập số đo."),
            ("Có nhận sửa đồ không may tại NCT không?",
             "Có. Hãy chọn “Không” ở câu hỏi “Đồ may tại NCT Tailor?” để thợ chuẩn bị trước."),
            ("Chi phí sửa được báo khi nào?",
             "Sau khi thợ kiểm tra món đồ tại cửa hàng, trước khi bắt đầu chỉnh sửa."),
        ],
        "form": {
            "title": "Đặt lịch sửa đồ",
            "intro": "Cho biết món đồ và phần cần chỉnh. Không cần nhập số đo — thợ sẽ ghim trực tiếp khi bạn mặc thử.",
            "sections": [
                {
                    "title": "Trang phục cần sửa",
                    "hint": "Có thể chọn nhiều món",
                    "fields": ["alteration_items", "item_count", "bought_at_nct"],
                },
                {
                    "title": "Hạng mục chỉnh sửa",
                    "hint": "Chọn những phần bạn muốn chỉnh",
                    "fields": ["alteration_works"],
                },
                {
                    "title": "Ngày mang đồ đến",
                    "hint": "Thời gian bạn tiện ghé cửa hàng",
                    "fields": ["preferred_date", "preferred_time"],
                },
            ],
            "measurements": "none",
            "date_label": "Ngày mang đồ đến",
            "date_help": "Nhân viên sẽ gọi xác nhận trước khi bạn đến.",
            "date_required": False,
            "time_label": "Giờ dự kiến",
            "description_label": "Mô tả chi tiết",
            "description_placeholder": "Ví dụ: quần dài quá 2cm, áo rộng phần eo, muốn thay khuy sừng…",
        },
    },

    # ------------------------------------------------------------------ PERSONAL
    "personal-tailoring": {
        "slug": "personal-tailoring",
        "name_en": "Personal Tailoring",
        "url_name": "personal_tailoring",
        "service_type": "personal",
        "number": "04",
        "short": "Personal Tailoring",
        "title": "Personal Tailoring",
        "kicker": "Tư vấn may đo cá nhân",
        "lead": (
            "Một người thợ hiểu số đo, gu ăn mặc và lịch trình của bạn — "
            "đồng hành xây dựng tủ đồ theo thời gian."
        ),
        "card_text": "Tư vấn phong cách, chọn vải và xây dựng tủ đồ riêng.",
        "facts": [
            ("Hình thức", "Tại cửa hàng, tại nhà hoặc gọi video"),
            ("Đồng hành", "Một thợ phụ trách xuyên suốt"),
            ("Hồ sơ", "Số đo & sở thích lưu tại xưởng"),
        ],
        "hero": _photo("service-personal-fabric", "Khách hàng mặc vest xám chọn vải sọc cùng thợ tư vấn tại NCT Tailor"),
        "hero_position": "center 30%",
        "gallery": [
            _photo("feedback-11", "Khách hàng mặc vest ba mảnh navy trong cửa hàng NCT Tailor"),
            _photo("feedback-13", "Khách hàng mặc suit tối màu trong cửa hàng NCT Tailor"),
            _photo("feedback-3", "Khách hàng mặc vest xám ngồi tại sảnh"),
        ],
        "intro_title": "Tủ đồ được may cho nhịp sống của bạn",
        "intro": [
            "Personal Tailoring dành cho những ai muốn một người thợ quen — người nhớ bạn thích vai mềm hay vai đứng, "
            "quần một ly hay không ly, và biết lịch công tác, sự kiện sắp tới của bạn.",
            "Chúng tôi lưu hồ sơ số đo, rập và ghi chú phong cách. Mỗi lần đặt may tiếp theo đều bắt đầu từ những gì "
            "đã biết, tiết kiệm thời gian mà vẫn chuẩn xác.",
        ],
        "benefits": [
            ("person", "Một thợ phụ trách riêng", "Người hiểu dáng người và gu của bạn qua từng lần may."),
            ("pattern", "Hồ sơ số đo & rập lưu trữ", "Đặt may lần sau không cần đo lại từ đầu."),
            ("compass", "Tư vấn phong cách", "Gợi ý kiểu dáng, màu sắc, chất liệu phù hợp công việc."),
            ("calendar", "Linh hoạt lịch hẹn", "Gặp tại cửa hàng, tại nhà/văn phòng hoặc gọi video."),
        ],
        "steps": [
            ("Gửi yêu cầu", "Chọn nội dung cần tư vấn và hình thức gặp mặt."),
            ("Buổi tư vấn", "Trao đổi về công việc, phong cách và tủ đồ hiện có."),
            ("Đề xuất tủ đồ", "Thợ đề xuất các món nên may, vải và thứ tự ưu tiên."),
            ("May & đồng hành", "May từng món, lưu hồ sơ và nhắc lịch thử đồ."),
        ],
        "faqs": [
            ("Tư vấn tại nhà áp dụng ở đâu?",
             "Nhân viên sẽ xác nhận khu vực và lịch hẹn khi liên hệ với bạn."),
            ("Tôi có phải may ngay sau buổi tư vấn không?",
             "Không. Buổi tư vấn giúp bạn có kế hoạch rõ ràng; bạn quyết định thời điểm may."),
            ("Số đo tôi gửi có được dùng luôn không?",
             "Số đo online là tham khảo; thợ sẽ kiểm tra lại trước khi dựng rập."),
        ],
        "form": {
            "title": "Đặt lịch tư vấn cá nhân",
            "intro": "Chọn nội dung bạn cần và hình thức gặp mặt thuận tiện nhất.",
            "sections": [
                {
                    "title": "Nội dung tư vấn",
                    "hint": "Có thể chọn nhiều nội dung",
                    "fields": ["consult_focus", "style_pref", "budget"],
                },
                {
                    "title": "Hình thức & thời gian",
                    "hint": "Thời gian mong muốn để chúng tôi sắp xếp thợ phụ trách",
                    "fields": ["consult_format", "address", "preferred_date", "preferred_time"],
                },
            ],
            "measurements": "optional",
            "date_label": "Ngày tư vấn mong muốn",
            "date_help": "Ngày giờ chỉ để tham khảo, nhân viên sẽ gọi xác nhận.",
            "date_required": False,
            "time_label": "Giờ mong muốn",
            "address_label": "Địa chỉ gặp mặt",
            "address_help": "Chỉ cần khi bạn chọn tư vấn tại nhà hoặc văn phòng.",
            "description_label": "Chia sẻ thêm về bạn",
            "description_placeholder": "Công việc, các dịp hay mặc vest, món đồ yêu thích hoặc điều bạn chưa hài lòng…",
        },
    },

    # ------------------------------------------------------------------ GROUP
    "group-tailoring": {
        "slug": "group-tailoring",
        "name_en": "Group Tailoring",
        "url_name": "group_tailoring",
        "service_type": "corporate",
        "number": "05",
        "short": "Group Tailoring",
        "title": "Group Tailoring",
        "kicker": "May đồng phục & sự kiện",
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
            ("Nhóm có thể kết hợp may và thuê không?",
             "Có. Chọn “Kết hợp may & thuê” và ghi chú, chúng tôi sẽ tư vấn phương án."),
            ("Bao lâu trước sự kiện nên liên hệ?",
             "Càng sớm càng tốt để đủ thời gian đo, thử và chỉnh cho cả nhóm."),
        ],
        "form": {
            "title": "Gửi yêu cầu cho nhóm",
            "intro": "Không cần số đo từng người — chúng tôi sẽ đo trực tiếp từng thành viên.",
            "sections": [
                {
                    "title": "Thông tin nhóm",
                    "hint": "Giúp chúng tôi chuẩn bị phương án phù hợp",
                    "fields": ["organization", "group_type", "headcount"],
                },
                {
                    "title": "Trang phục",
                    "hint": "Loại trang phục và hình thức",
                    "fields": ["garments", "group_mode"],
                },
                {
                    "title": "Thời gian & địa điểm đo",
                    "hint": "Ngày sự kiện để chúng tôi lên lịch trình",
                    "fields": ["preferred_date", "onsite_measure", "address"],
                },
            ],
            "measurements": "none",
            "date_label": "Ngày sự kiện",
            "date_help": "Ngày cả nhóm cần mặc trang phục.",
            "date_required": True,
            "address_label": "Địa chỉ đo tại đơn vị",
            "address_help": "Chỉ cần khi bạn muốn thợ đến đo tại địa điểm của bạn.",
            "description_label": "Yêu cầu thêm",
            "description_placeholder": "Màu chủ đạo, logo thêu, ngân sách dự kiến, khung thời gian đo phù hợp…",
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
    "bespoke": ["feedback-16", "category-suits-detail", "feedback-9", "collection-heritage-brown"],
    "rental": ["feedback-13", "feedback-7", "service-alterations-cuff", "category-shirts-detail"],
    "alterations": ["feedback-16", "service-bespoke-fitting", "category-accessories-detail", "feedback-5"],
    "personal-tailoring": ["service-atelier-seated", "service-atelier-hands", "service-bespoke-plaid", "feedback-7"],
    "group-tailoring": ["feedback-14", "category-suits-detail", "feedback-3", "feedback-1"],
}

PROCESS_PHOTOS = {
    "bespoke": ("service-atelier-hands", "center 40%"),
    "rental": ("feedback-8", "center 30%"),
    "alterations": ("category-trousers-detail", "center"),
    "personal-tailoring": ("feedback-6", "center 40%"),
    "group-tailoring": ("feedback-4", "center 35%"),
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
