"""
Thông tin chi tiết từng sản phẩm (trang chi tiết): mã, giá, kích cỡ, tồn kho, mô tả.

Mô tả viết dạng văn bản nhiều dòng, quy ước:
  - Dòng bắt đầu bằng "* "          → gạch đầu dòng.
  - Dòng kết thúc bằng ":" hoặc là tiêu đề ngắn (trong HEADINGS) → tiêu đề nhóm.
  - "Nhãn: nội dung" (Chất liệu:, Xuất xứ:, Mã sản phẩm:) → dòng có nhãn in đậm.
  - Dòng còn lại                     → đoạn văn.
Chỉ ~3 dòng đầu hiển thị sẵn; phần còn lại mở bằng "Xem thêm".

GIÁ: chưa có → để None, trang hiện "Giá liên hệ". Điền số nguyên VND, ví dụ 59500000.
TỒN KHO: CHƯA CÓ SỐ THẬT → để None, trang hiện "Vui lòng liên hệ để kiểm tra".
         Điền số theo từng size, ví dụ {"48": 2, "50": 1}.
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

# ---------------------------------------------------------------- giá & tồn kho
# GIÁ TẠM ĐỊNH (VND) theo chất liệu — tiệm điều chỉnh lại. Giá đổi tiền tệ: static/js/product.js.
# TỒN KHO TẠM ĐỊNH: tổng mỗi sản phẩm luôn ≤ 5 bộ.
PRICING = {
    "suit-brunico-navy-xuong-ca-150":     (15_900_000, {"48": 1, "50": 2, "52": 1}),
    "suit-brunico-navy-soc-doc-210":      (19_900_000, {"48": 1, "50": 2, "52": 1}),
    "suit-brunico-den-160":               (14_900_000, {"46": 1, "48": 1, "50": 2, "52": 1}),
    "blazer-virgilio-trang-barathea":     (16_900_000, {"48": 1, "50": 2, "52": 1}),
    "suit-brunico-navy-glen-plaid":       (14_500_000, {"48": 1, "50": 2, "52": 1}),
    "blazer-virgilio-bordeaux-nhung":     (13_900_000, {"48": 1, "50": 1, "52": 1}),
    "tuxedo-den-barathea-ve-sam":         (18_500_000, {"48": 1, "50": 2, "52": 1}),
    "tuxedo-policleto-den":               (17_500_000, {"46": 1, "48": 1, "50": 2, "52": 1}),
    "tuxedo-policleto-midnight":          (17_500_000, {"48": 1, "50": 2, "52": 1}),
    "suit-ba-manh-brunico-navy-windowpane": (16_500_000, {"48": 1, "50": 1, "52": 1}),
    "suit-lipari-nau-hai-hang-khuy":      (15_900_000, {"48": 1, "50": 2, "52": 1}),
    "suit-lipari-navy-twill":             (15_500_000, {"48": 1, "50": 1, "52": 1}),
    "suit-brunico-navy-windowpane-210":   (19_900_000, {"48": 1, "50": 1, "52": 1}),
    "so-mi-evening-trang-french-cuff":    (3_900_000, {"39": 1, "40": 2, "41": 1, "42": 1}),
    "so-mi-evening-den-french-cuff":      (3_900_000, {"39": 1, "40": 1, "41": 2}),
    "so-mi-evening-lua-nau-dam":          (6_900_000, {"39": 1, "40": 1, "41": 1}),
    "so-mi-evening-twill-nau-dam":        (4_200_000, {"40": 2, "41": 1, "42": 1}),
    "so-mi-formal-xanh-da-troi-french-cuff": (3_900_000, {"39": 1, "40": 2, "41": 1, "42": 1}),
    "so-mi-formal-trang":                 (3_600_000, {"39": 1, "40": 2, "41": 1, "42": 1}),
    "so-mi-xanh-navy":                    (3_900_000, {"39": 1, "40": 1, "41": 2}),
    "so-mi-chambray-hong-nhat":           (4_200_000, {"39": 1, "40": 2, "41": 1}),
    "so-mi-formal-navy-slim-fit":         (4_200_000, {"39": 1, "40": 1, "41": 1, "42": 1}),
    "so-mi-fil-a-fil-xanh-nhat":          (4_500_000, {"40": 2, "41": 1, "42": 1}),
    "quan-au-tigullio-taupe":             (4_900_000, {"48": 1, "50": 2, "52": 1}),
    "quan-au-tigullio-navy":              (4_900_000, {"48": 1, "50": 1, "52": 2}),
    "quan-au-elba-trang-nga":             (5_900_000, {"48": 1, "50": 1, "52": 1}),
    "quan-au-tigullio-sharkskin-taupe":   (5_200_000, {"48": 1, "50": 2, "52": 1}),
    "quan-au-tigullio-gabardine-taupe":   (4_900_000, {"46": 1, "48": 1, "50": 1, "52": 1}),
    "quan-au-tigullio-zefiro-royal-blue": (7_900_000, {"48": 1, "50": 1, "52": 1}),
    "quan-au-tigullio-tim-dam":           (4_900_000, {"48": 1, "50": 2, "52": 1}),
    "quan-au-elba-zefiro-petroleum":      (8_200_000, {"48": 1, "50": 1, "52": 1}),
    "quan-au-elba-zefiro-taupe":          (8_200_000, {"48": 1, "50": 2, "52": 1}),
    "quan-au-elba-iride-xanh-thep":       (6_900_000, {"48": 1, "50": 1, "52": 1}),
    # phụ kiện: số lượng còn (không theo size)
    "ca-vat-lua-xep-ly-xam-hong":         (2_900_000, 4),
    "ca-vat-lua-xep-ly-xanh-ngoc-navy":   (2_900_000, 3),
    "ca-vat-tricot-nau":                  (2_600_000, 3),
    "ca-vat-tricot-navy":                 (2_600_000, 4),
    "ca-vat-tricot-xanh-thep":            (2_600_000, 2),
    "khan-cai-tui-det-kim-nau-xam":       (1_900_000, 3),
    "khan-cai-tui-det-kim-navy-xam":      (1_900_000, 3),
    "that-lung-da-be-van-hat-nau":        (3_500_000, 3),
    "that-lung-da-be-van-hat-den":        (3_500_000, 4),
    "that-lung-nubuck-duc-lo-be":         (3_200_000, 3),
    "that-lung-nubuck-duc-lo-midnight":   (3_200_000, 3),
    "that-lung-nubuck-duc-lo-nau":        (3_200_000, 2),
    "kinh-mat-titan-hai-cau-vuong":       (9_800_000, 2),
    "kinh-mat-titan-phi-cong-vang":       (9_800_000, 2),
    "suit-do-ruou-xuong-ca":              (12_900_000, {"48": 1, "50": 2, "52": 1}),
    "suit-nau-hai-hang-khuy":             (11_900_000, {"48": 1, "50": 1, "52": 1}),
    "suit-navy-ke-o-chim":                (12_500_000, {"46": 1, "48": 2, "50": 1, "52": 1}),
    "suit-plume-be-hai-hang-khuy":        (11_500_000, {"50": 1, "52": 1}),
    "suit-plume-nau-dam-len-lua":         (13_900_000, {"48": 1, "50": 1}),
    "suit-brunico-xam-sharkskin":         (14_500_000, {"48": 1, "50": 2, "54": 1}),
    "suit-brunico-xam-than-xuong-ca":     (10_900_000, {"46": 1, "48": 1, "50": 1, "52": 1, "54": 1}),
    "suit-brunico-essential-xanh-midnight": (9_900_000, {"48": 2, "50": 2, "52": 1}),
    "suit-brunico-xam-ke-o-cua-so":       (13_500_000, {"50": 1, "52": 1}),
    "suit-brunico-navy-ke-caro":          (14_900_000, {"48": 1, "50": 1, "56": 1}),
}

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

_BRUNICO_JACKET = """Áo blazer:
* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động.
* Lót toàn bộ thân áo.
* Ve chữ K (Notch lapels).
* Hai đường xẻ phía sau.
* Một túi ngực.
* Hai túi nắp.
* Hai túi trong dạng viền.
* Một túi trong có cài khuy.
* Đường khâu thủ công tại ve áo, túi và viền lớp lót.
* Chiều dài áo: 76 cm.
* Chiều rộng vai: 46,4 cm."""

_BRUNICO_TROUSERS = """Quần:
* Hai túi bên dạng xéo.
* Hai túi sau có cài khuy.
* Đai luồn thắt lưng.
* Vòng eo: 44 cm.
* Vòng đùi: 34,5 cm."""

DETAILS = {
    # ---- Vest cưới
    "blazer-virgilio-trang-barathea": {
        "code": "REQV0MP6A0M9000",
        "description": """Áo blazer Virgilio màu trắng được chế tác từ vải len Barathea Super 160's, nổi bật với ve áo nhọn (peak lapel), túi áo và nút áo bằng lụa tương phản. Thiết kế được lót hoàn toàn bên trong, thể hiện những chi tiết đặc trưng của dòng blazer dành cho trang phục dạ tiệc. Sự kết hợp giữa nét thanh lịch cổ điển và những chi tiết hiện đại tạo nên phong cách tinh tế cho mẫu áo.
Được đặt tên theo nhà thơ La Mã cổ đại, mẫu blazer Virgilio đánh dấu kỷ niệm 75 năm thành lập Maison, tôn vinh tay nghề chế tác và giá trị thẩm mỹ vượt thời gian.
Thông tin sản phẩm
* Mã sản phẩm: REQV0MP6A0M9000
* Mã tham chiếu: 814337781
* Ve áo nhọn (Peak lapels)
* Ve áo, túi áo và nút áo bằng lụa tương phản
* 1 túi ngực
* 2 túi ngoài viền bằng lụa (jet silk pockets)
* 2 túi dọc bên trong
* 2 đường xẻ phía sau
* Lót toàn bộ bên trong
* Chiều dài áo: 76 cm
* Khoảng cách giữa hai điểm vai: 46,4 cm, đo trên size 50
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },

    "suit-brunico-navy-glen-plaid": {
        "code": "RA000MOEA514100",
        "description": """Bộ suit Brunico màu xanh navy họa tiết Glen Plaid bằng len, với phom dáng regular fit. Áo khoác được lót toàn bộ bên trong, thiết kế ve áo notch lapel và hai đường xẻ phía sau. Quần có thiết kế mặt trước phẳng, kết hợp phom ống thẳng. Sự kết hợp giữa kỹ thuật may đo cổ điển và họa tiết Glen Plaid tinh tế tạo nên vẻ thanh lịch, chỉn chu cho trang phục formal.
Mã sản phẩm: RA000MOEA514100
Mã tham chiếu: 814295515
Áo khoác (Jacket)
* Phom Brioni Iconic
* Ve áo notch lapel (ve chữ V)
* 1 túi ngực
* 2 túi ngoài có nắp
* Lót toàn bộ bên trong
* 2 đường xẻ phía sau
* Chiều dài áo: 76 cm
* Khoảng cách giữa hai điểm vai: 46,4 cm, đo trên size 50
Quần (Trousers)
* Đai luồn thắt lưng
* Ly quần mở (Opened pinces)
* Vòng eo: 44 cm
* Vòng đùi: 34,5 cm
* Rộng ống: 20 cm, đo trên size 50
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },
    "blazer-virgilio-bordeaux-nhung": {
        "code": "RGGB1COA0256100",
        "description": """Áo blazer Virgilio màu đỏ Bordeaux bằng nhung cotton. Thiết kế blazer một hàng khuy với ve áo nhọn (peak lapels), 1 túi ngực, 2 túi ngoài dạng viền và 2 túi bên trong, trong đó 1 túi có khóa cài nút. Hai đường xẻ phía sau tạo sự thoải mái khi vận động. Các nút bọc vải tinh tế ở thân áo và cổ tay, cùng đường chỉ may trang trí trên viền lớp lót, ve áo và cổ tay, hoàn thiện vẻ thanh lịch và sang trọng của thiết kế. Mẫu blazer lý tưởng khi kết hợp cùng áo sơ mi và nơ cổ (bow tie) trong những dịp trang trọng.
Mã sản phẩm: RGGB1COA0256100
Mã tham chiếu: 813588463
Thông tin sản phẩm
* Dòng Virgilio Base
* Blazer một hàng khuy (Single-breasted)
* Ve áo nhọn (Peak lapels)
* Nút bọc vải ở thân trước và cổ tay
* 1 túi ngực
* 2 túi ngoài dạng viền (jet pockets)
* 2 túi bên trong, trong đó 1 túi có khóa cài nút
* 2 đường xẻ phía sau
* Đường chỉ may trang trí trên viền lớp lót, ve áo và cổ tay
* Chiều dài áo: 76 cm
* Ngang vai: 46,4 cm
* Nửa vòng eo: 50,5 cm, đo trên size 50
Chất liệu: 100% cotton
Xuất xứ: Việt Nam""",
    },
    "tuxedo-den-barathea-ve-sam": {
        "code": "RT051SP6A0M0000",
        "description": """Bộ tuxedo màu đen bằng len Barathea Super 160's, là biểu tượng của phong cách trang phục dạ tiệc thanh lịch và tinh tế. Áo blazer nổi bật với thiết kế ve cổ sam (shawl lapel) bằng lụa, kết hợp cùng các nút bọc vải đồng điệu ở thân trước và cổ tay. Thiết kế hoàn thiện với 1 túi ngực và 2 túi ngoài dạng viền. Quần có thiết kế mặt trước phẳng, gồm 2 túi bên và 2 túi sau dạng viền có nút cài, kết hợp dải satin chạy dọc hai bên ống quần, tôn lên nét trang trọng đặc trưng của tuxedo. Mang tinh thần vượt thời gian của phong cách Black Tie, bộ trang phục thể hiện những chuẩn mực tinh hoa trong nghệ thuật may đo trang phục dạ tiệc của Brioni.
Mã sản phẩm: RT051SP6A0M0000
Mã tham chiếu: 810289485
Áo blazer (Blazer)
* Ve cổ sam bằng lụa (Shawl lapels)
* Thiết kế một hàng khuy (Single-breasted)
* 1 túi ngực
* 2 túi ngoài dạng viền (Jet pockets)
* Nút bọc vải ở thân trước và cổ tay
Quần (Trousers)
* Thiết kế mặt trước phẳng (Flat front)
* Dải satin chạy dọc hai bên ống quần (Satin band)
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },
    "tuxedo-policleto-den": {
        "code": "RT030LP6A0M0000",
        "description": """Bộ tuxedo Policleto màu đen bằng len Super 160's, thuộc bộ sưu tập Brioni Essential Wardrobe, mang phong cách trang phục dạ tiệc cổ điển và thanh lịch. Áo khoác thiết kế một hàng hai khuy, nổi bật với ve áo nhọn (peak lapel) phủ satin sang trọng. Quần đi kèm có phom dáng regular fit, được thiết kế với dải satin chạy dọc hai bên ống quần và lớp lót bên trong phần cạp, mang lại sự thoải mái khi mặc. Sự kết hợp giữa kỹ thuật may đo truyền thống và chất liệu len cao cấp tạo nên vẻ ngoài chỉn chu, phù hợp với những dịp trang trọng.
Mã sản phẩm: RT030LP6A0M0000
Mã tham chiếu: 807718800
Thông tin sản phẩm
* Phom dáng Regular fit
* Áo khoác một hàng hai khuy (Single-breasted, two-button)
* Ve áo nhọn phủ satin (Satin peak lapels)
* Quần có dải satin chạy dọc hai bên ống
* Lót toàn bộ bên trong
* Phần cạp quần có lớp lót tăng sự thoải mái
* Chiều dài áo: 76 cm, đo trên size 50
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },

    "tuxedo-policleto-midnight": {
        "code": "RT030LO5E0K0000",
        "description": """Bộ tuxedo Policleto màu xanh midnight blue bằng len Super 160's, thuộc bộ sưu tập Brioni Essential Wardrobe, mang phong cách trang phục dạ tiệc cổ điển và thanh lịch. Áo khoác thiết kế một hàng hai khuy, nổi bật với ve áo nhọn phủ satin sang trọng. Quần đi kèm có phom dáng regular fit, được thiết kế với dải satin chạy dọc hai bên ống quần và lớp lót bên trong phần cạp, mang lại sự thoải mái khi mặc. Sắc xanh midnight blue trầm sâu kết hợp cùng những chi tiết satin tinh tế tạo nên vẻ lịch lãm, sang trọng cho những dịp trang trọng.
Mã sản phẩm: RT030LO5E0K0000
Mã tham chiếu: 810254824
Thông tin sản phẩm
* Phom dáng Regular fit
* Áo khoác một hàng hai khuy (Single-breasted, two-button)
* Ve áo nhọn phủ satin (Satin peak lapels)
* Quần có dải satin chạy dọc hai bên ống
* Lót toàn bộ bên trong
* Phần cạp quần có lớp lót tăng sự thoải mái
* Chiều dài áo: 76 cm, đo trên size 50
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },
    # Chưa có mô tả/mã từ cửa hàng: mô tả ngắn dựa trên ảnh, cần thay khi có thông tin chính thức
    "suit-ba-manh-brunico-navy-windowpane": {
        "description": """Bộ suit ba mảnh Brunico màu xanh navy họa tiết Windowpane, gồm áo khoác, áo gile và quần cùng chất vải. Họa tiết kẻ ô Windowpane chìm trên nền navy sẫm mang lại vẻ lịch lãm, chỉn chu cho tiệc cưới và những dịp trang trọng.
Áo khoác (Jacket)
* Ve áo notch lapel (ve chữ V)
* Một hàng hai khuy
* 1 túi ngực
* 2 túi ngoài có nắp
Áo gile (Waistcoat)
* Cổ chữ V, cài khuy
Quần (Trousers)
* Đai luồn thắt lưng
* 2 túi sau viền có nút cài
Xuất xứ: Việt Nam""",
    },

    "suit-lipari-nau-hai-hang-khuy": {
        "code": "RA010RODA092500",
        "description": """Bộ suit Lipari màu nâu bằng len Super 160's, thiết kế hai hàng khuy với họa tiết Glen Plaid đồng tông tinh tế. Sở hữu gam màu nâu trầm mang sắc thái thanh lịch, bộ suit được lót hoàn toàn bên trong, kết hợp phom dáng regular fit cùng cấu trúc vòng nách được điều chỉnh nhằm tăng sự thoải mái và linh hoạt khi vận động.
Áo khoác nổi bật với thiết kế hai hàng khuy, ve áo nhọn (peak lapel), hai túi đắp phía trước, một túi ngực và hai đường xẻ bên hông. Quần đi kèm có hai túi xéo hai bên, hai túi sau có nút cài và đai luồn thắt lưng. Sự kết hợp giữa kỹ thuật may đo cổ điển và những đường nét hiện đại tạo nên tổng thể vượt thời gian nhưng vẫn mang tinh thần đương đại.
Mã sản phẩm: RA010RODA092500
Mã tham chiếu: 813950262
Áo khoác (Jacket)
* Thiết kế hai hàng khuy (Double-breasted)
* Phom dáng Regular fit với cấu trúc vòng nách được điều chỉnh tăng sự thoải mái
* 2 túi đắp phía trước (Patch pockets)
* Ve áo nhọn (Peak lapels)
* 1 túi ngực
* 2 đường xẻ bên hông
* Lót toàn bộ bên trong
* Khoảng cách giữa hai điểm vai: 46,4 cm
* Chiều dài tay áo: 65 cm
* Chiều dài áo: 76 cm, đo trên size 50
Quần (Trousers)
* Đai luồn thắt lưng
* 2 túi bên hông
* 2 túi sau có nút cài
* Rộng ống: 20 cm
* Vòng đùi: 34,5 cm
* Vòng eo: 44 cm, đo trên size 50
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },
    "suit-lipari-navy-twill": {
        "code": "RA010LP5AMJ0000",
        "description": """Bộ suit Lipari màu xanh navy bằng len dệt Twill, thiết kế hai hàng khuy. Bộ suit được lót hoàn toàn bên trong, sở hữu phom dáng regular fit mang lại vẻ ngoài chỉn chu và thoải mái. Áo khoác nổi bật với ve áo nhọn (peak lapel), cấu trúc vòng nách được điều chỉnh nhằm tăng sự linh hoạt khi vận động và hai đường xẻ phía sau. Quần đi kèm được hoàn thiện với đai luồn thắt lưng và các túi xéo hai bên. Sự kết hợp giữa kỹ thuật may đo cổ điển và chất liệu len dệt Twill tạo nên phong cách thanh lịch, phù hợp với nhiều dịp trang trọng.
Mã sản phẩm: RA010LP5AMJ0000
Mã tham chiếu: 814159496
Áo khoác (Blazer)
* Phom dáng Regular fit
* Thiết kế hai hàng khuy (Double-breasted)
* Ve áo nhọn (Peak lapels)
* 1 túi ngực
* 2 túi ngoài có nắp (Flap pockets)
* 2 đường xẻ phía sau
* Lót toàn bộ bên trong
Quần (Trousers)
* Phần cạp kéo dài, đóng bằng nút cài (Extended waistband with button closure)
* Đai luồn thắt lưng
* 2 túi bên hông
* 2 túi sau dạng viền có nút cài
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },
    "suit-brunico-navy-windowpane-210": {
        "code": "RA000RODA064100",
        "description": """Suit Brunico xanh navy họa tiết kẻ ô Windowpane bằng len Super 210's. Bộ suit được lót toàn bộ bên trong, sở hữu phom dáng regular fit cùng cấu trúc vòng nách được điều chỉnh để tăng sự thoải mái khi vận động. Áo khoác nổi bật với ve áo chữ K (notch lapel), hai đường xẻ phía sau và hệ thống túi được bố trí tinh tế. Quần đi kèm có hai túi xéo bên hông, hai túi sau đóng bằng nút cài và đai luồn thắt lưng.
Ra mắt từ năm 2010, Brunico đã trở thành một trong những thiết kế suit đặc trưng của Brioni. Với phom dáng cổ điển và kỹ thuật hoàn thiện hoàn toàn bằng tay, Brunico thể hiện rõ nét sự tinh xảo trong nghệ thuật may đo của thương hiệu.
Mã sản phẩm: RA000RODA064100
Mã tham chiếu: 813905846
Áo khoác (Jacket)
* Phom dáng Regular fit, cấu trúc vòng nách được điều chỉnh để tăng sự thoải mái
* Lót toàn bộ bên trong
* Ve áo chữ K (Notch lapels)
* 2 đường xẻ phía sau
* 1 túi ngực
* 2 túi ngoài có nắp (Flap pockets)
* 2 túi trong dạng viền (Internal jet pockets)
* 1 túi trong có nút cài
* Đường khâu thủ công tại ve áo, các túi và mép lớp lót
* Chiều dài áo: 76 cm
* Ngang vai: 46,4 cm
* Chiều dài tay áo: 65 cm
Quần (Trousers)
* 2 túi xéo hai bên
* 2 túi sau có nút cài
* Đai luồn thắt lưng
* Vòng eo: 44 cm
* Vòng đùi: 34,5 cm
* Rộng ống: 20 cm
Các số đo được cung cấp cho sản phẩm size 50.
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },

    # ---- Áo sơ mi
    "so-mi-evening-trang-french-cuff": {
        "kind": "shirt",
        "code": "RCX00LPZ0249000",
        "description": """Áo sơ mi evening Essential màu trắng được may từ vải cotton poplin cao cấp, thiết kế nẹp che khuy phía trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang lại cảm giác mềm mại, thoáng mát và nhẹ nhàng khi mặc.
Thông tin sản phẩm
* Mã sản phẩm: RCX00LPZ0249000
* Mã tham chiếu: 812848221
* Phom dáng: Regular Fit
* Thiết kế: Nẹp áo phía trước che khuy
* Đường may viền: 1 mm
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },
    "so-mi-evening-den-french-cuff": {
        "kind": "shirt",
        "code": "RCX00LPZ0241000",
        "description": """Áo sơ mi evening Essential màu đen được may từ chất liệu cotton poplin cao cấp, thiết kế nẹp che khuy phía trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da.
Thông tin sản phẩm
* Mã sản phẩm: RCX00LPZ0241000
* Mã tham chiếu: 812848237
* Phom dáng: Regular Fit
* Thiết kế: Nẹp áo phía trước che khuy
* Đường may viền: 1 mm
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },

    "so-mi-evening-lua-nau-dam": {
        "kind": "shirt",
        "care": "silk",
        "code": "RCX00LOE41B2500",
        "description": """Áo sơ mi evening màu nâu đậm được chế tác từ chất liệu lụa 100% cao cấp, thiết kế nẹp che khuy phía trước cùng cổ tay French Cuff sử dụng khuy măng sét. Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da.
Thông tin sản phẩm
* Mã sản phẩm: RCX00LOE41B2500
* Mã tham chiếu: 814332411
* Phom dáng: Regular Fit
* Thiết kế: Nẹp áo phía trước che khuy
* Cổ tay: Thiết kế dành cho khuy măng sét
* Chiều cao cổ áo: 3,4 cm
* Độ dài đầu cổ: 7,7 cm
* Độ rộng cổ: 13,2 cm (đo trên size 50)
Chất liệu: 100% Silk (lụa)
Xuất xứ: Việt Nam""",
    },
    "so-mi-evening-twill-nau-dam": {
        "kind": "shirt",
        "code": "RCX00LOD0012500",
        "description": """Áo sơ mi evening màu nâu đậm được may từ chất liệu cotton twill cao cấp, thiết kế nẹp che khuy phía trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng khi mặc.
Thông tin sản phẩm
* Mã sản phẩm: RCX00LOD0012500
* Mã tham chiếu: 813985705
* Phom dáng: Regular Fit
* Thiết kế: Nẹp áo phía trước che khuy, khuy xà cừ ẩn
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },
    "so-mi-formal-xanh-da-troi-french-cuff": {
        "kind": "shirt",
        "code": "RCL8JYPZ0244900",
        "description": """Áo sơ mi formal Essential màu xanh da trời được may từ chất liệu cotton poplin cao cấp, thiết kế cổ nhọn (Point Collar) kết hợp cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.
Thông tin sản phẩm
* Mã sản phẩm: RCL8JYPZ0244900
* Mã tham chiếu: 809066728
* Phom dáng: Regular Fit
* Kiểu cổ: Cổ nhọn (Point Collar)
* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)
* Đường may viền: 3 mm
* Chiều cao cổ áo: 4 cm
* Độ dài đầu cổ: 8 cm
* Độ rộng cổ: 12,5 cm (đo trên size 50)
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },

    "so-mi-formal-trang": {
        "kind": "shirt",
        "code": "RCL8JSPZ0249000",
        "description": """Áo sơ mi formal Essential màu trắng được may từ chất liệu cotton poplin cao cấp, thiết kế cổ nhọn (Point Collar) kết hợp cổ tay bo tròn (Rounded Cuffs). Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.
Thông tin sản phẩm
* Mã sản phẩm: RCL8JSPZ0249000
* Mã tham chiếu: 809013906
* Phom dáng: Regular Fit
* Kiểu cổ: Cổ nhọn (Point Collar)
* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)
* Đường may viền: 3 mm
* Chiều cao cổ áo: 4 cm
* Độ dài đầu cổ: 8 cm
* Độ rộng cổ: 12,5 cm (đo trên size 50)
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },
    "so-mi-xanh-navy": {
        "kind": "shirt",
        "code": "RCL8IQPZ0244100",
        "description": """Áo sơ mi formal Essential màu xanh navy được may từ chất liệu cotton poplin cao cấp, thiết kế cổ nhọn (Point Collar) kết hợp cổ tay bo tròn (Rounded Cuffs). Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.
Thông tin sản phẩm
* Mã sản phẩm: RCL8IQPZ0244100
* Mã tham chiếu: 808812281
* Phom dáng: Regular Fit
* Kiểu cổ: Cổ nhọn (Point Collar)
* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)
* Đường may viền: 3 mm
* Chiều cao cổ áo: 4 cm
* Độ dài đầu cổ: 8 cm
* Độ rộng cổ: 12,5 cm (đo trên size 50)
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },
    "so-mi-chambray-hong-nhat": {
        "kind": "shirt",
        "code": "RCH10MPB05C5800",
        "description": """Áo sơ mi formal màu hồng nhạt được may từ chất liệu cotton chambray 100%, thiết kế cổ Spread Collar, cổ tay Mitered Cuffs và hàng khuy xà cừ cao cấp. Thiết kế không có nẹp khuy phía trước, mang đến vẻ ngoài tối giản, thanh lịch và tinh tế. Phom dáng Fitted ôm vừa vặn cơ thể, đặc biệt phù hợp khi kết hợp cùng cà vạt.
Thông tin sản phẩm
* Mã sản phẩm: RCH10MPB05C5800
* Mã tham chiếu: 813293684
* Phom dáng: Fitted
* Kiểu cổ: Cổ Spread Collar
* Kiểu cổ tay: Cổ tay Mitered Cuffs
* Thiết kế: Không có nẹp khuy phía trước
* Chiều cao cổ áo: 3,4 cm
* Độ dài đầu cổ: 8,2 cm
* Độ rộng cổ: 14 cm (đo trên size 50)
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },
    "so-mi-formal-navy-slim-fit": {
        "kind": "shirt",
        "code": "RCH10MPB05C4800",
        "description": """Áo sơ mi formal Essential màu xanh navy được may từ chất liệu cotton 100% cao cấp, sử dụng nguồn bông có chứng nhận đáp ứng các tiêu chuẩn cao hơn về môi trường và trách nhiệm xã hội. Thiết kế cổ Spread Collar, cổ tay Mitered Cuffs cùng hàng khuy xà cừ sang trọng. Không có nẹp khuy phía trước, tạo vẻ ngoài tối giản và tinh tế. Phom dáng Slim Fit thanh lịch, đặc biệt phù hợp khi kết hợp cùng cà vạt.
Thông tin sản phẩm
* Mã sản phẩm: RCH10MPB05C4800
* Mã tham chiếu: 813293689
* Phom dáng: Slim Fit
* Kiểu cổ: Spread Collar
* Kiểu cổ tay: Mitered Cuffs
* Thiết kế: Không có nẹp khuy phía trước
* Đường may viền: 3 mm
* Chiều cao cổ áo: 3,4 cm
* Độ dài đầu cổ: 8,2 cm
* Độ rộng cổ: 14 cm (đo trên size 50)
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },
    "so-mi-fil-a-fil-xanh-nhat": {
        "kind": "shirt",
        "code": "RCB10LOD04P4800",
        "description": """Áo sơ mi formal màu xanh nhạt được may từ chất liệu cotton Fil-à-Fil cao cấp, với kỹ thuật dệt đan xen các sợi chỉ khác màu, tạo nên bề mặt vải có kết cấu tinh tế và chiều sâu màu sắc độc đáo. Mang đậm tinh thần thanh lịch hiện đại của Brioni, thiết kế dễ dàng kết hợp trong nhiều dịp từ ban ngày đến buổi tối, góp phần hoàn thiện phong cách thời trang trang trọng và sang trọng.
Thông tin sản phẩm
* Mã sản phẩm: RCB10LOD04P4800
* Mã tham chiếu: 813905747
* Phom dáng: Regular Fit
* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)
* Khuy áo: Khuy xà cừ (Mother of Pearl)
* Thiết kế: Không có nẹp khuy phía trước
* Chiều cao cổ áo: 3,8 cm
* Độ dài đầu cổ: 8,5 cm
* Độ rộng cổ: 14,8 cm (đo trên size 50)
Chất liệu: 100% Cotton
Xuất xứ: Việt Nam""",
    },

    # ---- Quần âu
    "quan-au-tigullio-taupe": {
        "kind": "trousers",
        "code": "RPC60NOCA619696",
        "description": """Quần âu Tigullio màu taupe được may từ chất liệu len 100% cao cấp, sở hữu phom dáng Regular Fit thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Với kiểu dáng linh hoạt, sản phẩm dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker, tạo nên phong cách lịch lãm và hiện đại.
Thông tin sản phẩm
* Mã sản phẩm: RPC60NOCA619696
* Mã tham chiếu: 814102603
* Phom dáng: Regular Fit
* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài
* Đỉa quần: Có
* Vòng eo: 44 cm
* Rộng ống quần: 20 cm (đo trên size 50)
Chất liệu: 100% Wool (len)
Xuất xứ: Việt Nam""",
    },
    "quan-au-tigullio-navy": {
        "kind": "trousers",
        "code": "RPC60NOCA614100",
        "description": """Quần âu Tigullio màu xanh navy được may từ chất liệu len 100% cao cấp, sở hữu phom dáng Regular Fit thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Với kiểu dáng linh hoạt, sản phẩm dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker, mang đến phong cách lịch lãm và hiện đại.
Thông tin sản phẩm
* Mã sản phẩm: RPC60NOCA614100
* Mã tham chiếu: 814102455
* Phom dáng: Regular Fit
* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài
* Đỉa quần: Có
* Vòng eo: 44 cm
* Rộng ống quần: 20 cm (đo trên size 50)
Chất liệu: 100% Wool (len)
Xuất xứ: Việt Nam""",
    },

    "quan-au-elba-trang-nga": {
        "kind": "trousers",
        "code": "RP3I0LPC0249100",
        "description": """Quần âu Elba màu trắng ngà được kết hợp từ chất liệu 52% Cotton Sea Island và 48% len cao cấp, mang đến sự cân bằng giữa vẻ thanh lịch và cảm giác thoải mái khi mặc. Sở hữu phom dáng Relaxed Fit với thiết kế cạp quần mở rộng, khuy cài, khóa kéo và móc kim loại phía trước. Hai ly quần mở tạo độ rủ tự nhiên, kết hợp cùng hệ thống túi được hoàn thiện tỉ mỉ, phù hợp với nhiều dịp từ trang trọng đến thường ngày.
Sea Island là một trong những loại cotton cao cấp và quý hiếm nhất thế giới, được trồng với số lượng giới hạn tại vùng Caribe. Sợi bông dài đặc trưng giúp tạo nên chất vải bền chắc, mềm mượt như lụa và mang lại cảm giác êm ái trên da.
Thông tin sản phẩm
* Mã sản phẩm: RP3I0LPC0249100
* Mã tham chiếu: 813743308
* Phom dáng: Relaxed Fit
* Cạp quần: Cạp mở rộng, khuy cài và đầu cạp vát
* Khóa quần: Khóa kéo kết hợp móc kim loại phía trước
* Ly quần: Hai ly mở
* Túi trước: Hai túi xéo, chi tiết đường may nổi
* Túi sau: Hai túi viền có khuy cài
* Đỉa quần: Có
* Vòng eo: 45 cm
* Rộng ống quần: 21 cm (đo trên size 50)
Chất liệu: 52% Cotton Sea Island, 48% Wool (len)
Xuất xứ: Việt Nam""",
    },
    "quan-au-tigullio-sharkskin-taupe": {
        "kind": "trousers",
        "code": "RPC60NO4A7R9700",
        "description": """Quần âu Tigullio màu taupe được may từ chất liệu len Super 130's Sharkskin 100% cao cấp, sở hữu bề mặt vải với hiệu ứng dệt đan xen tinh tế, tạo chiều sâu màu sắc và vẻ ngoài sang trọng. Phom dáng Regular Fit mang đến sự thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker để hoàn thiện phong cách lịch lãm, hiện đại.
Thông tin sản phẩm
* Mã sản phẩm: RPC60NO4A7R9700
* Mã tham chiếu: 813742134
* Phom dáng: Regular Fit
* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài
* Đỉa quần: Có
* Vòng eo: 44 cm
* Rộng ống quần: 20 cm (đo trên size 50)
Chất liệu: 100% Wool Super 130's (len cao cấp)
Xuất xứ: Việt Nam""",
    },
    "quan-au-tigullio-gabardine-taupe": {
        "kind": "trousers",
        "code": "RPC60LOEA369500",
        "description": """Quần âu Tigullio màu taupe được may từ chất liệu len Gabardine Mélange 100%, sở hữu bề mặt vải với hiệu ứng pha trộn sắc độ tinh tế. Thiết kế mang phong cách cổ điển với phần cạp quần hơi cao, kết hợp phom dáng Regular Fit tạo cảm giác thoải mái và thanh lịch. Quần được hoàn thiện với hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa quần, phù hợp với phong cách thời trang công sở và trang trọng.
Thông tin sản phẩm
* Mã sản phẩm: RPC60LOEA369500
* Mã tham chiếu: 814328160
* Phom dáng: Regular Fit
* Thiết kế: Cạp quần hơi cao, hai túi bên, hai túi sau dạng túi viền có khuy cài
* Đỉa quần: Có
* Vòng eo: 44 cm
* Rộng ống quần: 20 cm (đo trên size 50)
Chất liệu: 100% Wool (len)
Xuất xứ: Việt Nam""",
    },

    "quan-au-tigullio-zefiro-royal-blue": {
        "kind": "trousers",
        "code": "RPC60MOA4784300",
        "description": """Quần âu Tigullio màu xanh Royal Blue được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, cashmere và lanh, mang đến kết cấu vải nhẹ nhàng cùng bề mặt dệt có độ sần tự nhiên. Thiết kế nổi bật với sự kết hợp giữa vẻ thanh lịch và tính ứng dụng, dễ dàng phối cùng giày Loafer, sneaker hoặc Derby để tạo nên phong cách tinh tế, hiện đại.
Zefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, đại diện cho sự nhẹ nhàng và thanh thoát. Chất vải là sự kết hợp của các sợi tự nhiên cao cấp với những biến đổi kết cấu tinh tế, tạo nên nét đặc trưng riêng. Phiên bản Zefiro Tech được xử lý hoàn thiện đặc biệt nhằm tăng khả năng chống thấm nước và độ bền, đồng thời duy trì vẻ thanh lịch vốn có.
Thông tin sản phẩm
* Mã sản phẩm: RPC60MOA4784300
* Mã tham chiếu: 813306605
* Phom dáng: Regular Fit
* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài
* Đỉa quần: Có
* Vòng eo: 44 cm
* Rộng ống quần: 20 cm (đo trên size 50)
Chất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)
Xuất xứ: Việt Nam""",
    },
    "quan-au-tigullio-tim-dam": {
        "kind": "trousers",
        "code": "RPC60MODA615100",
        "description": """Quần âu Tigullio màu tím đậm được may từ chất liệu len 100%, sở hữu phom dáng Regular Fit cùng thiết kế mặt trước phẳng, không ly, mang đến vẻ ngoài chỉn chu và thanh lịch. Phần cạp quần được thiết kế với đai điều chỉnh hai bên, kết hợp đỉa quần giúp linh hoạt khi mặc. Hai túi bên, một túi phụ có khuy cài và hai túi sau dạng túi viền hoàn thiện tổng thể thiết kế cổ điển, tinh tế.
Thông tin sản phẩm
* Mã sản phẩm: RPC60MODA615100
* Mã tham chiếu: 814328166
* Phom dáng: Regular Fit
* Thiết kế: Mặt trước phẳng, không ly
* Cạp quần: Đai điều chỉnh hai bên
* Túi trước: Hai túi bên và một túi phụ có khuy cài
* Túi sau: Hai túi dạng túi viền
* Đỉa quần: Có
* Vòng eo: 44 cm
* Rộng ống quần: 20 cm (đo trên size 50)
Chất liệu: 100% Wool (len)
Xuất xứ: Việt Nam""",
    },

    "quan-au-elba-zefiro-petroleum": {
        "kind": "trousers",
        "code": "RP3I0LOA4784646",
        "description": """Quần âu Elba màu xanh Petroleum được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, cashmere và lanh, mang đến kết cấu vải nhẹ nhàng với bề mặt dệt sần tự nhiên. Thiết kế phom dáng Tailored Fit với một ly quần, đỉa quần và khuy cài phía trước. Dáng ống suông kết hợp cùng túi sau dạng túi viền có khuy cài, tạo nên vẻ ngoài gọn gàng, thanh lịch và hiện đại.
Zefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, nổi bật với sự nhẹ nhàng và thanh thoát. Chất liệu là sự kết hợp độc quyền giữa các sợi lụa, cashmere và lanh, tạo nên bề mặt vải có kết cấu sần đặc trưng với những biến đổi tự nhiên tinh tế, góp phần tôn lên phong cách thời trang trang trọng và hiện đại.
Thông tin sản phẩm
* Mã sản phẩm: RP3I0LOA4784646
* Mã tham chiếu: 814295483
* Phom dáng: Tailored Fit
* Kiểu ống: Ống suông (Straight-leg)
* Ly quần: Một ly
* Cạp quần: Có đỉa quần, khuy cài phía trước
* Túi sau: Túi viền có khuy cài
Chất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)
Xuất xứ: Việt Nam""",
    },
    "quan-au-elba-zefiro-taupe": {
        "kind": "trousers",
        "code": "RP3I0LOA4782900",
        "description": """Quần âu Elba màu taupe được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, cashmere và lanh, mang đến kết cấu vải nhẹ nhàng với bề mặt dệt sần tự nhiên. Thiết kế phom dáng Relaxed Fit với hai ly quần, hai túi xéo bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Sự kết hợp giữa kiểu dáng trang trọng và tính ứng dụng giúp sản phẩm phù hợp với nhiều dịp khác nhau.
Zefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, nổi bật với đặc tính nhẹ nhàng và thanh thoát. Chất liệu là sự kết hợp độc quyền giữa lụa, cashmere và lanh, tạo nên bề mặt vải có kết cấu sần đặc trưng với những biến đổi tự nhiên tinh tế, góp phần tạo nên phong cách thanh lịch và hiện đại.
Thông tin sản phẩm
* Mã sản phẩm: RP3I0LOA4782900
* Mã tham chiếu: 814122090
* Phom dáng: Relaxed Fit
* Ly quần: Hai ly
* Túi trước: Hai túi xéo bên
* Túi sau: Hai túi viền có khuy cài
* Đỉa quần: Có
* Vòng eo: 45 cm
* Rộng ống quần: 21 cm (đo trên size 50)
Chất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)
Xuất xứ: Việt Nam""",
    },

    # ---- Phụ kiện
    "ca-vat-lua-xep-ly-xam-hong": {
        "kind": "accessory",
        "code": "OY1D00OD4175814",
        "description": """Cà vạt được chế tác từ chất liệu lụa 100%, nổi bật với thiết kế xếp ly xen kẽ, tạo hiệu ứng kết cấu tinh tế và làm nổi bật sự tương phản giữa hai gam màu xám chì và hồng. Sản phẩm dễ dàng kết hợp cùng áo sơ mi và áo khoác vest, mang đến phong cách thanh lịch, hiện đại và đầy cuốn hút.
Thông tin sản phẩm
* Mã sản phẩm: OY1D00OD4175814
* Mã tham chiếu: 813950193
* Thiết kế: Xếp ly xen kẽ
* Kích thước: 8 × 150 cm
Chất liệu: 100% Silk (lụa)
Xuất xứ: Việt Nam""",
    },
    "ca-vat-lua-xep-ly-xanh-ngoc-navy": {
        "kind": "accessory",
        "code": "OY1D00OD4174641",
        "description": """Cà vạt được chế tác từ chất liệu lụa 100%, nổi bật với thiết kế xếp ly xen kẽ, tạo hiệu ứng kết cấu tinh tế và làm nổi bật sự kết hợp hài hòa giữa hai gam màu xanh ngọc và xanh navy. Sản phẩm dễ dàng kết hợp cùng áo sơ mi và áo khoác vest, mang đến phong cách thanh lịch, hiện đại và đầy cuốn hút.
Thông tin sản phẩm
* Mã sản phẩm: OY1D00OD4174641
* Mã tham chiếu: 813950192
* Thiết kế: Xếp ly xen kẽ
* Kích thước: 8 × 150 cm
Chất liệu: 100% Silk (lụa)
Xuất xứ: Việt Nam""",
    },

    "ca-vat-tricot-nau": {
        "kind": "accessory",
        "code": "O90A00PD40I2000",
        "description": """Cà vạt được chế tác từ chất liệu lụa 100% với kỹ thuật dệt kim Tricot truyền thống bằng máy dệt dạng ống, giúp sợi lụa giữ được độ mềm mại vượt trội và màu sắc sống động. Ra đời từ những năm 1950, cà vạt Tricot từng là phụ kiện đặc trưng dành cho số ít người yêu thích phong cách khác biệt. Với thiết kế độc đáo và tính linh hoạt cao, sản phẩm mang đến điểm nhấn mới lạ, giúp hoàn thiện phong cách thời trang thanh lịch và cá tính.
Thông tin sản phẩm
* Mã sản phẩm: O90A00PD40I2000
* Mã tham chiếu: 814127220
* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)
* Kích thước: 7 × 150 cm
Chất liệu: 100% Silk (lụa)
Xuất xứ: Việt Nam""",
    },
    "ca-vat-tricot-navy": {
        "kind": "accessory",
        "code": "O90A00PD40I4000",
        "description": """Cà vạt được chế tác từ chất liệu lụa 100% với kỹ thuật dệt kim Tricot truyền thống bằng máy dệt dạng ống, giúp sợi lụa duy trì độ mềm mại vượt trội và màu sắc sống động. Ra đời từ những năm 1950, cà vạt Tricot từng là phụ kiện mang dấu ấn riêng của những người yêu thích phong cách khác biệt. Với thiết kế độc đáo và tính linh hoạt cao, sản phẩm tạo điểm nhấn mới lạ, góp phần hoàn thiện phong cách thanh lịch và hiện đại.
Thông tin sản phẩm
* Mã sản phẩm: O90A00PD40I4000
* Mã tham chiếu: 814127221
* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)
* Kích thước: 7 × 150 cm
Chất liệu: 100% Silk (lụa)
Xuất xứ: Việt Nam""",
    },
    "ca-vat-tricot-xanh-thep": {
        "kind": "accessory",
        "code": "O90A00PD40I4800",
        "description": """Cà vạt dệt kim lụa màu xanh thép. Chất liệu dệt kim cổ điển được sản xuất bằng máy dệt ống, giúp sợi tơ tằm giữ được độ mềm mại vượt trội và màu sắc sống động. Cà vạt dệt kim xuất hiện từ những năm 1950 và từng là dấu ấn phong cách riêng của số ít người. Được xem là phụ kiện mang phong cách khác biệt, mẫu cà vạt này mang đến tính linh hoạt trong cách phối đồ cùng nét độc đáo riêng.
Thông tin sản phẩm
* Mã sản phẩm: O90A00PD40I4800
* Mã tham chiếu: 814127222
* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)
* Kích thước: 7 × 150 cm
Chất liệu: 100% Silk (lụa)
Xuất xứ: Việt Nam""",
    },

    "khan-cai-tui-det-kim-nau-xam": {
        "kind": "accessory",
        "care": "pocket",
        "code": "O71B00PD40J2011",
        "description": """Khăn cài túi áo vest dệt kim phối màu nâu và xám đậm, được làm từ chất liệu cashmere và lụa. Lấy cảm hứng từ những mẫu cà vạt trứ danh của thương hiệu, chiếc khăn sở hữu kết cấu đặc biệt được tạo nên bằng máy dệt ống, giúp các sợi tơ tằm duy trì độ mềm mại vượt trội và màu sắc sống động. Được xem là phụ kiện mang phong cách khác biệt, sản phẩm tạo điểm nhấn độc đáo và hiện đại cho những bộ suit hoặc áo khoác trang trọng.
Thông tin sản phẩm
* Mã sản phẩm: O71B00PD40J2011
* Mã tham chiếu: 814121563
* Kiểu dệt: Dệt kim
* Kích thước: 33 × 33 cm
Chất liệu: 100% lụa
Xuất xứ: Việt Nam""",
    },
    "khan-cai-tui-det-kim-navy-xam": {
        "kind": "accessory",
        "care": "pocket",
        "code": "O71B00PD40J4114",
        "description": """Khăn cài túi áo vest nam dệt kim phối màu xanh navy và xám. Lấy cảm hứng từ những mẫu cà vạt đặc trưng của thương hiệu, khăn có kết cấu dệt ống độc đáo, mang lại độ mềm mại và màu sắc sống động. Phụ kiện tạo điểm nhấn hiện đại, khác biệt cho bộ suit hoặc áo khoác trang trọng.
Thông tin sản phẩm
* Mã sản phẩm: O71B00PD40J4114
* Mã tham chiếu: 814121564
* Kiểu dệt: Dệt kim
* Kích thước: 33 × 33 cm
Chất liệu: 100% lụa
Xuất xứ: Việt Nam""",
    },

    "that-lung-da-be-van-hat-nau": {
        "kind": "accessory",
        "care": "leather",
        "code": "OBMM0LOE7352000",
        "description": """Thắt lưng nam da bê vân hạt màu nâu, nổi bật với khóa lục giác phủ palladium và khắc logo Brioni. Bề mặt khóa không chứa niken, được xử lý chống trầy xước. Thiết kế dễ dàng kết hợp cùng quần âu hoặc quần denim, tạo điểm nhấn tinh tế cho trang phục hằng ngày.
Thông tin sản phẩm
* Mã sản phẩm: OBMM0LOE7352000
* Mã tham chiếu: 814331831
* Chất liệu: Da bê vân hạt
* Mặt trong: Da bê
* Khóa: Khóa lục giác phủ palladium
* Chi tiết: Logo Brioni khắc trên khóa
* Đặc điểm: Không chứa niken, chống trầy xước
Thành phần: 100% da
Xuất xứ: Việt Nam""",
    },
    "that-lung-da-be-van-hat-den": {
        "kind": "accessory",
        "care": "leather",
        "code": "OBMM0LOE7351000",
        "description": """Thắt lưng nam da bê vân hạt màu đen, thiết kế khóa lục giác hiện đại, kết hợp đầu dây nhọn tạo điểm nhấn tinh tế.
Thông tin sản phẩm
* Mã sản phẩm: OBMM0LOE7351000
* Mã tham chiếu: 814318927
* Kiểu khóa: Khóa lục giác
* Đầu dây: Dạng nhọn
* Bề mặt: Vân hạt
Chất liệu: 100% da
Xuất xứ: Việt Nam""",
    },

    "that-lung-nubuck-duc-lo-be": {
        "kind": "accessory",
        "care": "leather",
        "code": "OBLS0LPD7319600",
        "description": """Thắt lưng nam làm từ da bê nubuck màu be, bề mặt đục lỗ li ti tạo kết cấu độc đáo. Thiết kế khóa bo góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Phù hợp phối cùng trang phục công sở và thường ngày.
Thông tin sản phẩm
* Mã sản phẩm: OBLS0LPD7319600
* Mã tham chiếu: 814119612
* Bề mặt: Da đục lỗ li ti
* Khóa: Phủ palladium sáng bóng, bo góc tròn
* Chi tiết: Logo chữ B
* Chiều rộng: 35 mm
Chất liệu: 100% da
Xuất xứ: Việt Nam""",
    },
    "that-lung-nubuck-duc-lo-midnight": {
        "kind": "accessory",
        "care": "leather",
        "code": "OBLS0LPD7314000",
        "description": """Thắt lưng nam làm từ da bê nubuck màu xanh midnight, bề mặt đục lỗ li ti tạo điểm nhấn hiện đại. Thiết kế khóa bo góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Dễ dàng kết hợp cùng trang phục công sở và thường ngày.
Thông tin sản phẩm
* Mã sản phẩm: OBLS0LPD7314000
* Mã tham chiếu: 814121748
* Bề mặt: Da đục lỗ li ti
* Khóa: Phủ palladium sáng bóng, bo góc tròn
* Chi tiết: Logo chữ B
* Chiều rộng: 35 mm
Chất liệu: 100% da
Xuất xứ: Việt Nam""",
    },
    "that-lung-nubuck-duc-lo-nau": {
        "kind": "accessory",
        "care": "leather",
        "code": "OBLS0LPD7312000",
        "description": """Thắt lưng nam làm từ da bê nubuck màu nâu, bề mặt đục lỗ li ti tạo kết cấu khác biệt. Thiết kế khóa bo góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Phù hợp với cả trang phục thanh lịch và thường ngày.
Thông tin sản phẩm
* Mã sản phẩm: OBLS0LPD7312000
* Mã tham chiếu: 814121394
* Bề mặt: Da đục lỗ li ti
* Khóa: Phủ palladium sáng bóng, bo góc tròn
* Chi tiết: Logo chữ B
* Chiều rộng: 35 mm
Chất liệu: 100% da
Xuất xứ: Việt Nam""",
    },

    "quan-au-elba-iride-xanh-thep": {
        "kind": "trousers",
        "code": "RP3I0LOAA1F4545",
        "description": """Quần âu nam Elba bằng len Iride màu xanh thép, phom dáng relaxed fit thoải mái. Thiết kế cạp nối dài với khuy cài, khóa kéo phía trước và hai ly đôi tạo độ rủ tự nhiên. Hai túi xéo bên hông cùng đỉa thắt lưng hoàn thiện kiểu dáng. Chất vải có sự kết hợp tinh tế giữa các sợi len khác màu, tạo hiệu ứng sắc độ thay đổi nhẹ theo ánh sáng. Dễ dàng kết hợp cùng áo khoác may đo hoặc áo len.
Thông tin sản phẩm
* Mã sản phẩm: RP3I0LOAA1F4545
* Mã tham chiếu: 814121765
* Phom dáng: Relaxed fit
* Thiết kế: Hai ly đôi
* Cạp quần: Cạp nối dài, khuy cài
* Chiều rộng cạp: 45 cm
* Ống quần: 21 cm (đo trên size 50)
* Nguồn gốc len: 100% len từ các nguồn được xác minh, đáp ứng tiêu chuẩn môi trường và xã hội cao hơn.
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },

    "kinh-mat-titan-hai-cau-vuong": {
        "kind": "accessory",
        "care": "glasses",
        "code": "ODE400P3ZAF8111",
        "description": """Kính mát nam dáng vuông gọng titan hai cầu, sản xuất tại Nhật Bản. Thiết kế khung titan nguyên bản với tròng kính màu đen, kết hợp logo Brioni trên tròng kính và càng kính. Kiểu dáng nhẹ, mang phong cách hiện đại.
Thông tin sản phẩm
* Mã sản phẩm: ODE400P3ZAF8111
* Mã tham chiếu: 809646986
* Chi tiết: Logo Brioni trên tròng kính và càng kính
Thành phần: 100% sợi tổng hợp khác
Xuất xứ: Nhật Bản""",
    },
    "kinh-mat-titan-phi-cong-vang": {
        "kind": "accessory",
        "care": "glasses",
        "code": "702445I3B008012",
        "description": """Kính mát nam dáng phi công gọng titan màu vàng, tròng kính xám đậm. Thiết kế khung bát giác với cầu kính đôi, điểm nhấn họa tiết sọc đặc trưng của thương hiệu trên viền và cầu kính. Logo Brioni được khắc tinh tế trên càng kính.
Thông tin sản phẩm
* Mã sản phẩm: 702445I3B008012
* Mã tham chiếu: 810569987
* Chất liệu tròng kính: Nylon
* Khung kính: 100% titan
* Chi tiết: Logo chữ B ở đuôi càng kính, logo Brioni khắc trên càng kính
* Kiểu dáng: Gọng bát giác
* Tương thích với tròng kính cận
* Kích thước: 56""",
    },

    "suit-brunico-navy-soc-doc-210": {
        "code": "RA001CPBA684100",
        "description": """Bộ suit nam Brunico bằng len Super 210's màu xanh navy kẻ sọc dọc. Thiết kế ve áo chữ K, hai khuy cài, túi nắp hai bên và hai đường xẻ phía sau. Ra mắt năm 2010, Brunico đã trở thành một trong những dòng suit đặc trưng của Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may đo hoàn toàn thủ công, sản phẩm thể hiện tinh hoa may đo của thương hiệu. Chất liệu len Super 210's có sợi len siêu mảnh, mang lại bề mặt vải mềm mại và tinh tế.
Thông tin sản phẩm
* Mã sản phẩm: RA001CPBA684100
* Mã tham chiếu: 813306084
* Phom dáng: Brioni Iconic Fit, Regular Fit
* Cấu trúc vai: Nách áo được xử lý tạo độ thoải mái
* Lớp lót: Toàn phần
* Đường xẻ: Hai đường xẻ phía sau
* Chiều dài áo: 76 cm
* Ống quần: 20 cm (đo trên size 50)
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },
    "suit-brunico-den-160": {
        "code": "RA000MP5ANA0000",
        "description": """Bộ suit nam Brunico bằng len Super 160's màu đen, thiết kế ve áo chữ K, hai khuy cài, túi nắp hai bên và hai đường xẻ phía sau. Ra mắt năm 2010, dòng Brunico đã trở thành thiết kế đặc trưng của Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may hoàn toàn thủ công, sản phẩm thể hiện tinh hoa nghệ thuật may đo của thương hiệu.
Thông tin sản phẩm
* Mã sản phẩm: RA000MP5ANA0000
* Mã tham chiếu: 807350591
* Phom dáng: Regular Fit, cấu trúc nách áo tạo sự thoải mái
* Lớp lót: Toàn phần
* Đường xẻ: Hai đường xẻ phía sau
* Chiều dài áo: 76 cm
* Vai áo: 46,4 cm
* Chiều dài tay áo: 65 cm (đo trên size 50)
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },

    "suit-brunico-navy-xuong-ca-150": {
        "code": "RA005DPBA294100",
        "description": """Bộ suit nam Brunico bằng len Super 150's màu xanh navy, họa tiết xương cá. Thiết kế ve áo chữ K, hai khuy cài, túi nắp hai bên và hai đường xẻ phía sau. Ra mắt năm 2010, dòng Brunico đã trở thành thiết kế đặc trưng của Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may hoàn toàn thủ công, sản phẩm thể hiện tinh hoa nghệ thuật may đo của thương hiệu.
Thông tin sản phẩm
* Mã sản phẩm: RA005DPBA294100
* Mã tham chiếu: 813307020
* Phom dáng: Brioni Iconic Fit, Regular Fit
* Cấu trúc nách áo: Tạo độ thoải mái khi vận động
* Lớp lót: Toàn phần
* Đường xẻ: Hai đường xẻ phía sau
* Chiều dài áo: 76 cm
* Ống quần: 20 cm (đo trên size 50)
* Nguồn gốc len: 100% len từ các nguồn được xác minh, đáp ứng tiêu chuẩn môi trường và xã hội cao hơn.
Chất liệu: 100% len
Xuất xứ: Việt Nam""",
    },

    # 1
    "suit-do-ruou-xuong-ca": {
        "code": "RA9U23OEA115100",
        "description": """Bộ suit Plume Iride màu tím đậm, được chế tác từ chất liệu len Super 160's với phom dáng regular fit. Sản phẩm sở hữu họa tiết sọc tinh tế, hai đường xẻ sau và ve áo notch lapel. Với phong cách hiện đại cùng cấu trúc nhẹ như không, Plume mang đến vẻ thanh lịch tự nhiên và sự thoải mái, linh hoạt trong từng chuyển động.
Chất liệu Iride nổi bật với hiệu ứng phối màu tinh tế, được tạo nên từ các sợi len có sắc độ tương phản đan xen, tạo nên những sắc thái nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi bật vẻ đẹp của chất liệu nhưng vẫn giữ được sự tối giản, tinh tế của trang phục. Một thiết kế kinh điển được tái hiện với nét thanh lịch đương đại, cân bằng giữa hiệu năng, kiểu dáng và tính ứng dụng.
Mã sản phẩm: RA9U23OEA115100 / 814328110
Áo Jacket
* Phom dáng Relaxed Fit
* Áo jacket cấu trúc nhẹ (Deconstructed), đệm vai mỏng
* Ve áo Notch Lapel
* 1 túi ngực
* 2 túi ngoài có nắp
* Ve áo và túi được khâu thủ công
* Nút sừng
* 2 đường xẻ sau
* Chiều dài áo: 75 cm
* Chiều rộng vai: 47,5 cm (đo trên size 50)
Quần
* Phom quần Theta
* Đai quần với vòng luồn thắt lưng truyền thống
* Ly quần (Pinces)
* Vòng eo: 45 cm
* Vòng gối: 25 cm
* Ống quần: 19 cm (đo trên size 50)
Chất liệu & Xuất xứ
* Chất liệu: 100% len
* Xuất xứ: Việt Nam""",
    },
    # 2
    "suit-nau-hai-hang-khuy": {
        "code": "RAPZ2COEA052500",
        "description": """Bộ suit Plume hai hàng khuy bằng vải flannel len Super 150's màu nâu nhạt kẻ sọc dọc, có phom dáng thoải mái (relaxed fit). Áo nổi bật với ve nhọn (peak lapels), hai túi nắp và một túi ngực, tất cả đều được hoàn thiện bằng đường khâu tay tinh tế ở viền. Sự kết hợp giữa họa tiết kẻ sọc cổ điển và độ rủ mềm mại, hiện đại của vải tạo nên vẻ thanh lịch đầy phóng khoáng. Đây là lớp trang phục hoàn thiện lý tưởng cho phong cách ăn mặc tinh tế, tự nhiên và không gò bó.
Mã sản phẩm: RAPZ2COEA052500 / 814328115
Áo blazer:
* Áo hai hàng khuy (Double-breasted).
* Ve nhọn (Peak lapels).
* Một túi ngực.
* Hai túi nắp.
* Ve áo và túi được hoàn thiện bằng đường khâu tay.
* Khuy bằng sừng.
* Hai đường xẻ phía sau.
* Chiều dài áo: 75 cm.
* Chiều rộng vai (đo từ điểm vai này đến điểm vai kia): 47,5 cm, đo trên size 50.
Quần:
* Phom quần Theta.
* Đai quần với các vòng luồn thắt lưng cổ điển.
* Ly quần mở (Opened pinces).
* Vòng eo: 45 cm.
* Vòng đùi: 35,5 cm.
* Chiều rộng ống quần: 19 cm, đo trên size 50.
Chất liệu: 100% len.
Xuất xứ: Việt Nam""",
    },
    # 3
    "suit-navy-ke-o-chim": {
        "code": "RA00DGOAA164100",
        "description": """Bộ suit Brunico bằng vải len Super 160's màu xanh midnight (xanh navy đậm) họa tiết Glen plaid (kẻ ô Glen), có phom dáng tiêu chuẩn (regular fit). Áo được thiết kế với cấu trúc nách áo thoải mái (eased armhole construction), ve chữ K (notch lapels) và lớp lót hoàn chỉnh, cùng hai đường xẻ phía sau. Quần được trang bị đai luồn thắt lưng, hai túi bên và hai túi sau dạng viền có cài khuy. Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và kỹ thuật hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.
Mã sản phẩm: RA00DGOAA164100 / 813315895
""" + _BRUNICO_JACKET + """
* Chiều dài tay áo: 65 cm, đo trên size 50.
""" + _BRUNICO_TROUSERS + """
* Chiều rộng ống quần: 20 cm, đo trên size 50.
Chất liệu: 100% len.
Xuất xứ: Việt Nam""",
    },
    # 4
    "suit-plume-be-hai-hang-khuy": {
        "code": "RAPZ15P3B0W3300",
        "description": """Bộ suit Plume hai hàng khuy bằng len Iride màu be, có phom dáng thoải mái (relaxed fit). Áo blazer được thiết kế theo cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ, mang lại cảm giác thoải mái và phom dáng mềm mại nhưng vẫn có độ định hình tinh tế. Các đường khâu thủ công dọc phần nách tay và viền lớp lót thể hiện sự tỉ mỉ trong kỹ thuật may đo, trong khi thiết kế hai hàng khuy tạo nên vẻ hiện đại. Quần được thiết kế trên nền phom Theta, với đai luồn thắt lưng cổ điển và ly quần mở, tạo nên đường nét gọn gàng, hiện đại, hài hòa với cấu trúc phóng khoáng của bộ suit.
Vải Iride nổi bật với sự phối sắc tinh tế, được tạo nên từ các sợi có màu sắc tương phản đan xen, tạo ra những sắc độ nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi bật vẻ đẹp của chất liệu mà vẫn giữ được sự thanh lịch tối giản của trang phục. Bộ suit mang tinh thần cổ điển được tái diễn giải bằng nét thanh lịch đương đại, cân bằng giữa tính thẩm mỹ, sự thoải mái và công năng trong thiết kế.
Mã sản phẩm: RAPZ15P3B0W3300 / 814121979
Áo blazer:
* Phom dáng thoải mái (Relaxed fit).
* Áo hai hàng khuy (Double-breasted).
* Áo blazer cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ.
* Đường khâu thủ công tại phần nách tay và viền lớp lót.
* Một túi ngực.
* Hai túi nắp.
* Chiều dài áo: 75 cm.
* Chiều rộng vai: 47,5 cm.
Quần:
* Phom quần Theta.
* Đai luồn thắt lưng cổ điển.
* Ly quần mở.
* Vòng eo: 45 cm.
* Vòng đùi: 35,5 cm.
* Chiều rộng ống quần: 19 cm, đo trên size 50.
Chất liệu: 100% len.
Xuất xứ: Việt Nam""",
    },
    # 5
    "suit-plume-nau-dam-len-lua": {
        "code": "RA9U1WPDA372400",
        "description": """Bộ suit Plume bằng chất liệu len và lụa Iride màu nâu sẫm, có phom dáng thoải mái (relaxed fit). Áo blazer được thiết kế theo cấu trúc phi định hình (deconstructed), hoàn toàn không có lớp lót, với phần đệm vai rất nhẹ nhằm tăng độ mềm mại, độ rủ tự nhiên và sự thoải mái khi mặc. Hai đường xẻ phía sau hỗ trợ cử động linh hoạt, trong khi các đường khâu thủ công dọc phần nách tay và viền lớp lót thể hiện kỹ thuật may đo tinh tế. Quần được thiết kế trên nền phom Theta, với đai luồn thắt lưng cổ điển và ly quần mở, tạo nên đường nét gọn gàng, hiện đại, hài hòa với cấu trúc phóng khoáng của áo blazer.
Vải Iride nổi bật với sự phối sắc tinh tế, được tạo nên từ các sợi có màu sắc tương phản đan xen, tạo ra những sắc độ nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi bật vẻ đẹp của chất liệu mà vẫn giữ được sự thanh lịch tối giản của trang phục.
Mã sản phẩm: RA9U1WPDA372400 / 814102424
Áo blazer:
* Phom dáng thoải mái (Relaxed fit).
* Áo blazer cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ.
* Đường khâu thủ công tại phần nách tay và viền lớp lót.
* Một túi ngực.
* Hai túi nắp.
* Hai đường xẻ phía sau.
* Không có lớp lót (Unlined).
* Chiều rộng vai: 47,5 cm.
* Chiều dài áo: 75 cm, đo trên size 50.
Quần:
* Phom quần Theta.
* Đai luồn thắt lưng cổ điển.
* Ly quần mở (Open pleats).
* Vòng eo: 45 cm.
* Vòng đùi: 35,5 cm.
* Chiều rộng ống quần: 19 cm, đo trên size 50.
Chất liệu:
* 90% len.
* 10% lụa.
Xuất xứ: Việt Nam""",
    },
    # 6
    "suit-brunico-xam-sharkskin": {
        "code": "RA008VO2A771300",
        "description": """Bộ suit Brunico bằng len Escorial màu xám, họa tiết sharkskin (vân dệt xương cá mịn/hiệu ứng bề mặt đan chéo), có phom dáng tiêu chuẩn (regular fit). Áo blazer được lót toàn bộ, nổi bật với ve chữ K (notch lapels), cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động và hai đường xẻ phía sau, kết hợp giữa phom dáng chỉn chu và sự thoải mái khi mặc. Quần được thiết kế với đai luồn thắt lưng, túi bên và hai túi sau dạng viền có cài khuy.
Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.
Mã sản phẩm: RA008VO2A771300 / 814138138
""" + _BRUNICO_JACKET + """
* Chiều dài tay áo: 65 cm, đo trên size 50.
""" + _BRUNICO_TROUSERS + """
* Chiều rộng ống quần: 20 cm, đo trên size 50.
Chất liệu: 100% len Escorial.
Xuất xứ: Việt Nam""",
    },
    # 7
    "suit-brunico-xam-than-xuong-ca": {
        "code": "RA0034PBA291100",
        "description": """Bộ suit Brunico bằng vải len Super 150's màu xám than (charcoal grey), họa tiết xương cá (herringbone), có phom dáng tiêu chuẩn (regular fit). Áo blazer được lót toàn bộ, nổi bật với ve chữ K (notch lapels), cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động và hai đường xẻ phía sau. Quần được thiết kế với đai luồn thắt lưng, hai túi bên và hai túi sau dạng viền có cài khuy.
Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.
Mã sản phẩm: RA0034PBA291100 / 813656410
""" + _BRUNICO_JACKET + """
* Chiều dài tay áo: 65 cm, đo trên size 50.
""" + _BRUNICO_TROUSERS + """
* Chiều rộng ống quần: 20 cm, đo trên size 50.
Chất liệu: 100% len.
Xuất xứ: Việt Nam""",
    },
    # 8
    "suit-brunico-essential-xanh-midnight": {
        "code": "RA000LP5AMJ0000",
        "description": """Bộ suit Brunico Essential bằng vải len Super 160’s màu xanh midnight (xanh navy đậm), nổi bật với ve chữ K (notch lapels), thiết kế hai khuy, hai túi nắp và hai đường xẻ phía sau. Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và kỹ thuật chế tác hoàn toàn thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.
Mã sản phẩm: RA000LP5AMJ0000 / 807350588
Áo blazer:
* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động (eased armhole construction).
* Lót toàn bộ thân áo.
* Hai đường xẻ phía sau.
* Chiều dài áo: 76 cm.
* Chiều rộng vai: 46,4 cm.
* Chiều dài tay áo: 65 cm, đo trên size 50.
Chất liệu: 100% len Super 160’s.
Xuất xứ: Việt Nam""",
    },
    # 9
    "suit-brunico-xam-ke-o-cua-so": {
        "code": "RA005UOCA391400",
        "description": """Bộ suit Brunico bằng vải len Super 160's pha lụa, màu xám họa tiết ô cửa sổ (window pane). Áo blazer được lót toàn bộ, có phom dáng tiêu chuẩn (regular fit) với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động, ve chữ K (notch lapels) và hai đường xẻ phía sau. Áo gồm một túi ngực, hai túi nắp, hai túi trong dạng viền và một túi trong có cài khuy, cùng các đường khâu thủ công tại ve áo, túi và viền lớp lót. Quần được thiết kế với hai túi bên dạng xéo, hai túi sau có cài khuy và đai luồn thắt lưng.
Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật chế tác hoàn toàn thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.
Mã sản phẩm: RA005UOCA391400 / 813546846
""" + _BRUNICO_JACKET + """
* Chiều dài tay áo: 65 cm.
""" + _BRUNICO_TROUSERS + """
* Chiều rộng ống quần: 20 cm.
Chất liệu:
* 83% len.
* 17% lụa.
Xuất xứ: Việt Nam""",
    },
    # 10
    "suit-brunico-navy-ke-caro": {
        "code": "RA001CPCA094100",
        "description": """Bộ suit Brunico bằng len Escorial màu xanh navy họa tiết kẻ ô (checked). Áo blazer được lót toàn bộ, có phom dáng tiêu chuẩn (regular fit) với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động, ve chữ K (notch lapels) và hai đường xẻ phía sau. Áo gồm một túi ngực, hai túi nắp, hai túi trong dạng viền và một túi trong có cài khuy. Quần được thiết kế với hai túi bên dạng xéo, hai túi sau có cài khuy và đai luồn thắt lưng.
Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và kỹ thuật chế tác thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của thương hiệu.
Mã sản phẩm: RA001CPCA094100 / 813741984
""" + _BRUNICO_JACKET + """
* Chiều dài tay áo: 65 cm, đo trên size 50.
""" + _BRUNICO_TROUSERS + """
* Chiều rộng ống quần: 20 cm, đo trên size 50.
Chất liệu: 100% len Escorial.
Xuất xứ: Việt Nam.""",
    },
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


def get_details(slug):
    data = dict(DETAILS.get(slug, {}))
    shirt = data.get("kind") == "shirt"
    trousers = data.get("kind") == "trousers"
    if data.get("kind") == "accessory":   # phụ kiện: một kích cỡ, không có bảng size
        price, qty = PRICING.get(slug, (None, None))
        return {
            "code": data.get("code", ""),
            "price": format_price(price),
            "price_vnd": price,
            "one_size": True,
            "sizes": [],
            "stock_rows": None,
            "stock_total": qty,
            "description": parse_description(data.get("description", "")),
            "care": {"pocket": POCKET_CARE, "leather": LEATHER_CARE, "glasses": GLASSES_CARE}.get(data.get("care"), TIE_CARE),
            "size_guide": None,
        }
    if shirt:
        data.setdefault("sizes", SHIRT_SIZES)
    if slug in PRICING:
        data.setdefault("price", PRICING[slug][0])
        data.setdefault("stock", PRICING[slug][1])
    return {
        "code": data.get("code", ""),
        "price": format_price(data.get("price")),
        "sizes": data.get("sizes", SUIT_SIZES),
        "stock_rows": (
            [{"size": sz, "qty": data["stock"].get(sz, 0)} for sz in data.get("sizes", SUIT_SIZES)]
            if data.get("stock") else None
        ),
        "description": parse_description(data.get("description", "")),
        "care": SILK_CARE if data.get("care") == "silk" else (SHIRT_CARE if shirt else CARE_GUIDE),
        "price_vnd": data.get("price"),
        "size_guide": {
            "systems": [(code, name) for code, name, _ in
                        (SHIRT_SYSTEMS if shirt else TROUSER_SYSTEMS if trousers else SIZE_SYSTEMS)],
            "columns": SHIRT_COLUMNS if shirt else TROUSER_COLUMNS if trousers else SIZE_COLUMNS,
            "rows": (shirt_chart(data["sizes"]) if shirt
                     else trouser_chart(data.get("sizes", SUIT_SIZES)) if trousers
                     else size_chart(data.get("sizes", SUIT_SIZES))),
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
