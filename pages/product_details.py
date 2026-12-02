"""
Phần trình bày trang chi tiết sản phẩm: bảng size, hướng dẫn đo, hướng dẫn bảo quản,
cách hiển thị mô tả. Dữ liệu từng sản phẩm (mã, giá, tồn kho, mô tả, kiểu size)
nằm trong database: Admin → Sản phẩm & CMS.

Mô tả viết dạng văn bản nhiều dòng, quy ước:
  - Dòng bắt đầu bằng "* "          → gạch đầu dòng.
  - Dòng kết thúc bằng ":" hoặc là tiêu đề ngắn (trong HEADINGS) → tiêu đề nhóm.
  - "Nhãn: nội dung" (Chất liệu:, Xuất xứ:, Mã sản phẩm:) → dòng có nhãn in đậm.
  - Dòng còn lại                     → đoạn văn.
Chỉ ~3 dòng đầu hiển thị sẵn; phần còn lại mở bằng "Xem thêm".

GIÁ trống → trang hiện "Giá liên hệ". TỒN KHO trống → "Vui lòng liên hệ để kiểm tra".
"""

SUIT_SIZES = ["44", "46", "48", "50", "52", "54", "56", "58"]

# ---------------------------------------------------------------- bảng kích cỡ suit
# Size NCT = size châu Âu/Ý (44–58) = một nửa vòng ngực cơ thể tính bằng cm.
# UK/US: vòng ngực theo inch = size EU − 10 (50 → 40). Chữ: 46 S, 48 M, 50 L…
# Số đo CƠ THỂ (không phải số đo áo), đã làm tròn — thợ sẽ đo lại khi may.
LETTER = {"44": "XS", "46": "S", "48": "M", "50": "L", "52": "XL", "54": "XXL", "56": "3XL", "58": "4XL"}

SIZE_SYSTEMS = [
    # (mã, tên hiển thị, số size theo hệ đó — từ size EU/NCT)
    ("VN", "VIỆT NAM", lambda eu: eu),
    ("EU", "ITALY / EU", lambda eu: eu),
    ("UK", "UK", lambda eu: str(int(eu) - 10)),
    ("US", "USA", lambda eu: f"{int(eu) - 10}R"),
]

# Quốc gia đang chọn trên website → hệ size mặc định trong bảng
COUNTRY_TO_SYSTEM = {"VN": "VN", "GB": "UK", "US": "US"}


def _cm_in(cm):
    return f"{cm:g} cm - {cm / 2.54:.1f}\""


def size_chart(sizes=SUIT_SIZES):
    """Mỗi size: vai, dài tay, ngực, eo, hông (cm - inch)."""
    rows = []
    for eu in sizes:
        n = int(eu)
        chest = n * 2
        rows.append({
            "size": eu,
            "labels": {code: label(eu) for code, _, label in SIZE_SYSTEMS},
            "values": [
                _cm_in(round(43 + (n - 44) * 0.6, 1)),   # vai
                _cm_in(round(62 + (n - 44) * 0.5, 1)),   # dài tay
                _cm_in(chest),                             # ngực
                _cm_in(chest - 14),                        # eo
                _cm_in(chest + 2),                         # hông
            ],
        })
    return rows


SIZE_COLUMNS = ["Vai", "Dài tay", "Ngực", "Eo", "Hông"]

# ---------------------------------------------------------------- bảng kích cỡ áo sơ mi
# Size sơ mi = vòng cổ (cm). UK/US: vòng cổ theo inch. Số đo CƠ THỂ, đã làm tròn.
SHIRT_SIZES = ["38", "39", "40", "41", "42", "43", "44"]
SHIRT_INCH = {"38": "15", "39": "15½", "40": "15¾", "41": "16", "42": "16½", "43": "17", "44": "17½"}
SHIRT_SYSTEMS = [
    ("VN", "VIỆT NAM", lambda c: c),
    ("EU", "ITALY / EU", lambda c: c),
    ("UK", "UK", lambda c: SHIRT_INCH[c]),
    ("US", "USA", lambda c: SHIRT_INCH[c]),
]
SHIRT_COLUMNS = ["Cổ", "Ngực", "Eo", "Dài tay"]


def shirt_chart(sizes=SHIRT_SIZES):
    rows = []
    for c in sizes:
        k = int(c) - 38
        rows.append({
            "size": c,
            "labels": {code: label(c) for code, _, label in SHIRT_SYSTEMS},
            "values": [_cm_in(int(c)), _cm_in(92 + k * 4), _cm_in(80 + k * 4), _cm_in(round(62 + k * 0.5, 1))],
        })
    return rows


SHIRT_STEPS = [
    ("Cổ", "Vòng thước dây quanh chân cổ, ngay dưới yết hầu, chừa khoảng một ngón tay giữa thước và cổ để áo không bị chật khi cài khuy."),
    ("Ngực", "Vòng thước dây qua lưng, luồn dưới cánh tay và quanh vùng ngực rộng nhất, giữ thước nằm ngang."),
    ("Eo", "Vòng thước dây quanh vòng eo tự nhiên, tại vùng eo nhỏ nhất."),
    ("Chiều dài tay áo", "Giữ tay thẳng ở một bên cơ thể, đo từ điểm nối giữa vai và cánh tay đến cổ tay."),
]

# ---------------------------------------------------------------- bảng kích cỡ quần âu
# Size quần = size châu Âu/Ý (44–58), cùng hệ với suit. UK/US: vòng eo theo inch.
TROUSER_SYSTEMS = [
    ("VN", "VIỆT NAM", lambda eu: eu),
    ("EU", "ITALY / EU", lambda eu: eu),
    ("UK", "UK", lambda eu: str(int(eu) - 16)),
    ("US", "USA", lambda eu: str(int(eu) - 16)),
]
TROUSER_COLUMNS = ["Eo", "Hông"]


def trouser_chart(sizes=SUIT_SIZES):
    rows = []
    for eu in sizes:
        n = int(eu)
        rows.append({
            "size": eu,
            "labels": {code: label(eu) for code, _, label in TROUSER_SYSTEMS},
            "values": [_cm_in(n * 2 - 14), _cm_in(n * 2 + 3)],   # 44 → 74 cm / 91 cm
        })
    return rows


TROUSER_STEPS = [
    ("Eo", "Vòng thước dây quanh vòng eo tự nhiên của bạn, tại vùng eo nhỏ nhất. Nên đặt thước sát cơ thể nhưng không nên quá chặt."),
    ("Hông", "Vòng thước dây quanh vùng hông đầy đặn nhất của bạn."),
]

SHIRT_CARE = {
    "intro": "Để áo sơ mi luôn phẳng, trắng sáng và bền màu, quý khách vui lòng lưu ý các hướng dẫn bảo quản sau:",
    "items": [
        "Giặt tay hoặc giặt máy ở chế độ nhẹ, nước tối đa 30°C.",
        "Cài hết khuy và lộn trái áo trước khi giặt.",
        "Không sử dụng chất tẩy trắng.",
        "Không sấy bằng máy; phơi bằng móc nơi thoáng mát, tránh ánh nắng trực tiếp.",
        "Ủi ở nhiệt độ trung bình (tối đa 150°C) khi áo còn hơi ẩm.",
        "Giặt riêng áo màu đen với áo màu sáng.",
    ],
}

MEASURE_STEPS = [
    ("Chiều rộng vai", "Kéo thước dây thẳng để đo khoảng cách giữa hai điểm đầu của hai bên vai, trên xương bả vai một chút."),
    ("Ngực", "Vòng thước dây qua lưng, luồn dưới cánh tay và quanh vùng xương ức rộng nhất của bạn, lưu ý giữ thước nằm ngang. Nên giữ thước ôm sát cơ thể nhưng không quá chặt."),
    ("Eo", "Vòng thước dây quanh vòng eo tự nhiên của bạn, tại vùng eo nhỏ nhất. Nên đặt thước sát cơ thể nhưng không nên quá chặt."),
    ("Hông", "Vòng thước dây quanh vùng hông đầy đặn nhất của bạn."),
    ("Chiều dài tay áo", "Giữ tay thẳng ở một bên cơ thể, đo khoảng cách từ điểm nối giữa vai và cánh tay xuống mu bàn tay, ở gốc ngón tay cái."),
]

# Dòng cuối bảng size (CHÍNH SÁCH: tiệm xác nhận lại trước khi công bố)
SIZE_GUIDE_NOTE = "Chúng tôi cho phép trả sản phẩm miễn phí và thu hồi sản phẩm trên toàn thế giới."

HEADINGS = {"Áo Jacket", "Áo blazer", "Quần", "Chất liệu & Xuất xứ", "Thông tin sản phẩm"}

CARE_GUIDE = {
    "intro": "Để duy trì phom dáng, chất liệu và độ bền của bộ suit, quý khách vui lòng lưu ý các hướng dẫn bảo quản sau:",
    "items": [
        "Không giặt bằng nước.",
        "Không sử dụng chất tẩy trắng.",
        "Không sấy bằng máy.",
        "Ủi ở nhiệt độ tối đa 110°C.",
        "Ưu tiên giặt khô chuyên dụng, nhẹ nhàng với dung môi Hydrocarbon.",
        "Lộn trái trang phục trước khi giặt khô để hạn chế ảnh hưởng đến bề mặt vải.",
        "Sử dụng túi bảo vệ chuyên dụng khi gửi giặt khô.",
        "Khi ủi, nên ủi mặt trái trang phục và đặt một lớp vải mỏng giữa bàn ủi và vải suit để hạn chế bóng hoặc hư hại bề mặt.",
        "Sau khi sử dụng, treo suit bằng móc chuyên dụng có phần vai rộng phù hợp, bảo quản nơi thoáng khí, tránh ẩm và ánh nắng trực tiếp.",
    ],
}

def parse_description(text):
    """Văn bản mô tả → danh sách khối {"type": "p"|"label"|"heading"|"list", ...}."""
    blocks = []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("* "):
            item = line[2:].strip()
            if blocks and blocks[-1]["type"] == "list":
                blocks[-1]["items"].append(item)
            else:
                blocks.append({"type": "list", "items": [item]})
        elif line.endswith(":") or line in HEADINGS:
            blocks.append({"type": "heading", "text": line.rstrip(":")})
        elif ":" in line and len(line.split(":", 1)[0]) <= 20:
            label, value = line.split(":", 1)
            blocks.append({"type": "label", "label": label.strip(), "text": value.strip()})
        else:
            blocks.append({"type": "p", "text": line})
    return blocks


def format_price(value):
    if value is None:
        return None
    return f"{int(value):,}".replace(",", ".") + " ₫"


SILK_CARE = {
    "intro": "Lụa là chất liệu mỏng và nhạy cảm; để áo giữ được độ bóng và mềm, quý khách vui lòng lưu ý:",
    "items": [
        "Ưu tiên giặt khô chuyên dụng.",
        "Không giặt máy, không vắt xoắn.",
        "Không sử dụng chất tẩy trắng.",
        "Không sấy bằng máy; phơi bằng móc trong bóng râm.",
        "Ủi mặt trái ở nhiệt độ thấp (tối đa 110°C), đặt một lớp vải mỏng giữa bàn ủi và áo.",
        "Tránh tiếp xúc trực tiếp với nước hoa và chất khử mùi.",
    ],
}


TIE_CARE = {
    "intro": "Để cà vạt lụa giữ được nếp ly và độ bóng, quý khách vui lòng lưu ý:",
    "items": [
        "Chỉ giặt khô chuyên dụng; không giặt nước.",
        "Không sử dụng chất tẩy trắng.",
        "Tháo nút thắt sau mỗi lần sử dụng, treo hoặc cuộn tròn nhẹ để giữ nếp ly.",
        "Không ủi trực tiếp lên phần xếp ly.",
        "Bảo quản nơi khô ráo, tránh ánh nắng trực tiếp.",
    ],
}


POCKET_CARE = {
    "intro": "Để khăn cài túi dệt kim giữ được độ mềm và màu sắc, quý khách vui lòng lưu ý:",
    "items": [
        "Chỉ giặt khô chuyên dụng; không giặt nước.",
        "Không sử dụng chất tẩy trắng.",
        "Không vắt xoắn; gấp nhẹ khi cất giữ.",
        "Ủi hơi nước ở nhiệt độ thấp, không ép trực tiếp lên mặt dệt.",
        "Bảo quản nơi khô ráo, tránh ánh nắng trực tiếp.",
    ],
}


LEATHER_CARE = {
    "intro": "Để thắt lưng da giữ được độ mềm và màu sắc, quý khách vui lòng lưu ý:",
    "items": [
        "Lau bằng khăn mềm, khô; không giặt nước.",
        "Tránh để da tiếp xúc lâu với nước, mồ hôi và nhiệt độ cao.",
        "Dưỡng da định kỳ bằng kem dưỡng chuyên dụng không màu.",
        "Cất giữ ở dạng cuộn tròn hoặc treo thẳng, tránh gập gãy.",
        "Bảo quản nơi khô ráo, thoáng khí, tránh ánh nắng trực tiếp.",
    ],
}


GLASSES_CARE = {
    "intro": "Để kính mát luôn bền đẹp, quý khách vui lòng lưu ý:",
    "items": [
        "Lau bằng khăn ẩm và xà phòng dịu nhẹ. Không sử dụng dung môi.",
        "Dùng khăn chuyên dụng mềm để lau tròng kính, tránh làm trầy xước.",
        "Cất kính trong hộp khi không sử dụng.",
        "Không để kính ở nơi nhiệt độ cao, ví dụ trong xe hơi dưới trời nắng.",
    ],
}


CARE = {
    "suit": CARE_GUIDE,
    "shirt": SHIRT_CARE,
    "silk": SILK_CARE,
    "tie": TIE_CARE,
    "pocket": POCKET_CARE,
    "leather": LEATHER_CARE,
    "glasses": GLASSES_CARE,
}


def get_details(product):
    """Thông tin trang chi tiết của một catalog.Product (mã, giá, size, tồn kho, mô tả, bảng size)."""
    price = int(product.price) if product.price else None
    stock = product.stock_data
    common = {
        "code": product.code,
        "price": format_price(price),
        "price_vnd": price,
        "description": parse_description(product.description),
        "care": CARE.get(product.care_key, CARE_GUIDE),
    }
    if product.size_type == "one_size":   # phụ kiện: một kích cỡ, không có bảng size
        return {
            **common,
            "one_size": True,
            "sizes": [],
            "stock_rows": None,
            "stock_total": stock if isinstance(stock, int) else None,
            "size_guide": None,
        }
    shirt = product.size_type == "shirt"
    trousers = product.size_type == "trousers"
    sizes = product.sizes
    return {
        **common,
        "one_size": False,
        "sizes": sizes,
        "stock_rows": (
            [{"size": sz, "qty": stock.get(sz, 0)} for sz in sizes] if isinstance(stock, dict) else None
        ),
        "size_guide": {
            "systems": [(code, name) for code, name, _ in
                        (SHIRT_SYSTEMS if shirt else TROUSER_SYSTEMS if trousers else SIZE_SYSTEMS)],
            "columns": SHIRT_COLUMNS if shirt else TROUSER_COLUMNS if trousers else SIZE_COLUMNS,
            "rows": (shirt_chart(sizes) if shirt
                     else trouser_chart(sizes) if trousers
                     else size_chart(sizes)),
            "steps": SHIRT_STEPS if shirt else TROUSER_STEPS if trousers else MEASURE_STEPS,
            "default": "40" if shirt else "50",
            # hình minh họa vị trí đo: suit 5 điểm, quần 2 điểm (eo, hông); sơ mi chưa có hình
            "figure": (None if shirt else "images/size-guide-trousers.webp" if trousers
                       else "images/size-guide-figure.webp"),
            "figure_alt": ("Hình người với 2 vị trí đo: 1 eo, 2 hông" if trousers
                           else "Hình người với 5 vị trí đo: 1 vai, 2 ngực, 3 eo, 4 hông, 5 dài tay"),
            "numbered": True,
            "scroll": not trousers,              # quần chỉ 2 cột → không cần thanh trượt ngang
            "note": SIZE_GUIDE_NOTE,
        },
    }
