"""
Nhập sản phẩm và thông tin trang chi tiết từ nhánh giao diện mới (keen-galileo):
- Thêm sản phẩm Vest cưới, Áo sơ mi, Quần âu, Phụ kiện và các suit mới.
- Bổ sung cho sản phẩm đã có: ảnh quần, mã, mô tả, giá, tồn kho.
Không ghi đè dữ liệu nhân viên đã nhập: chỉ điền những ô đang trống.
Giá và tồn kho là SỐ TẠM ĐỊNH từ bản giao diện — tiệm cần kiểm tra lại trong Admin.
"""

from decimal import Decimal

from django.db import migrations

# Tên cũ đã đổi trong bản giao diện mới — chỉ đổi nếu nhân viên chưa sửa tên.
OLD_NAMES = {'suit-plume-nau-dam-len-lua': 'Iride dark brown wool and silk Plume suit'}

PRODUCTS = [{'category': 'suits',
  'order': 0,
  'name': "Suit Plume tím đậm vân xương cá Super 160's",
  'slug': 'suit-do-ruou-xuong-ca',
  'code': 'RA9U23OEA115100',
  'description': "Bộ suit Plume Iride màu tím đậm, được chế tác từ chất liệu len Super 160's với phom dáng regular "
                 'fit. Sản phẩm sở hữu họa tiết sọc tinh tế, hai đường xẻ sau và ve áo notch lapel. Với phong cách '
                 'hiện đại cùng cấu trúc nhẹ như không, Plume mang đến vẻ thanh lịch tự nhiên và sự thoải mái, linh '
                 'hoạt trong từng chuyển động.\n'
                 'Chất liệu Iride nổi bật với hiệu ứng phối màu tinh tế, được tạo nên từ các sợi len có sắc độ tương '
                 'phản đan xen, tạo nên những sắc thái nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi '
                 'bật vẻ đẹp của chất liệu nhưng vẫn giữ được sự tối giản, tinh tế của trang phục. Một thiết kế kinh '
                 'điển được tái hiện với nét thanh lịch đương đại, cân bằng giữa hiệu năng, kiểu dáng và tính ứng '
                 'dụng.\n'
                 'Mã sản phẩm: RA9U23OEA115100 / 814328110\n'
                 'Áo Jacket\n'
                 '* Phom dáng Relaxed Fit\n'
                 '* Áo jacket cấu trúc nhẹ (Deconstructed), đệm vai mỏng\n'
                 '* Ve áo Notch Lapel\n'
                 '* 1 túi ngực\n'
                 '* 2 túi ngoài có nắp\n'
                 '* Ve áo và túi được khâu thủ công\n'
                 '* Nút sừng\n'
                 '* 2 đường xẻ sau\n'
                 '* Chiều dài áo: 75 cm\n'
                 '* Chiều rộng vai: 47,5 cm (đo trên size 50)\n'
                 'Quần\n'
                 '* Phom quần Theta\n'
                 '* Đai quần với vòng luồn thắt lưng truyền thống\n'
                 '* Ly quần (Pinces)\n'
                 '* Vòng eo: 45 cm\n'
                 '* Vòng gối: 25 cm\n'
                 '* Ống quần: 19 cm (đo trên size 50)\n'
                 'Chất liệu & Xuất xứ\n'
                 '* Chất liệu: 100% len\n'
                 '* Xuất xứ: Việt Nam',
  'price': 12900000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Tím đậm',
              'hex': '#4a2c33',
              'group': 'Tím',
              'images': [['images/products/suit-do-ruou-xuong-ca-1.webp', 'Bộ suit tím đậm vân xương cá, hai khuy'],
                         ['images/products/suit-do-ruou-xuong-ca-2.webp', 'Cận ve áo và túi ngực của suit tím đậm'],
                         ['images/products/suit-do-ruou-xuong-ca-quan.webp',
                          'Quần suit tím đậm vân xương cá nhìn từ phía sau, túi sau cài khuy']]}]},
 {'category': 'suits',
  'order': 1,
  'name': "Suit Plume nâu sọc mảnh Super 150's",
  'slug': 'suit-nau-hai-hang-khuy',
  'code': 'RAPZ2COEA052500',
  'description': "Bộ suit Plume hai hàng khuy bằng vải flannel len Super 150's màu nâu nhạt kẻ sọc dọc, có phom dáng "
                 'thoải mái (relaxed fit). Áo nổi bật với ve nhọn (peak lapels), hai túi nắp và một túi ngực, tất cả '
                 'đều được hoàn thiện bằng đường khâu tay tinh tế ở viền. Sự kết hợp giữa họa tiết kẻ sọc cổ điển và '
                 'độ rủ mềm mại, hiện đại của vải tạo nên vẻ thanh lịch đầy phóng khoáng. Đây là lớp trang phục hoàn '
                 'thiện lý tưởng cho phong cách ăn mặc tinh tế, tự nhiên và không gò bó.\n'
                 'Mã sản phẩm: RAPZ2COEA052500 / 814328115\n'
                 'Áo blazer:\n'
                 '* Áo hai hàng khuy (Double-breasted).\n'
                 '* Ve nhọn (Peak lapels).\n'
                 '* Một túi ngực.\n'
                 '* Hai túi nắp.\n'
                 '* Ve áo và túi được hoàn thiện bằng đường khâu tay.\n'
                 '* Khuy bằng sừng.\n'
                 '* Hai đường xẻ phía sau.\n'
                 '* Chiều dài áo: 75 cm.\n'
                 '* Chiều rộng vai (đo từ điểm vai này đến điểm vai kia): 47,5 cm, đo trên size 50.\n'
                 'Quần:\n'
                 '* Phom quần Theta.\n'
                 '* Đai quần với các vòng luồn thắt lưng cổ điển.\n'
                 '* Ly quần mở (Opened pinces).\n'
                 '* Vòng eo: 45 cm.\n'
                 '* Vòng đùi: 35,5 cm.\n'
                 '* Chiều rộng ống quần: 19 cm, đo trên size 50.\n'
                 'Chất liệu: 100% len.\n'
                 'Xuất xứ: Việt Nam',
  'price': 11900000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Nâu sọc',
              'hex': '#6b5848',
              'group': 'Nâu',
              'images': [['images/products/suit-nau-hai-hang-khuy-1.webp',
                          'Bộ suit nâu sọc mảnh hai hàng khuy, ve nhọn'],
                         ['images/products/suit-nau-hai-hang-khuy-2.webp', 'Cận ve nhọn và hàng khuy của suit nâu sọc'],
                         ['images/products/suit-nau-hai-hang-khuy-quan.webp',
                          'Quần suit nâu sọc mảnh nhìn từ phía sau, gấu lật']]}]},
 {'category': 'suits',
  'order': 2,
  'name': "Suit Brunico xanh midnight kẻ Glen Plaid Super 160's",
  'slug': 'suit-navy-ke-o-chim',
  'code': 'RA00DGOAA164100',
  'description': "Bộ suit Brunico bằng vải len Super 160's màu xanh midnight (xanh navy đậm) họa tiết Glen plaid (kẻ ô "
                 'Glen), có phom dáng tiêu chuẩn (regular fit). Áo được thiết kế với cấu trúc nách áo thoải mái (eased '
                 'armhole construction), ve chữ K (notch lapels) và lớp lót hoàn chỉnh, cùng hai đường xẻ phía sau. '
                 'Quần được trang bị đai luồn thắt lưng, hai túi bên và hai túi sau dạng viền có cài khuy. Ra mắt từ '
                 'năm 2010, Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và kỹ thuật '
                 'hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\n'
                 'Mã sản phẩm: RA00DGOAA164100 / 813315895\n'
                 'Áo blazer:\n'
                 '* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử '
                 'động.\n'
                 '* Lót toàn bộ thân áo.\n'
                 '* Ve chữ K (Notch lapels).\n'
                 '* Hai đường xẻ phía sau.\n'
                 '* Một túi ngực.\n'
                 '* Hai túi nắp.\n'
                 '* Hai túi trong dạng viền.\n'
                 '* Một túi trong có cài khuy.\n'
                 '* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n'
                 '* Chiều dài áo: 76 cm.\n'
                 '* Chiều rộng vai: 46,4 cm.\n'
                 '* Chiều dài tay áo: 65 cm, đo trên size 50.\n'
                 'Quần:\n'
                 '* Hai túi bên dạng xéo.\n'
                 '* Hai túi sau có cài khuy.\n'
                 '* Đai luồn thắt lưng.\n'
                 '* Vòng eo: 44 cm.\n'
                 '* Vòng đùi: 34,5 cm.\n'
                 '* Chiều rộng ống quần: 20 cm, đo trên size 50.\n'
                 'Chất liệu: 100% len.\n'
                 'Xuất xứ: Việt Nam',
  'price': 12500000,
  'stock': '46:1, 48:2, 50:1, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh midnight',
              'hex': '#262a48',
              'group': 'Xanh dương',
              'images': [['images/products/suit-navy-ke-o-chim-1.webp',
                          'Bộ suit xanh midnight kẻ Glen Plaid, hai khuy'],
                         ['images/products/suit-navy-ke-o-chim-2.webp', 'Cận ve áo và túi ngực của suit xanh midnight'],
                         ['images/products/suit-navy-ke-o-chim-quan.webp',
                          'Quần suit xanh midnight kẻ Glen Plaid nhìn từ phía sau']]}]},
 {'category': 'suits',
  'order': 3,
  'name': 'Suit Plume hai hàng khuy màu be, len Iride',
  'slug': 'suit-plume-be-hai-hang-khuy',
  'code': 'RAPZ15P3B0W3300',
  'description': 'Bộ suit Plume hai hàng khuy bằng len Iride màu be, có phom dáng thoải mái (relaxed fit). Áo blazer '
                 'được thiết kế theo cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ, mang lại cảm '
                 'giác thoải mái và phom dáng mềm mại nhưng vẫn có độ định hình tinh tế. Các đường khâu thủ công dọc '
                 'phần nách tay và viền lớp lót thể hiện sự tỉ mỉ trong kỹ thuật may đo, trong khi thiết kế hai hàng '
                 'khuy tạo nên vẻ hiện đại. Quần được thiết kế trên nền phom Theta, với đai luồn thắt lưng cổ điển và '
                 'ly quần mở, tạo nên đường nét gọn gàng, hiện đại, hài hòa với cấu trúc phóng khoáng của bộ suit.\n'
                 'Vải Iride nổi bật với sự phối sắc tinh tế, được tạo nên từ các sợi có màu sắc tương phản đan xen, '
                 'tạo ra những sắc độ nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi bật vẻ đẹp của '
                 'chất liệu mà vẫn giữ được sự thanh lịch tối giản của trang phục. Bộ suit mang tinh thần cổ điển được '
                 'tái diễn giải bằng nét thanh lịch đương đại, cân bằng giữa tính thẩm mỹ, sự thoải mái và công năng '
                 'trong thiết kế.\n'
                 'Mã sản phẩm: RAPZ15P3B0W3300 / 814121979\n'
                 'Áo blazer:\n'
                 '* Phom dáng thoải mái (Relaxed fit).\n'
                 '* Áo hai hàng khuy (Double-breasted).\n'
                 '* Áo blazer cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ.\n'
                 '* Đường khâu thủ công tại phần nách tay và viền lớp lót.\n'
                 '* Một túi ngực.\n'
                 '* Hai túi nắp.\n'
                 '* Chiều dài áo: 75 cm.\n'
                 '* Chiều rộng vai: 47,5 cm.\n'
                 'Quần:\n'
                 '* Phom quần Theta.\n'
                 '* Đai luồn thắt lưng cổ điển.\n'
                 '* Ly quần mở.\n'
                 '* Vòng eo: 45 cm.\n'
                 '* Vòng đùi: 35,5 cm.\n'
                 '* Chiều rộng ống quần: 19 cm, đo trên size 50.\n'
                 'Chất liệu: 100% len.\n'
                 'Xuất xứ: Việt Nam',
  'price': 11500000,
  'stock': '50:1, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Be',
              'hex': '#807158',
              'group': 'Nâu',
              'images': [['images/products/suit-plume-be-hai-hang-khuy-1.webp',
                          'Bộ suit màu be hai hàng khuy, ve nhọn, khuy sáng màu'],
                         ['images/products/suit-plume-be-hai-hang-khuy-2.webp',
                          'Cận ve nhọn và hàng khuy của suit màu be'],
                         ['images/products/suit-plume-be-hai-hang-khuy-quan.webp',
                          'Cận cạp quần màu be: đai cài khuy, ly quần và túi chéo khâu tay']]}]},
 {'category': 'suits',
  'order': 4,
  'name': 'Suit Plume Iride Màu Nâu Đậm, Len và Lụa',
  'slug': 'suit-plume-nau-dam-len-lua',
  'code': 'RA9U1WPDA372400',
  'description': 'Bộ suit Plume bằng chất liệu len và lụa Iride màu nâu sẫm, có phom dáng thoải mái (relaxed fit). Áo '
                 'blazer được thiết kế theo cấu trúc phi định hình (deconstructed), hoàn toàn không có lớp lót, với '
                 'phần đệm vai rất nhẹ nhằm tăng độ mềm mại, độ rủ tự nhiên và sự thoải mái khi mặc. Hai đường xẻ phía '
                 'sau hỗ trợ cử động linh hoạt, trong khi các đường khâu thủ công dọc phần nách tay và viền lớp lót '
                 'thể hiện kỹ thuật may đo tinh tế. Quần được thiết kế trên nền phom Theta, với đai luồn thắt lưng cổ '
                 'điển và ly quần mở, tạo nên đường nét gọn gàng, hiện đại, hài hòa với cấu trúc phóng khoáng của áo '
                 'blazer.\n'
                 'Vải Iride nổi bật với sự phối sắc tinh tế, được tạo nên từ các sợi có màu sắc tương phản đan xen, '
                 'tạo ra những sắc độ nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi bật vẻ đẹp của '
                 'chất liệu mà vẫn giữ được sự thanh lịch tối giản của trang phục.\n'
                 'Mã sản phẩm: RA9U1WPDA372400 / 814102424\n'
                 'Áo blazer:\n'
                 '* Phom dáng thoải mái (Relaxed fit).\n'
                 '* Áo blazer cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ.\n'
                 '* Đường khâu thủ công tại phần nách tay và viền lớp lót.\n'
                 '* Một túi ngực.\n'
                 '* Hai túi nắp.\n'
                 '* Hai đường xẻ phía sau.\n'
                 '* Không có lớp lót (Unlined).\n'
                 '* Chiều rộng vai: 47,5 cm.\n'
                 '* Chiều dài áo: 75 cm, đo trên size 50.\n'
                 'Quần:\n'
                 '* Phom quần Theta.\n'
                 '* Đai luồn thắt lưng cổ điển.\n'
                 '* Ly quần mở (Open pleats).\n'
                 '* Vòng eo: 45 cm.\n'
                 '* Vòng đùi: 35,5 cm.\n'
                 '* Chiều rộng ống quần: 19 cm, đo trên size 50.\n'
                 'Chất liệu:\n'
                 '* 90% len.\n'
                 '* 10% lụa.\n'
                 'Xuất xứ: Việt Nam',
  'price': 13900000,
  'stock': '48:1, 50:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Nâu đậm',
              'hex': '#3c302d',
              'group': 'Nâu',
              'images': [['images/products/suit-plume-nau-dam-len-lua-1.webp', 'Bộ suit nâu đậm len pha lụa, hai khuy'],
                         ['images/products/suit-plume-nau-dam-len-lua-2.webp',
                          'Cận ve áo và túi ngực của suit nâu đậm'],
                         ['images/products/suit-plume-nau-dam-len-lua-quan.webp',
                          'Quần suit nâu đậm len pha lụa, ly quần mở, nhìn từ phía trước']]}]},
 {'category': 'suits',
  'order': 5,
  'name': 'Suit Brunico xám vân sharkskin len Escorial',
  'slug': 'suit-brunico-xam-sharkskin',
  'code': 'RA008VO2A771300',
  'description': 'Bộ suit Brunico bằng len Escorial màu xám, họa tiết sharkskin (vân dệt xương cá mịn/hiệu ứng bề mặt '
                 'đan chéo), có phom dáng tiêu chuẩn (regular fit). Áo blazer được lót toàn bộ, nổi bật với ve chữ K '
                 '(notch lapels), cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động và hai đường xẻ phía '
                 'sau, kết hợp giữa phom dáng chỉn chu và sự thoải mái khi mặc. Quần được thiết kế với đai luồn thắt '
                 'lưng, túi bên và hai túi sau dạng viền có cài khuy.\n'
                 'Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật '
                 'hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\n'
                 'Mã sản phẩm: RA008VO2A771300 / 814138138\n'
                 'Áo blazer:\n'
                 '* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử '
                 'động.\n'
                 '* Lót toàn bộ thân áo.\n'
                 '* Ve chữ K (Notch lapels).\n'
                 '* Hai đường xẻ phía sau.\n'
                 '* Một túi ngực.\n'
                 '* Hai túi nắp.\n'
                 '* Hai túi trong dạng viền.\n'
                 '* Một túi trong có cài khuy.\n'
                 '* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n'
                 '* Chiều dài áo: 76 cm.\n'
                 '* Chiều rộng vai: 46,4 cm.\n'
                 '* Chiều dài tay áo: 65 cm, đo trên size 50.\n'
                 'Quần:\n'
                 '* Hai túi bên dạng xéo.\n'
                 '* Hai túi sau có cài khuy.\n'
                 '* Đai luồn thắt lưng.\n'
                 '* Vòng eo: 44 cm.\n'
                 '* Vòng đùi: 34,5 cm.\n'
                 '* Chiều rộng ống quần: 20 cm, đo trên size 50.\n'
                 'Chất liệu: 100% len Escorial.\n'
                 'Xuất xứ: Việt Nam',
  'price': 14500000,
  'stock': '48:1, 50:2, 54:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xám',
              'hex': '#5a595a',
              'group': 'Xám',
              'images': [['images/products/suit-brunico-xam-sharkskin-1.webp', 'Bộ suit xám vân sharkskin, hai khuy'],
                         ['images/products/suit-brunico-xam-sharkskin-2.webp', 'Cận ve áo và túi ngực của suit xám'],
                         ['images/products/suit-brunico-xam-sharkskin-quan.webp',
                          'Quần suit xám sharkskin nhìn từ phía sau, túi sau cài khuy']]}]},
 {'category': 'suits',
  'order': 6,
  'name': "Suit Brunico xám than vân xương cá Super 150's wool",
  'slug': 'suit-brunico-xam-than-xuong-ca',
  'code': 'RA0034PBA291100',
  'description': "Bộ suit Brunico bằng vải len Super 150's màu xám than (charcoal grey), họa tiết xương cá "
                 '(herringbone), có phom dáng tiêu chuẩn (regular fit). Áo blazer được lót toàn bộ, nổi bật với ve chữ '
                 'K (notch lapels), cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động và hai đường xẻ phía '
                 'sau. Quần được thiết kế với đai luồn thắt lưng, hai túi bên và hai túi sau dạng viền có cài khuy.\n'
                 'Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật '
                 'hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\n'
                 'Mã sản phẩm: RA0034PBA291100 / 813656410\n'
                 'Áo blazer:\n'
                 '* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử '
                 'động.\n'
                 '* Lót toàn bộ thân áo.\n'
                 '* Ve chữ K (Notch lapels).\n'
                 '* Hai đường xẻ phía sau.\n'
                 '* Một túi ngực.\n'
                 '* Hai túi nắp.\n'
                 '* Hai túi trong dạng viền.\n'
                 '* Một túi trong có cài khuy.\n'
                 '* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n'
                 '* Chiều dài áo: 76 cm.\n'
                 '* Chiều rộng vai: 46,4 cm.\n'
                 '* Chiều dài tay áo: 65 cm, đo trên size 50.\n'
                 'Quần:\n'
                 '* Hai túi bên dạng xéo.\n'
                 '* Hai túi sau có cài khuy.\n'
                 '* Đai luồn thắt lưng.\n'
                 '* Vòng eo: 44 cm.\n'
                 '* Vòng đùi: 34,5 cm.\n'
                 '* Chiều rộng ống quần: 20 cm, đo trên size 50.\n'
                 'Chất liệu: 100% len.\n'
                 'Xuất xứ: Việt Nam',
  'price': 10900000,
  'stock': '46:1, 48:1, 50:1, 52:1, 54:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xám than',
              'hex': '#26282c',
              'group': 'Đen',
              'images': [['images/products/suit-brunico-xam-than-xuong-ca-1.webp',
                          'Bộ suit xám than vân xương cá, hai khuy'],
                         ['images/products/suit-brunico-xam-than-xuong-ca-2.webp',
                          'Cận ve áo và túi ngực của suit xám than'],
                         ['images/products/suit-brunico-xam-than-xuong-ca-quan.webp',
                          'Quần suit xám than xương cá nhìn từ phía sau']]}]},
 {'category': 'suits',
  'order': 7,
  'name': "Suit Brunico Essential Màu Xanh Midnight, Vải Gabardine Len Super 160's",
  'slug': 'suit-brunico-essential-xanh-midnight',
  'code': 'RA000LP5AMJ0000',
  'description': 'Bộ suit Brunico Essential bằng vải len Super 160’s màu xanh midnight (xanh navy đậm), nổi bật với ve '
                 'chữ K (notch lapels), thiết kế hai khuy, hai túi nắp và hai đường xẻ phía sau. Ra mắt từ năm 2010, '
                 'Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và kỹ thuật chế tác '
                 'hoàn toàn thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\n'
                 'Mã sản phẩm: RA000LP5AMJ0000 / 807350588\n'
                 'Áo blazer:\n'
                 '* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử '
                 'động (eased armhole construction).\n'
                 '* Lót toàn bộ thân áo.\n'
                 '* Hai đường xẻ phía sau.\n'
                 '* Chiều dài áo: 76 cm.\n'
                 '* Chiều rộng vai: 46,4 cm.\n'
                 '* Chiều dài tay áo: 65 cm, đo trên size 50.\n'
                 'Chất liệu: 100% len Super 160’s.\n'
                 'Xuất xứ: Việt Nam',
  'price': 9900000,
  'stock': '48:2, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh midnight',
              'hex': '#1c1f2e',
              'group': 'Xanh dương',
              'images': [['images/products/suit-brunico-essential-xanh-midnight-1.webp',
                          'Bộ suit xanh midnight trơn vải gabardine, hai khuy'],
                         ['images/products/suit-brunico-essential-xanh-midnight-quan.webp',
                          'Quần suit xanh midnight trơn nhìn từ phía sau, gấu lật']]}]},
 {'category': 'suits',
  'order': 8,
  'name': "Suit Brunico Kẻ Ô Cửa Sổ Màu Xám, Len Super 160's và Lụa",
  'slug': 'suit-brunico-xam-ke-o-cua-so',
  'code': 'RA005UOCA391400',
  'description': "Bộ suit Brunico bằng vải len Super 160's pha lụa, màu xám họa tiết ô cửa sổ (window pane). Áo blazer "
                 'được lót toàn bộ, có phom dáng tiêu chuẩn (regular fit) với cấu trúc nách áo được thiết kế tạo sự '
                 'thoải mái khi cử động, ve chữ K (notch lapels) và hai đường xẻ phía sau. Áo gồm một túi ngực, hai '
                 'túi nắp, hai túi trong dạng viền và một túi trong có cài khuy, cùng các đường khâu thủ công tại ve '
                 'áo, túi và viền lớp lót. Quần được thiết kế với hai túi bên dạng xéo, hai túi sau có cài khuy và đai '
                 'luồn thắt lưng.\n'
                 'Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật '
                 'chế tác hoàn toàn thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\n'
                 'Mã sản phẩm: RA005UOCA391400 / 813546846\n'
                 'Áo blazer:\n'
                 '* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử '
                 'động.\n'
                 '* Lót toàn bộ thân áo.\n'
                 '* Ve chữ K (Notch lapels).\n'
                 '* Hai đường xẻ phía sau.\n'
                 '* Một túi ngực.\n'
                 '* Hai túi nắp.\n'
                 '* Hai túi trong dạng viền.\n'
                 '* Một túi trong có cài khuy.\n'
                 '* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n'
                 '* Chiều dài áo: 76 cm.\n'
                 '* Chiều rộng vai: 46,4 cm.\n'
                 '* Chiều dài tay áo: 65 cm.\n'
                 'Quần:\n'
                 '* Hai túi bên dạng xéo.\n'
                 '* Hai túi sau có cài khuy.\n'
                 '* Đai luồn thắt lưng.\n'
                 '* Vòng eo: 44 cm.\n'
                 '* Vòng đùi: 34,5 cm.\n'
                 '* Chiều rộng ống quần: 20 cm.\n'
                 'Chất liệu:\n'
                 '* 83% len.\n'
                 '* 17% lụa.\n'
                 'Xuất xứ: Việt Nam',
  'price': 13500000,
  'stock': '50:1, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xám kẻ ô',
              'hex': '#55574f',
              'group': 'Xám',
              'images': [['images/products/suit-brunico-xam-ke-o-cua-so-1.webp', 'Bộ suit xám kẻ ô cửa sổ, hai khuy'],
                         ['images/products/suit-brunico-xam-ke-o-cua-so-quan.webp',
                          'Quần suit xám kẻ ô cửa sổ nhìn từ phía sau']]}]},
 {'category': 'suits',
  'order': 9,
  'name': 'Suit Brunico Xanh Navy Kẻ Carô, Len Escorial',
  'slug': 'suit-brunico-navy-ke-caro',
  'code': 'RA001CPCA094100',
  'description': 'Bộ suit Brunico bằng len Escorial màu xanh navy họa tiết kẻ ô (checked). Áo blazer được lót toàn bộ, '
                 'có phom dáng tiêu chuẩn (regular fit) với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử '
                 'động, ve chữ K (notch lapels) và hai đường xẻ phía sau. Áo gồm một túi ngực, hai túi nắp, hai túi '
                 'trong dạng viền và một túi trong có cài khuy. Quần được thiết kế với hai túi bên dạng xéo, hai túi '
                 'sau có cài khuy và đai luồn thắt lưng.\n'
                 'Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và '
                 'kỹ thuật chế tác thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của thương hiệu.\n'
                 'Mã sản phẩm: RA001CPCA094100 / 813741984\n'
                 'Áo blazer:\n'
                 '* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử '
                 'động.\n'
                 '* Lót toàn bộ thân áo.\n'
                 '* Ve chữ K (Notch lapels).\n'
                 '* Hai đường xẻ phía sau.\n'
                 '* Một túi ngực.\n'
                 '* Hai túi nắp.\n'
                 '* Hai túi trong dạng viền.\n'
                 '* Một túi trong có cài khuy.\n'
                 '* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n'
                 '* Chiều dài áo: 76 cm.\n'
                 '* Chiều rộng vai: 46,4 cm.\n'
                 '* Chiều dài tay áo: 65 cm, đo trên size 50.\n'
                 'Quần:\n'
                 '* Hai túi bên dạng xéo.\n'
                 '* Hai túi sau có cài khuy.\n'
                 '* Đai luồn thắt lưng.\n'
                 '* Vòng eo: 44 cm.\n'
                 '* Vòng đùi: 34,5 cm.\n'
                 '* Chiều rộng ống quần: 20 cm, đo trên size 50.\n'
                 'Chất liệu: 100% len Escorial.\n'
                 'Xuất xứ: Việt Nam.',
  'price': 14900000,
  'stock': '48:1, 50:1, 56:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Navy kẻ carô',
              'hex': '#262838',
              'group': 'Xanh dương',
              'images': [['images/products/suit-brunico-navy-ke-caro-1.webp', 'Bộ suit xanh navy kẻ carô, hai khuy'],
                         ['images/products/suit-brunico-navy-ke-caro-quan.webp',
                          'Quần suit xanh navy kẻ carô nhìn từ phía sau, gấu lật']]}]},
 {'category': 'suits',
  'order': 10,
  'name': "Bộ Suit Nam Brunico Len Super 210's Màu Xanh Navy Kẻ Sọc Dọc",
  'slug': 'suit-brunico-navy-soc-doc-210',
  'code': 'RA001CPBA684100',
  'description': "Bộ suit nam Brunico bằng len Super 210's màu xanh navy kẻ sọc dọc. Thiết kế ve áo chữ K, hai khuy "
                 'cài, túi nắp hai bên và hai đường xẻ phía sau. Ra mắt năm 2010, Brunico đã trở thành một trong những '
                 'dòng suit đặc trưng của Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may đo hoàn toàn thủ công, '
                 "sản phẩm thể hiện tinh hoa may đo của thương hiệu. Chất liệu len Super 210's có sợi len siêu mảnh, "
                 'mang lại bề mặt vải mềm mại và tinh tế.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RA001CPBA684100\n'
                 '* Mã tham chiếu: 813306084\n'
                 '* Phom dáng: Brioni Iconic Fit, Regular Fit\n'
                 '* Cấu trúc vai: Nách áo được xử lý tạo độ thoải mái\n'
                 '* Lớp lót: Toàn phần\n'
                 '* Đường xẻ: Hai đường xẻ phía sau\n'
                 '* Chiều dài áo: 76 cm\n'
                 '* Ống quần: 20 cm (đo trên size 50)\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 19900000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#1c2233',
              'group': 'Xanh dương',
              'images': [['images/products/suit-brunico-navy-soc-doc-210-1.webp',
                          'Bộ suit Brunico xanh navy kẻ sọc dọc, ve chữ K, hai khuy'],
                         ['images/products/suit-brunico-navy-soc-doc-210-quan.webp',
                          'Quần suit xanh navy kẻ sọc dọc, mặt trước']]}]},
 {'category': 'suits',
  'order': 11,
  'name': "Bộ Suit Nam Brunico Len Super 160's Màu Đen Cổ Điển",
  'slug': 'suit-brunico-den-160',
  'code': 'RA000MP5ANA0000',
  'description': "Bộ suit nam Brunico bằng len Super 160's màu đen, thiết kế ve áo chữ K, hai khuy cài, túi nắp hai "
                 'bên và hai đường xẻ phía sau. Ra mắt năm 2010, dòng Brunico đã trở thành thiết kế đặc trưng của '
                 'Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may hoàn toàn thủ công, sản phẩm thể hiện tinh hoa '
                 'nghệ thuật may đo của thương hiệu.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RA000MP5ANA0000\n'
                 '* Mã tham chiếu: 807350591\n'
                 '* Phom dáng: Regular Fit, cấu trúc nách áo tạo sự thoải mái\n'
                 '* Lớp lót: Toàn phần\n'
                 '* Đường xẻ: Hai đường xẻ phía sau\n'
                 '* Chiều dài áo: 76 cm\n'
                 '* Vai áo: 46,4 cm\n'
                 '* Chiều dài tay áo: 65 cm (đo trên size 50)\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 14900000,
  'stock': '46:1, 48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Đen',
              'hex': '#141414',
              'group': 'Đen',
              'images': [['images/products/suit-brunico-den-160-1.webp',
                          'Bộ suit Brunico đen, ve chữ K, hai khuy, túi nắp'],
                         ['images/products/suit-brunico-den-160-quan.webp',
                          'Quần suit đen nhìn từ phía sau, túi sau cài khuy, gấu lật']]}]},
 {'category': 'suits',
  'order': 12,
  'name': "Bộ Suit Nam Brunico Len Super 150's Họa Tiết Xương Cá Màu Xanh Navy",
  'slug': 'suit-brunico-navy-xuong-ca-150',
  'code': 'RA005DPBA294100',
  'description': "Bộ suit nam Brunico bằng len Super 150's màu xanh navy, họa tiết xương cá. Thiết kế ve áo chữ K, hai "
                 'khuy cài, túi nắp hai bên và hai đường xẻ phía sau. Ra mắt năm 2010, dòng Brunico đã trở thành thiết '
                 'kế đặc trưng của Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may hoàn toàn thủ công, sản phẩm thể '
                 'hiện tinh hoa nghệ thuật may đo của thương hiệu.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RA005DPBA294100\n'
                 '* Mã tham chiếu: 813307020\n'
                 '* Phom dáng: Brioni Iconic Fit, Regular Fit\n'
                 '* Cấu trúc nách áo: Tạo độ thoải mái khi vận động\n'
                 '* Lớp lót: Toàn phần\n'
                 '* Đường xẻ: Hai đường xẻ phía sau\n'
                 '* Chiều dài áo: 76 cm\n'
                 '* Ống quần: 20 cm (đo trên size 50)\n'
                 '* Nguồn gốc len: 100% len từ các nguồn được xác minh, đáp ứng tiêu chuẩn môi trường và xã hội cao '
                 'hơn.\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 15900000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#25335c',
              'group': 'Xanh dương',
              'images': [['images/products/suit-brunico-navy-xuong-ca-150-1.webp',
                          'Bộ suit Brunico xanh navy họa tiết xương cá, ve chữ K, hai khuy'],
                         ['images/products/suit-brunico-navy-xuong-ca-150-quan.webp',
                          'Quần suit xanh navy xương cá nhìn từ phía sau, túi sau cài khuy']]}]},
 {'category': 'weddings',
  'order': 0,
  'name': "Áo blazer Virgilio màu trắng bằng len Barathea Super 160's",
  'slug': 'blazer-virgilio-trang-barathea',
  'code': 'REQV0MP6A0M9000',
  'description': "Áo blazer Virgilio màu trắng được chế tác từ vải len Barathea Super 160's, nổi bật với ve áo nhọn "
                 '(peak lapel), túi áo và nút áo bằng lụa tương phản. Thiết kế được lót hoàn toàn bên trong, thể hiện '
                 'những chi tiết đặc trưng của dòng blazer dành cho trang phục dạ tiệc. Sự kết hợp giữa nét thanh lịch '
                 'cổ điển và những chi tiết hiện đại tạo nên phong cách tinh tế cho mẫu áo.\n'
                 'Được đặt tên theo nhà thơ La Mã cổ đại, mẫu blazer Virgilio đánh dấu kỷ niệm 75 năm thành lập '
                 'Maison, tôn vinh tay nghề chế tác và giá trị thẩm mỹ vượt thời gian.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: REQV0MP6A0M9000\n'
                 '* Mã tham chiếu: 814337781\n'
                 '* Ve áo nhọn (Peak lapels)\n'
                 '* Ve áo, túi áo và nút áo bằng lụa tương phản\n'
                 '* 1 túi ngực\n'
                 '* 2 túi ngoài viền bằng lụa (jet silk pockets)\n'
                 '* 2 túi dọc bên trong\n'
                 '* 2 đường xẻ phía sau\n'
                 '* Lót toàn bộ bên trong\n'
                 '* Chiều dài áo: 76 cm\n'
                 '* Khoảng cách giữa hai điểm vai: 46,4 cm, đo trên size 50\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 16900000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Trắng ngà',
              'hex': '#f1ede2',
              'group': 'Trắng',
              'images': [['images/products/blazer-virgilio-trang-barathea-1.webp',
                          'Áo blazer Virgilio trắng ngà, ve nhọn bằng lụa, một khuy'],
                         ['images/products/blazer-virgilio-trang-barathea-2.webp',
                          'Người mẫu mặc blazer Virgilio trắng với quần đen và nơ đen']]}]},
 {'category': 'weddings',
  'order': 1,
  'name': 'Suit Brunico màu xanh navy bằng len họa tiết Glen Plaid',
  'slug': 'suit-brunico-navy-glen-plaid',
  'code': 'RA000MOEA514100',
  'description': 'Bộ suit Brunico màu xanh navy họa tiết Glen Plaid bằng len, với phom dáng regular fit. Áo khoác được '
                 'lót toàn bộ bên trong, thiết kế ve áo notch lapel và hai đường xẻ phía sau. Quần có thiết kế mặt '
                 'trước phẳng, kết hợp phom ống thẳng. Sự kết hợp giữa kỹ thuật may đo cổ điển và họa tiết Glen Plaid '
                 'tinh tế tạo nên vẻ thanh lịch, chỉn chu cho trang phục formal.\n'
                 'Mã sản phẩm: RA000MOEA514100\n'
                 'Mã tham chiếu: 814295515\n'
                 'Áo khoác (Jacket)\n'
                 '* Phom Brioni Iconic\n'
                 '* Ve áo notch lapel (ve chữ V)\n'
                 '* 1 túi ngực\n'
                 '* 2 túi ngoài có nắp\n'
                 '* Lót toàn bộ bên trong\n'
                 '* 2 đường xẻ phía sau\n'
                 '* Chiều dài áo: 76 cm\n'
                 '* Khoảng cách giữa hai điểm vai: 46,4 cm, đo trên size 50\n'
                 'Quần (Trousers)\n'
                 '* Đai luồn thắt lưng\n'
                 '* Ly quần mở (Opened pinces)\n'
                 '* Vòng eo: 44 cm\n'
                 '* Vòng đùi: 34,5 cm\n'
                 '* Rộng ống: 20 cm, đo trên size 50\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 14500000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#2c3e5c',
              'group': 'Xanh dương',
              'images': [['images/products/suit-brunico-navy-glen-plaid-1.webp',
                          'Bộ suit Brunico xanh navy họa tiết Glen Plaid, ve chữ V, hai khuy'],
                         ['images/products/suit-brunico-navy-glen-plaid-2.webp',
                          'Quần suit xanh navy nhìn từ phía sau, túi sau cài khuy']]}]},
 {'category': 'weddings',
  'order': 2,
  'name': 'Blazer Virgilio màu Bordeaux bằng nhung cotton',
  'slug': 'blazer-virgilio-bordeaux-nhung',
  'code': 'RGGB1COA0256100',
  'description': 'Áo blazer Virgilio màu đỏ Bordeaux bằng nhung cotton. Thiết kế blazer một hàng khuy với ve áo nhọn '
                 '(peak lapels), 1 túi ngực, 2 túi ngoài dạng viền và 2 túi bên trong, trong đó 1 túi có khóa cài nút. '
                 'Hai đường xẻ phía sau tạo sự thoải mái khi vận động. Các nút bọc vải tinh tế ở thân áo và cổ tay, '
                 'cùng đường chỉ may trang trí trên viền lớp lót, ve áo và cổ tay, hoàn thiện vẻ thanh lịch và sang '
                 'trọng của thiết kế. Mẫu blazer lý tưởng khi kết hợp cùng áo sơ mi và nơ cổ (bow tie) trong những dịp '
                 'trang trọng.\n'
                 'Mã sản phẩm: RGGB1COA0256100\n'
                 'Mã tham chiếu: 813588463\n'
                 'Thông tin sản phẩm\n'
                 '* Dòng Virgilio Base\n'
                 '* Blazer một hàng khuy (Single-breasted)\n'
                 '* Ve áo nhọn (Peak lapels)\n'
                 '* Nút bọc vải ở thân trước và cổ tay\n'
                 '* 1 túi ngực\n'
                 '* 2 túi ngoài dạng viền (jet pockets)\n'
                 '* 2 túi bên trong, trong đó 1 túi có khóa cài nút\n'
                 '* 2 đường xẻ phía sau\n'
                 '* Đường chỉ may trang trí trên viền lớp lót, ve áo và cổ tay\n'
                 '* Chiều dài áo: 76 cm\n'
                 '* Ngang vai: 46,4 cm\n'
                 '* Nửa vòng eo: 50,5 cm, đo trên size 50\n'
                 'Chất liệu: 100% cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 13900000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Bordeaux',
              'hex': '#4a1820',
              'group': 'Tím',
              'images': [['images/products/blazer-virgilio-bordeaux-nhung-1.webp',
                          'Blazer Virgilio nhung cotton màu Bordeaux, ve nhọn, một khuy'],
                         ['images/products/blazer-virgilio-bordeaux-nhung-2.webp',
                          'Cận khuy bọc nhung và ve áo của blazer Bordeaux']]}]},
 {'category': 'weddings',
  'order': 3,
  'name': "Tuxedo màu đen bằng len Barathea Super 160's",
  'slug': 'tuxedo-den-barathea-ve-sam',
  'code': 'RT051SP6A0M0000',
  'description': "Bộ tuxedo màu đen bằng len Barathea Super 160's, là biểu tượng của phong cách trang phục dạ tiệc "
                 'thanh lịch và tinh tế. Áo blazer nổi bật với thiết kế ve cổ sam (shawl lapel) bằng lụa, kết hợp cùng '
                 'các nút bọc vải đồng điệu ở thân trước và cổ tay. Thiết kế hoàn thiện với 1 túi ngực và 2 túi ngoài '
                 'dạng viền. Quần có thiết kế mặt trước phẳng, gồm 2 túi bên và 2 túi sau dạng viền có nút cài, kết '
                 'hợp dải satin chạy dọc hai bên ống quần, tôn lên nét trang trọng đặc trưng của tuxedo. Mang tinh '
                 'thần vượt thời gian của phong cách Black Tie, bộ trang phục thể hiện những chuẩn mực tinh hoa trong '
                 'nghệ thuật may đo trang phục dạ tiệc của Brioni.\n'
                 'Mã sản phẩm: RT051SP6A0M0000\n'
                 'Mã tham chiếu: 810289485\n'
                 'Áo blazer (Blazer)\n'
                 '* Ve cổ sam bằng lụa (Shawl lapels)\n'
                 '* Thiết kế một hàng khuy (Single-breasted)\n'
                 '* 1 túi ngực\n'
                 '* 2 túi ngoài dạng viền (Jet pockets)\n'
                 '* Nút bọc vải ở thân trước và cổ tay\n'
                 'Quần (Trousers)\n'
                 '* Thiết kế mặt trước phẳng (Flat front)\n'
                 '* Dải satin chạy dọc hai bên ống quần (Satin band)\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 18500000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Đen',
              'hex': '#1b1b1d',
              'group': 'Đen',
              'images': [['images/products/tuxedo-den-barathea-ve-sam-1.webp',
                          'Tuxedo đen ve cổ sam bằng lụa, một khuy bọc vải'],
                         ['images/products/tuxedo-den-barathea-ve-sam-2.webp',
                          'Quần tuxedo đen nhìn từ phía sau, dải satin dọc ống']]}]},
 {'category': 'weddings',
  'order': 4,
  'name': "Tuxedo Policleto màu đen bằng len Super 160's",
  'slug': 'tuxedo-policleto-den',
  'code': 'RT030LP6A0M0000',
  'description': "Bộ tuxedo Policleto màu đen bằng len Super 160's, thuộc bộ sưu tập Brioni Essential Wardrobe, mang "
                 'phong cách trang phục dạ tiệc cổ điển và thanh lịch. Áo khoác thiết kế một hàng hai khuy, nổi bật '
                 'với ve áo nhọn (peak lapel) phủ satin sang trọng. Quần đi kèm có phom dáng regular fit, được thiết '
                 'kế với dải satin chạy dọc hai bên ống quần và lớp lót bên trong phần cạp, mang lại sự thoải mái khi '
                 'mặc. Sự kết hợp giữa kỹ thuật may đo truyền thống và chất liệu len cao cấp tạo nên vẻ ngoài chỉn '
                 'chu, phù hợp với những dịp trang trọng.\n'
                 'Mã sản phẩm: RT030LP6A0M0000\n'
                 'Mã tham chiếu: 807718800\n'
                 'Thông tin sản phẩm\n'
                 '* Phom dáng Regular fit\n'
                 '* Áo khoác một hàng hai khuy (Single-breasted, two-button)\n'
                 '* Ve áo nhọn phủ satin (Satin peak lapels)\n'
                 '* Quần có dải satin chạy dọc hai bên ống\n'
                 '* Lót toàn bộ bên trong\n'
                 '* Phần cạp quần có lớp lót tăng sự thoải mái\n'
                 '* Chiều dài áo: 76 cm, đo trên size 50\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 17500000,
  'stock': '46:1, 48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Đen',
              'hex': '#111113',
              'group': 'Đen',
              'images': [['images/products/tuxedo-policleto-den-1.webp', 'Tuxedo Policleto đen, ve nhọn phủ satin'],
                         ['images/products/tuxedo-policleto-den-2.webp',
                          'Quần tuxedo Policleto nhìn từ phía sau, dải satin dọc ống']]}]},
 {'category': 'weddings',
  'order': 5,
  'name': "Tuxedo Policleto màu xanh midnight blue bằng len Super 160's",
  'slug': 'tuxedo-policleto-midnight',
  'code': 'RT030LO5E0K0000',
  'description': "Bộ tuxedo Policleto màu xanh midnight blue bằng len Super 160's, thuộc bộ sưu tập Brioni Essential "
                 'Wardrobe, mang phong cách trang phục dạ tiệc cổ điển và thanh lịch. Áo khoác thiết kế một hàng hai '
                 'khuy, nổi bật với ve áo nhọn phủ satin sang trọng. Quần đi kèm có phom dáng regular fit, được thiết '
                 'kế với dải satin chạy dọc hai bên ống quần và lớp lót bên trong phần cạp, mang lại sự thoải mái khi '
                 'mặc. Sắc xanh midnight blue trầm sâu kết hợp cùng những chi tiết satin tinh tế tạo nên vẻ lịch lãm, '
                 'sang trọng cho những dịp trang trọng.\n'
                 'Mã sản phẩm: RT030LO5E0K0000\n'
                 'Mã tham chiếu: 810254824\n'
                 'Thông tin sản phẩm\n'
                 '* Phom dáng Regular fit\n'
                 '* Áo khoác một hàng hai khuy (Single-breasted, two-button)\n'
                 '* Ve áo nhọn phủ satin (Satin peak lapels)\n'
                 '* Quần có dải satin chạy dọc hai bên ống\n'
                 '* Lót toàn bộ bên trong\n'
                 '* Phần cạp quần có lớp lót tăng sự thoải mái\n'
                 '* Chiều dài áo: 76 cm, đo trên size 50\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 17500000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh midnight',
              'hex': '#1c2030',
              'group': 'Xanh dương',
              'images': [['images/products/tuxedo-policleto-midnight-1.webp',
                          'Tuxedo Policleto xanh midnight, ve nhọn phủ satin đen'],
                         ['images/products/tuxedo-policleto-midnight-2.webp',
                          'Quần tuxedo xanh midnight nhìn từ phía sau, dải satin dọc ống']]}]},
 {'category': 'weddings',
  'order': 6,
  'name': 'Suit ba mảnh Brunico màu xanh navy họa tiết Windowpane',
  'slug': 'suit-ba-manh-brunico-navy-windowpane',
  'code': '',
  'description': 'Bộ suit ba mảnh Brunico màu xanh navy họa tiết Windowpane, gồm áo khoác, áo gile và quần cùng chất '
                 'vải. Họa tiết kẻ ô Windowpane chìm trên nền navy sẫm mang lại vẻ lịch lãm, chỉn chu cho tiệc cưới và '
                 'những dịp trang trọng.\n'
                 'Áo khoác (Jacket)\n'
                 '* Ve áo notch lapel (ve chữ V)\n'
                 '* Một hàng hai khuy\n'
                 '* 1 túi ngực\n'
                 '* 2 túi ngoài có nắp\n'
                 'Áo gile (Waistcoat)\n'
                 '* Cổ chữ V, cài khuy\n'
                 'Quần (Trousers)\n'
                 '* Đai luồn thắt lưng\n'
                 '* 2 túi sau viền có nút cài\n'
                 'Xuất xứ: Việt Nam',
  'price': 16500000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#262b38',
              'group': 'Xanh dương',
              'images': [['images/products/suit-ba-manh-brunico-navy-windowpane-1.webp',
                          'Suit ba mảnh xanh navy kẻ Windowpane, áo vest và gile'],
                         ['images/products/suit-ba-manh-brunico-navy-windowpane-2.webp',
                          'Quần suit xanh navy Windowpane nhìn từ phía sau']]}]},
 {'category': 'weddings',
  'order': 7,
  'name': "Suit Lipari màu nâu bằng len Super 160's (Double-breasted)",
  'slug': 'suit-lipari-nau-hai-hang-khuy',
  'code': 'RA010RODA092500',
  'description': "Bộ suit Lipari màu nâu bằng len Super 160's, thiết kế hai hàng khuy với họa tiết Glen Plaid đồng "
                 'tông tinh tế. Sở hữu gam màu nâu trầm mang sắc thái thanh lịch, bộ suit được lót hoàn toàn bên '
                 'trong, kết hợp phom dáng regular fit cùng cấu trúc vòng nách được điều chỉnh nhằm tăng sự thoải mái '
                 'và linh hoạt khi vận động.\n'
                 'Áo khoác nổi bật với thiết kế hai hàng khuy, ve áo nhọn (peak lapel), hai túi đắp phía trước, một '
                 'túi ngực và hai đường xẻ bên hông. Quần đi kèm có hai túi xéo hai bên, hai túi sau có nút cài và đai '
                 'luồn thắt lưng. Sự kết hợp giữa kỹ thuật may đo cổ điển và những đường nét hiện đại tạo nên tổng thể '
                 'vượt thời gian nhưng vẫn mang tinh thần đương đại.\n'
                 'Mã sản phẩm: RA010RODA092500\n'
                 'Mã tham chiếu: 813950262\n'
                 'Áo khoác (Jacket)\n'
                 '* Thiết kế hai hàng khuy (Double-breasted)\n'
                 '* Phom dáng Regular fit với cấu trúc vòng nách được điều chỉnh tăng sự thoải mái\n'
                 '* 2 túi đắp phía trước (Patch pockets)\n'
                 '* Ve áo nhọn (Peak lapels)\n'
                 '* 1 túi ngực\n'
                 '* 2 đường xẻ bên hông\n'
                 '* Lót toàn bộ bên trong\n'
                 '* Khoảng cách giữa hai điểm vai: 46,4 cm\n'
                 '* Chiều dài tay áo: 65 cm\n'
                 '* Chiều dài áo: 76 cm, đo trên size 50\n'
                 'Quần (Trousers)\n'
                 '* Đai luồn thắt lưng\n'
                 '* 2 túi bên hông\n'
                 '* 2 túi sau có nút cài\n'
                 '* Rộng ống: 20 cm\n'
                 '* Vòng đùi: 34,5 cm\n'
                 '* Vòng eo: 44 cm, đo trên size 50\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 15900000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Nâu',
              'hex': '#3b2a24',
              'group': 'Nâu',
              'images': [['images/products/suit-lipari-nau-hai-hang-khuy-1.webp',
                          'Suit Lipari nâu hai hàng khuy, ve nhọn'],
                         ['images/products/suit-lipari-nau-hai-hang-khuy-2.webp',
                          'Quần suit Lipari nâu nhìn nghiêng phía trước, có ly']]}]},
 {'category': 'weddings',
  'order': 8,
  'name': 'Suit Lipari màu xanh navy bằng len dệt Twill (Double-breasted)',
  'slug': 'suit-lipari-navy-twill',
  'code': 'RA010LP5AMJ0000',
  'description': 'Bộ suit Lipari màu xanh navy bằng len dệt Twill, thiết kế hai hàng khuy. Bộ suit được lót hoàn toàn '
                 'bên trong, sở hữu phom dáng regular fit mang lại vẻ ngoài chỉn chu và thoải mái. Áo khoác nổi bật '
                 'với ve áo nhọn (peak lapel), cấu trúc vòng nách được điều chỉnh nhằm tăng sự linh hoạt khi vận động '
                 'và hai đường xẻ phía sau. Quần đi kèm được hoàn thiện với đai luồn thắt lưng và các túi xéo hai bên. '
                 'Sự kết hợp giữa kỹ thuật may đo cổ điển và chất liệu len dệt Twill tạo nên phong cách thanh lịch, '
                 'phù hợp với nhiều dịp trang trọng.\n'
                 'Mã sản phẩm: RA010LP5AMJ0000\n'
                 'Mã tham chiếu: 814159496\n'
                 'Áo khoác (Blazer)\n'
                 '* Phom dáng Regular fit\n'
                 '* Thiết kế hai hàng khuy (Double-breasted)\n'
                 '* Ve áo nhọn (Peak lapels)\n'
                 '* 1 túi ngực\n'
                 '* 2 túi ngoài có nắp (Flap pockets)\n'
                 '* 2 đường xẻ phía sau\n'
                 '* Lót toàn bộ bên trong\n'
                 'Quần (Trousers)\n'
                 '* Phần cạp kéo dài, đóng bằng nút cài (Extended waistband with button closure)\n'
                 '* Đai luồn thắt lưng\n'
                 '* 2 túi bên hông\n'
                 '* 2 túi sau dạng viền có nút cài\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 15500000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#24263a',
              'group': 'Xanh dương',
              'images': [['images/products/suit-lipari-navy-twill-1.webp',
                          'Suit Lipari xanh navy hai hàng khuy, ve nhọn'],
                         ['images/products/suit-lipari-navy-twill-2.webp',
                          'Quần suit Lipari xanh navy nhìn từ phía sau, túi sau cài khuy']]}]},
 {'category': 'weddings',
  'order': 9,
  'name': "Suit Nam Brunico Len Super 210's Màu Xanh Navy Họa Tiết Kẻ Ô Windowpane",
  'slug': 'suit-brunico-navy-windowpane-210',
  'code': 'RA000RODA064100',
  'description': "Suit Brunico xanh navy họa tiết kẻ ô Windowpane bằng len Super 210's. Bộ suit được lót toàn bộ bên "
                 'trong, sở hữu phom dáng regular fit cùng cấu trúc vòng nách được điều chỉnh để tăng sự thoải mái khi '
                 'vận động. Áo khoác nổi bật với ve áo chữ K (notch lapel), hai đường xẻ phía sau và hệ thống túi được '
                 'bố trí tinh tế. Quần đi kèm có hai túi xéo bên hông, hai túi sau đóng bằng nút cài và đai luồn thắt '
                 'lưng.\n'
                 'Ra mắt từ năm 2010, Brunico đã trở thành một trong những thiết kế suit đặc trưng của Brioni. Với '
                 'phom dáng cổ điển và kỹ thuật hoàn thiện hoàn toàn bằng tay, Brunico thể hiện rõ nét sự tinh xảo '
                 'trong nghệ thuật may đo của thương hiệu.\n'
                 'Mã sản phẩm: RA000RODA064100\n'
                 'Mã tham chiếu: 813905846\n'
                 'Áo khoác (Jacket)\n'
                 '* Phom dáng Regular fit, cấu trúc vòng nách được điều chỉnh để tăng sự thoải mái\n'
                 '* Lót toàn bộ bên trong\n'
                 '* Ve áo chữ K (Notch lapels)\n'
                 '* 2 đường xẻ phía sau\n'
                 '* 1 túi ngực\n'
                 '* 2 túi ngoài có nắp (Flap pockets)\n'
                 '* 2 túi trong dạng viền (Internal jet pockets)\n'
                 '* 1 túi trong có nút cài\n'
                 '* Đường khâu thủ công tại ve áo, các túi và mép lớp lót\n'
                 '* Chiều dài áo: 76 cm\n'
                 '* Ngang vai: 46,4 cm\n'
                 '* Chiều dài tay áo: 65 cm\n'
                 'Quần (Trousers)\n'
                 '* 2 túi xéo hai bên\n'
                 '* 2 túi sau có nút cài\n'
                 '* Đai luồn thắt lưng\n'
                 '* Vòng eo: 44 cm\n'
                 '* Vòng đùi: 34,5 cm\n'
                 '* Rộng ống: 20 cm\n'
                 'Các số đo được cung cấp cho sản phẩm size 50.\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 19900000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'suit',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#262a3a',
              'group': 'Xanh dương',
              'images': [['images/products/suit-brunico-navy-windowpane-210-1.webp',
                          'Suit Brunico xanh navy kẻ ô Windowpane, ve chữ K, hai khuy']]}]},
 {'category': 'shirts',
  'order': 0,
  'name': 'Áo Sơ Mi Nam Trắng Essential Cotton Poplin Tay French Cuff',
  'slug': 'so-mi-evening-trang-french-cuff',
  'code': 'RCX00LPZ0249000',
  'description': 'Áo sơ mi evening Essential màu trắng được may từ vải cotton poplin cao cấp, thiết kế nẹp che khuy '
                 'phía trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang lại cảm giác mềm '
                 'mại, thoáng mát và nhẹ nhàng khi mặc.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCX00LPZ0249000\n'
                 '* Mã tham chiếu: 812848221\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Nẹp áo phía trước che khuy\n'
                 '* Đường may viền: 1 mm\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 3900000,
  'stock': '39:1, 40:2, 41:1, 42:1',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Trắng',
              'hex': '#f6f5f1',
              'group': 'Trắng',
              'images': [['images/products/so-mi-evening-trang-french-cuff-1.webp',
                          'Áo sơ mi trắng gấp gọn, nẹp che khuy, cổ tay French Cuff'],
                         ['images/products/so-mi-evening-trang-french-cuff-2.webp',
                          'Người mẫu mặc áo sơ mi trắng nhìn từ phía sau, cài khuy măng sét']]}]},
 {'category': 'shirts',
  'order': 1,
  'name': 'Áo Sơ Mi Nam Evening Essential Cotton Đen Tay French Cuff',
  'slug': 'so-mi-evening-den-french-cuff',
  'code': 'RCX00LPZ0241000',
  'description': 'Áo sơ mi evening Essential màu đen được may từ chất liệu cotton poplin cao cấp, thiết kế nẹp che '
                 'khuy phía trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm '
                 'giác mềm mại, thoáng mát và nhẹ nhàng trên da.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCX00LPZ0241000\n'
                 '* Mã tham chiếu: 812848237\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Nẹp áo phía trước che khuy\n'
                 '* Đường may viền: 1 mm\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 3900000,
  'stock': '39:1, 40:1, 41:2',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Đen',
              'hex': '#151515',
              'group': 'Đen',
              'images': [['images/products/so-mi-evening-den-french-cuff-1.webp',
                          'Áo sơ mi đen gấp gọn, nẹp che khuy, cổ tay French Cuff'],
                         ['images/products/so-mi-evening-den-french-cuff-2.webp',
                          'Người mẫu mặc áo sơ mi đen nhìn từ phía sau, cài khuy măng sét']]},
             {'name': 'Xanh navy',
              'hex': '#1f2638',
              'group': 'Xanh dương',
              'images': [['images/products/so-mi-xanh-navy-1.webp', 'Áo sơ mi xanh navy gấp gọn, cổ nhọn, khuy xà cừ'],
                         ['images/products/so-mi-xanh-navy-2.webp',
                          'Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau']]}]},
 {'category': 'shirts',
  'order': 2,
  'name': 'Áo Sơ Mi Nam Evening Lụa Cao Cấp Màu Nâu Đậm',
  'slug': 'so-mi-evening-lua-nau-dam',
  'code': 'RCX00LOE41B2500',
  'description': 'Áo sơ mi evening màu nâu đậm được chế tác từ chất liệu lụa 100% cao cấp, thiết kế nẹp che khuy phía '
                 'trước cùng cổ tay French Cuff sử dụng khuy măng sét. Phom dáng Regular Fit mang đến cảm giác mềm '
                 'mại, thoáng mát và nhẹ nhàng trên da.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCX00LOE41B2500\n'
                 '* Mã tham chiếu: 814332411\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Nẹp áo phía trước che khuy\n'
                 '* Cổ tay: Thiết kế dành cho khuy măng sét\n'
                 '* Chiều cao cổ áo: 3,4 cm\n'
                 '* Độ dài đầu cổ: 7,7 cm\n'
                 '* Độ rộng cổ: 13,2 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Silk (lụa)\n'
                 'Xuất xứ: Việt Nam',
  'price': 6900000,
  'stock': '39:1, 40:1, 41:1',
  'size_type': 'shirt',
  'care': 'silk',
  'colors': [{'name': 'Nâu đậm',
              'hex': '#3a2a22',
              'group': 'Nâu',
              'images': [['images/products/so-mi-evening-lua-nau-dam-1.webp',
                          'Áo sơ mi lụa nâu đậm gấp gọn, nẹp che khuy, cổ tay French Cuff'],
                         ['images/products/so-mi-evening-lua-nau-dam-2.webp',
                          'Người mẫu mặc áo sơ mi lụa nâu đậm nhìn từ phía sau']]}]},
 {'category': 'shirts',
  'order': 3,
  'name': 'Áo Sơ Mi Nam Evening Cotton Twill Màu Nâu Đậm',
  'slug': 'so-mi-evening-twill-nau-dam',
  'code': 'RCX00LOD0012500',
  'description': 'Áo sơ mi evening màu nâu đậm được may từ chất liệu cotton twill cao cấp, thiết kế nẹp che khuy phía '
                 'trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm giác mềm mại, '
                 'thoáng mát và nhẹ nhàng khi mặc.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCX00LOD0012500\n'
                 '* Mã tham chiếu: 813985705\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Nẹp áo phía trước che khuy, khuy xà cừ ẩn\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 4200000,
  'stock': '40:2, 41:1, 42:1',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Nâu đậm',
              'hex': '#3b2b28',
              'group': 'Nâu',
              'images': [['images/products/so-mi-evening-twill-nau-dam-1.webp',
                          'Áo sơ mi cotton twill nâu đậm gấp gọn, nẹp che khuy'],
                         ['images/products/so-mi-evening-twill-nau-dam-2.webp',
                          'Cận chất vải cotton twill nâu đậm']]}]},
 {'category': 'shirts',
  'order': 4,
  'name': 'Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Da Trời Tay French Cuff',
  'slug': 'so-mi-formal-xanh-da-troi-french-cuff',
  'code': 'RCL8JYPZ0244900',
  'description': 'Áo sơ mi formal Essential màu xanh da trời được may từ chất liệu cotton poplin cao cấp, thiết kế cổ '
                 'nhọn (Point Collar) kết hợp cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm giác mềm mại, '
                 'thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCL8JYPZ0244900\n'
                 '* Mã tham chiếu: 809066728\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Kiểu cổ: Cổ nhọn (Point Collar)\n'
                 '* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)\n'
                 '* Đường may viền: 3 mm\n'
                 '* Chiều cao cổ áo: 4 cm\n'
                 '* Độ dài đầu cổ: 8 cm\n'
                 '* Độ rộng cổ: 12,5 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 3900000,
  'stock': '39:1, 40:2, 41:1, 42:1',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Xanh da trời',
              'hex': '#c9d8f0',
              'group': 'Xanh dương',
              'images': [['images/products/so-mi-formal-xanh-da-troi-french-cuff-1.webp',
                          'Áo sơ mi xanh da trời gấp gọn, cổ nhọn, cổ tay French Cuff'],
                         ['images/products/so-mi-formal-xanh-da-troi-french-cuff-2.webp',
                          'Người mẫu mặc áo sơ mi xanh da trời nhìn từ phía sau, cài khuy măng sét']]}]},
 {'category': 'shirts',
  'order': 5,
  'name': 'Áo Sơ Mi Nam Formal Essential Cotton Màu Trắng Cao Cấp',
  'slug': 'so-mi-formal-trang',
  'code': 'RCL8JSPZ0249000',
  'description': 'Áo sơ mi formal Essential màu trắng được may từ chất liệu cotton poplin cao cấp, thiết kế cổ nhọn '
                 '(Point Collar) kết hợp cổ tay bo tròn (Rounded Cuffs). Phom dáng Regular Fit mang đến cảm giác mềm '
                 'mại, thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCL8JSPZ0249000\n'
                 '* Mã tham chiếu: 809013906\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Kiểu cổ: Cổ nhọn (Point Collar)\n'
                 '* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)\n'
                 '* Đường may viền: 3 mm\n'
                 '* Chiều cao cổ áo: 4 cm\n'
                 '* Độ dài đầu cổ: 8 cm\n'
                 '* Độ rộng cổ: 12,5 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 3600000,
  'stock': '39:1, 40:2, 41:1, 42:1',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Trắng',
              'hex': '#f7f7f5',
              'group': 'Trắng',
              'images': [['images/products/so-mi-formal-trang-1.webp',
                          'Áo sơ mi trắng gấp gọn, cổ nhọn, cổ tay bo tròn'],
                         ['images/products/so-mi-formal-trang-2.webp',
                          'Người mẫu mặc áo sơ mi trắng nhìn từ phía sau']]}]},
 {'category': 'shirts',
  'order': 6,
  'name': 'Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Navy Cao Cấp',
  'slug': 'so-mi-xanh-navy',
  'code': 'RCL8IQPZ0244100',
  'description': 'Áo sơ mi formal Essential màu xanh navy được may từ chất liệu cotton poplin cao cấp, thiết kế cổ '
                 'nhọn (Point Collar) kết hợp cổ tay bo tròn (Rounded Cuffs). Phom dáng Regular Fit mang đến cảm giác '
                 'mềm mại, thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCL8IQPZ0244100\n'
                 '* Mã tham chiếu: 808812281\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Kiểu cổ: Cổ nhọn (Point Collar)\n'
                 '* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)\n'
                 '* Đường may viền: 3 mm\n'
                 '* Chiều cao cổ áo: 4 cm\n'
                 '* Độ dài đầu cổ: 8 cm\n'
                 '* Độ rộng cổ: 12,5 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 3900000,
  'stock': '39:1, 40:1, 41:2',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#1f2638',
              'group': 'Xanh dương',
              'images': [['images/products/so-mi-xanh-navy-1.webp', 'Áo sơ mi xanh navy gấp gọn, cổ nhọn, khuy xà cừ'],
                         ['images/products/so-mi-xanh-navy-2.webp',
                          'Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau']]},
             {'name': 'Đen',
              'hex': '#151515',
              'group': 'Đen',
              'images': [['images/products/so-mi-evening-den-french-cuff-1.webp',
                          'Áo sơ mi đen gấp gọn, nẹp che khuy, cổ tay French Cuff'],
                         ['images/products/so-mi-evening-den-french-cuff-2.webp',
                          'Người mẫu mặc áo sơ mi đen nhìn từ phía sau, cài khuy măng sét']]}]},
 {'category': 'shirts',
  'order': 7,
  'name': 'Áo Sơ Mi Nam Formal Cotton Chambray Màu Hồng Nhạt',
  'slug': 'so-mi-chambray-hong-nhat',
  'code': 'RCH10MPB05C5800',
  'description': 'Áo sơ mi formal màu hồng nhạt được may từ chất liệu cotton chambray 100%, thiết kế cổ Spread Collar, '
                 'cổ tay Mitered Cuffs và hàng khuy xà cừ cao cấp. Thiết kế không có nẹp khuy phía trước, mang đến vẻ '
                 'ngoài tối giản, thanh lịch và tinh tế. Phom dáng Fitted ôm vừa vặn cơ thể, đặc biệt phù hợp khi kết '
                 'hợp cùng cà vạt.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCH10MPB05C5800\n'
                 '* Mã tham chiếu: 813293684\n'
                 '* Phom dáng: Fitted\n'
                 '* Kiểu cổ: Cổ Spread Collar\n'
                 '* Kiểu cổ tay: Cổ tay Mitered Cuffs\n'
                 '* Thiết kế: Không có nẹp khuy phía trước\n'
                 '* Chiều cao cổ áo: 3,4 cm\n'
                 '* Độ dài đầu cổ: 8,2 cm\n'
                 '* Độ rộng cổ: 14 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 4200000,
  'stock': '39:1, 40:2, 41:1',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Hồng nhạt',
              'hex': '#e3d3e6',
              'group': 'Tím',
              'images': [['images/products/so-mi-chambray-hong-nhat-1.webp',
                          'Áo sơ mi chambray hồng nhạt gấp gọn, cổ Spread, khuy xà cừ'],
                         ['images/products/so-mi-chambray-hong-nhat-2.webp',
                          'Người mẫu mặc áo sơ mi hồng nhạt nhìn từ phía sau']]},
             {'name': 'Xanh navy',
              'hex': '#7d84a3',
              'group': 'Xanh dương',
              'images': [['images/products/so-mi-formal-navy-slim-fit-1.webp',
                          'Áo sơ mi xanh navy gấp gọn, cổ Spread, khuy xà cừ'],
                         ['images/products/so-mi-formal-navy-slim-fit-2.webp',
                          'Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau']]}]},
 {'category': 'shirts',
  'order': 8,
  'name': 'Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Navy Dáng Slim Fit',
  'slug': 'so-mi-formal-navy-slim-fit',
  'code': 'RCH10MPB05C4800',
  'description': 'Áo sơ mi formal Essential màu xanh navy được may từ chất liệu cotton 100% cao cấp, sử dụng nguồn '
                 'bông có chứng nhận đáp ứng các tiêu chuẩn cao hơn về môi trường và trách nhiệm xã hội. Thiết kế cổ '
                 'Spread Collar, cổ tay Mitered Cuffs cùng hàng khuy xà cừ sang trọng. Không có nẹp khuy phía trước, '
                 'tạo vẻ ngoài tối giản và tinh tế. Phom dáng Slim Fit thanh lịch, đặc biệt phù hợp khi kết hợp cùng '
                 'cà vạt.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCH10MPB05C4800\n'
                 '* Mã tham chiếu: 813293689\n'
                 '* Phom dáng: Slim Fit\n'
                 '* Kiểu cổ: Spread Collar\n'
                 '* Kiểu cổ tay: Mitered Cuffs\n'
                 '* Thiết kế: Không có nẹp khuy phía trước\n'
                 '* Đường may viền: 3 mm\n'
                 '* Chiều cao cổ áo: 3,4 cm\n'
                 '* Độ dài đầu cổ: 8,2 cm\n'
                 '* Độ rộng cổ: 14 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 4200000,
  'stock': '39:1, 40:1, 41:1, 42:1',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#7d84a3',
              'group': 'Xanh dương',
              'images': [['images/products/so-mi-formal-navy-slim-fit-1.webp',
                          'Áo sơ mi xanh navy gấp gọn, cổ Spread, khuy xà cừ'],
                         ['images/products/so-mi-formal-navy-slim-fit-2.webp',
                          'Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau']]},
             {'name': 'Hồng nhạt',
              'hex': '#e3d3e6',
              'group': 'Tím',
              'images': [['images/products/so-mi-chambray-hong-nhat-1.webp',
                          'Áo sơ mi chambray hồng nhạt gấp gọn, cổ Spread, khuy xà cừ'],
                         ['images/products/so-mi-chambray-hong-nhat-2.webp',
                          'Người mẫu mặc áo sơ mi hồng nhạt nhìn từ phía sau']]}]},
 {'category': 'shirts',
  'order': 9,
  'name': 'Áo Sơ Mi Nam Formal Cotton Màu Xanh Nhạt Cao Cấp',
  'slug': 'so-mi-fil-a-fil-xanh-nhat',
  'code': 'RCB10LOD04P4800',
  'description': 'Áo sơ mi formal màu xanh nhạt được may từ chất liệu cotton Fil-à-Fil cao cấp, với kỹ thuật dệt đan '
                 'xen các sợi chỉ khác màu, tạo nên bề mặt vải có kết cấu tinh tế và chiều sâu màu sắc độc đáo. Mang '
                 'đậm tinh thần thanh lịch hiện đại của Brioni, thiết kế dễ dàng kết hợp trong nhiều dịp từ ban ngày '
                 'đến buổi tối, góp phần hoàn thiện phong cách thời trang trang trọng và sang trọng.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RCB10LOD04P4800\n'
                 '* Mã tham chiếu: 813905747\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)\n'
                 '* Khuy áo: Khuy xà cừ (Mother of Pearl)\n'
                 '* Thiết kế: Không có nẹp khuy phía trước\n'
                 '* Chiều cao cổ áo: 3,8 cm\n'
                 '* Độ dài đầu cổ: 8,5 cm\n'
                 '* Độ rộng cổ: 14,8 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Cotton\n'
                 'Xuất xứ: Việt Nam',
  'price': 4500000,
  'stock': '40:2, 41:1, 42:1',
  'size_type': 'shirt',
  'care': '',
  'colors': [{'name': 'Xanh nhạt',
              'hex': '#5f7fb8',
              'group': 'Xanh dương',
              'images': [['images/products/so-mi-fil-a-fil-xanh-nhat-1.webp',
                          'Áo sơ mi Fil-à-Fil xanh nhạt gấp gọn, cổ Spread, khuy xà cừ'],
                         ['images/products/so-mi-fil-a-fil-xanh-nhat-2.webp',
                          'Người mẫu mặc áo sơ mi Fil-à-Fil xanh nhạt nhìn từ phía sau']]}]},
 {'category': 'trousers',
  'order': 0,
  'name': 'Quần Âu Nam Tigullio Chất Liệu Len Màu Taupe',
  'slug': 'quan-au-tigullio-taupe',
  'code': 'RPC60NOCA619696',
  'description': 'Quần âu Tigullio màu taupe được may từ chất liệu len 100% cao cấp, sở hữu phom dáng Regular Fit '
                 'thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa '
                 'quần. Với kiểu dáng linh hoạt, sản phẩm dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker, tạo '
                 'nên phong cách lịch lãm và hiện đại.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RPC60NOCA619696\n'
                 '* Mã tham chiếu: 814102603\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài\n'
                 '* Đỉa quần: Có\n'
                 '* Vòng eo: 44 cm\n'
                 '* Rộng ống quần: 20 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Wool (len)\n'
                 'Xuất xứ: Việt Nam',
  'price': 4900000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Taupe',
              'hex': '#8a7563',
              'group': 'Nâu',
              'images': [['images/products/quan-au-tigullio-taupe-1.webp', 'Quần âu Tigullio màu taupe, mặt trước'],
                         ['images/products/quan-au-tigullio-taupe-2.webp',
                          'Cận cạp và túi quần âu Tigullio màu taupe']]},
             {'name': 'Xanh navy',
              'hex': '#1d2233',
              'group': 'Xanh dương',
              'images': [['images/products/quan-au-tigullio-navy-1.webp', 'Quần âu Tigullio màu xanh navy, mặt trước'],
                         ['images/products/quan-au-tigullio-navy-2.webp',
                          'Cận cạp và túi quần âu Tigullio màu xanh navy']]}]},
 {'category': 'trousers',
  'order': 1,
  'name': 'Quần Âu Nam Tigullio Len Màu Xanh Navy',
  'slug': 'quan-au-tigullio-navy',
  'code': 'RPC60NOCA614100',
  'description': 'Quần âu Tigullio màu xanh navy được may từ chất liệu len 100% cao cấp, sở hữu phom dáng Regular Fit '
                 'thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa '
                 'quần. Với kiểu dáng linh hoạt, sản phẩm dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker, mang '
                 'đến phong cách lịch lãm và hiện đại.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RPC60NOCA614100\n'
                 '* Mã tham chiếu: 814102455\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài\n'
                 '* Đỉa quần: Có\n'
                 '* Vòng eo: 44 cm\n'
                 '* Rộng ống quần: 20 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Wool (len)\n'
                 'Xuất xứ: Việt Nam',
  'price': 4900000,
  'stock': '48:1, 50:1, 52:2',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#1d2233',
              'group': 'Xanh dương',
              'images': [['images/products/quan-au-tigullio-navy-1.webp', 'Quần âu Tigullio màu xanh navy, mặt trước'],
                         ['images/products/quan-au-tigullio-navy-2.webp',
                          'Cận cạp và túi quần âu Tigullio màu xanh navy']]},
             {'name': 'Taupe',
              'hex': '#8a7563',
              'group': 'Nâu',
              'images': [['images/products/quan-au-tigullio-taupe-1.webp', 'Quần âu Tigullio màu taupe, mặt trước'],
                         ['images/products/quan-au-tigullio-taupe-2.webp',
                          'Cận cạp và túi quần âu Tigullio màu taupe']]}]},
 {'category': 'trousers',
  'order': 2,
  'name': 'Quần Âu Nam Elba Cotton Sea Island Và Len Màu Trắng Ngà',
  'slug': 'quan-au-elba-trang-nga',
  'code': 'RP3I0LPC0249100',
  'description': 'Quần âu Elba màu trắng ngà được kết hợp từ chất liệu 52% Cotton Sea Island và 48% len cao cấp, mang '
                 'đến sự cân bằng giữa vẻ thanh lịch và cảm giác thoải mái khi mặc. Sở hữu phom dáng Relaxed Fit với '
                 'thiết kế cạp quần mở rộng, khuy cài, khóa kéo và móc kim loại phía trước. Hai ly quần mở tạo độ rủ '
                 'tự nhiên, kết hợp cùng hệ thống túi được hoàn thiện tỉ mỉ, phù hợp với nhiều dịp từ trang trọng đến '
                 'thường ngày.\n'
                 'Sea Island là một trong những loại cotton cao cấp và quý hiếm nhất thế giới, được trồng với số lượng '
                 'giới hạn tại vùng Caribe. Sợi bông dài đặc trưng giúp tạo nên chất vải bền chắc, mềm mượt như lụa và '
                 'mang lại cảm giác êm ái trên da.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RP3I0LPC0249100\n'
                 '* Mã tham chiếu: 813743308\n'
                 '* Phom dáng: Relaxed Fit\n'
                 '* Cạp quần: Cạp mở rộng, khuy cài và đầu cạp vát\n'
                 '* Khóa quần: Khóa kéo kết hợp móc kim loại phía trước\n'
                 '* Ly quần: Hai ly mở\n'
                 '* Túi trước: Hai túi xéo, chi tiết đường may nổi\n'
                 '* Túi sau: Hai túi viền có khuy cài\n'
                 '* Đỉa quần: Có\n'
                 '* Vòng eo: 45 cm\n'
                 '* Rộng ống quần: 21 cm (đo trên size 50)\n'
                 'Chất liệu: 52% Cotton Sea Island, 48% Wool (len)\n'
                 'Xuất xứ: Việt Nam',
  'price': 5900000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Trắng ngà',
              'hex': '#efeadc',
              'group': 'Trắng',
              'images': [['images/products/quan-au-elba-trang-nga-1.webp', 'Quần âu Elba trắng ngà hai ly, mặt trước'],
                         ['images/products/quan-au-elba-trang-nga-2.webp', 'Cận cạp và hai ly quần Elba trắng ngà']]}]},
 {'category': 'trousers',
  'order': 3,
  'name': "Quần Âu Nam Tigullio Len Super 130's Sharkskin Màu Taupe",
  'slug': 'quan-au-tigullio-sharkskin-taupe',
  'code': 'RPC60NO4A7R9700',
  'description': "Quần âu Tigullio màu taupe được may từ chất liệu len Super 130's Sharkskin 100% cao cấp, sở hữu bề "
                 'mặt vải với hiệu ứng dệt đan xen tinh tế, tạo chiều sâu màu sắc và vẻ ngoài sang trọng. Phom dáng '
                 'Regular Fit mang đến sự thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền '
                 'có khuy cài và đỉa quần. Dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker để hoàn thiện phong '
                 'cách lịch lãm, hiện đại.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RPC60NO4A7R9700\n'
                 '* Mã tham chiếu: 813742134\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài\n'
                 '* Đỉa quần: Có\n'
                 '* Vòng eo: 44 cm\n'
                 '* Rộng ống quần: 20 cm (đo trên size 50)\n'
                 "Chất liệu: 100% Wool Super 130's (len cao cấp)\n"
                 'Xuất xứ: Việt Nam',
  'price': 5200000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Taupe',
              'hex': '#8f8274',
              'group': 'Nâu',
              'images': [['images/products/quan-au-tigullio-sharkskin-taupe-1.webp',
                          'Quần âu Tigullio Sharkskin màu taupe, mặt trước'],
                         ['images/products/quan-au-tigullio-sharkskin-taupe-2.webp',
                          'Cận cạp quần Tigullio Sharkskin màu taupe']]}]},
 {'category': 'trousers',
  'order': 4,
  'name': 'Quần Âu Nam Tigullio Len Gabardine Mélange Màu Taupe Dáng Regular Fit',
  'slug': 'quan-au-tigullio-gabardine-taupe',
  'code': 'RPC60LOEA369500',
  'description': 'Quần âu Tigullio màu taupe được may từ chất liệu len Gabardine Mélange 100%, sở hữu bề mặt vải với '
                 'hiệu ứng pha trộn sắc độ tinh tế. Thiết kế mang phong cách cổ điển với phần cạp quần hơi cao, kết '
                 'hợp phom dáng Regular Fit tạo cảm giác thoải mái và thanh lịch. Quần được hoàn thiện với hai túi '
                 'bên, hai túi sau dạng túi viền có khuy cài và đỉa quần, phù hợp với phong cách thời trang công sở và '
                 'trang trọng.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RPC60LOEA369500\n'
                 '* Mã tham chiếu: 814328160\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Cạp quần hơi cao, hai túi bên, hai túi sau dạng túi viền có khuy cài\n'
                 '* Đỉa quần: Có\n'
                 '* Vòng eo: 44 cm\n'
                 '* Rộng ống quần: 20 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Wool (len)\n'
                 'Xuất xứ: Việt Nam',
  'price': 4900000,
  'stock': '46:1, 48:1, 50:1, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Taupe nhạt',
              'hex': '#b3a796',
              'group': 'Nâu',
              'images': [['images/products/quan-au-tigullio-gabardine-taupe-1.webp',
                          'Quần âu Tigullio Gabardine Mélange màu taupe, mặt trước'],
                         ['images/products/quan-au-tigullio-gabardine-taupe-2.webp',
                          'Cận túi sau có khuy cài của quần Tigullio Gabardine']]}]},
 {'category': 'trousers',
  'order': 5,
  'name': 'Quần Âu Nam Tigullio Vải Zefiro Màu Xanh Royal Blue Dáng Regular Fit',
  'slug': 'quan-au-tigullio-zefiro-royal-blue',
  'code': 'RPC60MOA4784300',
  'description': 'Quần âu Tigullio màu xanh Royal Blue được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, '
                 'cashmere và lanh, mang đến kết cấu vải nhẹ nhàng cùng bề mặt dệt có độ sần tự nhiên. Thiết kế nổi '
                 'bật với sự kết hợp giữa vẻ thanh lịch và tính ứng dụng, dễ dàng phối cùng giày Loafer, sneaker hoặc '
                 'Derby để tạo nên phong cách tinh tế, hiện đại.\n'
                 'Zefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, đại diện cho sự nhẹ nhàng và thanh '
                 'thoát. Chất vải là sự kết hợp của các sợi tự nhiên cao cấp với những biến đổi kết cấu tinh tế, tạo '
                 'nên nét đặc trưng riêng. Phiên bản Zefiro Tech được xử lý hoàn thiện đặc biệt nhằm tăng khả năng '
                 'chống thấm nước và độ bền, đồng thời duy trì vẻ thanh lịch vốn có.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RPC60MOA4784300\n'
                 '* Mã tham chiếu: 813306605\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài\n'
                 '* Đỉa quần: Có\n'
                 '* Vòng eo: 44 cm\n'
                 '* Rộng ống quần: 20 cm (đo trên size 50)\n'
                 'Chất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)\n'
                 'Xuất xứ: Việt Nam',
  'price': 7900000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Xanh Royal Blue',
              'hex': '#2d4373',
              'group': 'Xanh dương',
              'images': [['images/products/quan-au-tigullio-zefiro-royal-blue-1.webp',
                          'Quần âu Tigullio vải Zefiro xanh Royal Blue, mặt trước'],
                         ['images/products/quan-au-tigullio-zefiro-royal-blue-2.webp',
                          'Cận cạp và túi quần Tigullio Zefiro xanh Royal Blue']]}]},
 {'category': 'trousers',
  'order': 6,
  'name': 'Quần Âu Nam Tigullio Len Màu Tím Đậm Dáng Regular Fit',
  'slug': 'quan-au-tigullio-tim-dam',
  'code': 'RPC60MODA615100',
  'description': 'Quần âu Tigullio màu tím đậm được may từ chất liệu len 100%, sở hữu phom dáng Regular Fit cùng thiết '
                 'kế mặt trước phẳng, không ly, mang đến vẻ ngoài chỉn chu và thanh lịch. Phần cạp quần được thiết kế '
                 'với đai điều chỉnh hai bên, kết hợp đỉa quần giúp linh hoạt khi mặc. Hai túi bên, một túi phụ có '
                 'khuy cài và hai túi sau dạng túi viền hoàn thiện tổng thể thiết kế cổ điển, tinh tế.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RPC60MODA615100\n'
                 '* Mã tham chiếu: 814328166\n'
                 '* Phom dáng: Regular Fit\n'
                 '* Thiết kế: Mặt trước phẳng, không ly\n'
                 '* Cạp quần: Đai điều chỉnh hai bên\n'
                 '* Túi trước: Hai túi bên và một túi phụ có khuy cài\n'
                 '* Túi sau: Hai túi dạng túi viền\n'
                 '* Đỉa quần: Có\n'
                 '* Vòng eo: 44 cm\n'
                 '* Rộng ống quần: 20 cm (đo trên size 50)\n'
                 'Chất liệu: 100% Wool (len)\n'
                 'Xuất xứ: Việt Nam',
  'price': 4900000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Tím đậm',
              'hex': '#3e2329',
              'group': 'Tím',
              'images': [['images/products/quan-au-tigullio-tim-dam-1.webp', 'Quần âu Tigullio len tím đậm, mặt trước'],
                         ['images/products/quan-au-tigullio-tim-dam-2.webp',
                          'Cận đai điều chỉnh và túi phụ có khuy của quần Tigullio tím đậm']]}]},
 {'category': 'trousers',
  'order': 7,
  'name': 'Quần Âu Nam Elba Vải Zefiro Màu Xanh Petroleum Dáng Tailored Fit',
  'slug': 'quan-au-elba-zefiro-petroleum',
  'code': 'RP3I0LOA4784646',
  'description': 'Quần âu Elba màu xanh Petroleum được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, '
                 'cashmere và lanh, mang đến kết cấu vải nhẹ nhàng với bề mặt dệt sần tự nhiên. Thiết kế phom dáng '
                 'Tailored Fit với một ly quần, đỉa quần và khuy cài phía trước. Dáng ống suông kết hợp cùng túi sau '
                 'dạng túi viền có khuy cài, tạo nên vẻ ngoài gọn gàng, thanh lịch và hiện đại.\n'
                 'Zefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, nổi bật với sự nhẹ nhàng và thanh '
                 'thoát. Chất liệu là sự kết hợp độc quyền giữa các sợi lụa, cashmere và lanh, tạo nên bề mặt vải có '
                 'kết cấu sần đặc trưng với những biến đổi tự nhiên tinh tế, góp phần tôn lên phong cách thời trang '
                 'trang trọng và hiện đại.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RP3I0LOA4784646\n'
                 '* Mã tham chiếu: 814295483\n'
                 '* Phom dáng: Tailored Fit\n'
                 '* Kiểu ống: Ống suông (Straight-leg)\n'
                 '* Ly quần: Một ly\n'
                 '* Cạp quần: Có đỉa quần, khuy cài phía trước\n'
                 '* Túi sau: Túi viền có khuy cài\n'
                 'Chất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)\n'
                 'Xuất xứ: Việt Nam',
  'price': 8200000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Xanh Petroleum',
              'hex': '#3d7f8a',
              'group': 'Xanh dương',
              'images': [['images/products/quan-au-elba-zefiro-petroleum-1.webp',
                          'Quần âu Elba vải Zefiro xanh Petroleum, mặt trước'],
                         ['images/products/quan-au-elba-zefiro-petroleum-2.webp',
                          'Cận cạp và ly quần Elba Zefiro xanh Petroleum']]},
             {'name': 'Taupe',
              'hex': '#8c8578',
              'group': 'Nâu',
              'images': [['images/products/quan-au-elba-zefiro-taupe-1.webp',
                          'Quần âu Elba vải Zefiro màu taupe hai ly, mặt trước'],
                         ['images/products/quan-au-elba-zefiro-taupe-2.webp',
                          'Cận cạp và hai ly quần Elba Zefiro màu taupe']]}]},
 {'category': 'trousers',
  'order': 8,
  'name': 'Quần Âu Nam Elba Vải Zefiro Màu Taupe Dáng Relaxed Fit',
  'slug': 'quan-au-elba-zefiro-taupe',
  'code': 'RP3I0LOA4782900',
  'description': 'Quần âu Elba màu taupe được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, cashmere và '
                 'lanh, mang đến kết cấu vải nhẹ nhàng với bề mặt dệt sần tự nhiên. Thiết kế phom dáng Relaxed Fit với '
                 'hai ly quần, hai túi xéo bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Sự kết hợp giữa '
                 'kiểu dáng trang trọng và tính ứng dụng giúp sản phẩm phù hợp với nhiều dịp khác nhau.\n'
                 'Zefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, nổi bật với đặc tính nhẹ nhàng và '
                 'thanh thoát. Chất liệu là sự kết hợp độc quyền giữa lụa, cashmere và lanh, tạo nên bề mặt vải có kết '
                 'cấu sần đặc trưng với những biến đổi tự nhiên tinh tế, góp phần tạo nên phong cách thanh lịch và '
                 'hiện đại.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RP3I0LOA4782900\n'
                 '* Mã tham chiếu: 814122090\n'
                 '* Phom dáng: Relaxed Fit\n'
                 '* Ly quần: Hai ly\n'
                 '* Túi trước: Hai túi xéo bên\n'
                 '* Túi sau: Hai túi viền có khuy cài\n'
                 '* Đỉa quần: Có\n'
                 '* Vòng eo: 45 cm\n'
                 '* Rộng ống quần: 21 cm (đo trên size 50)\n'
                 'Chất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)\n'
                 'Xuất xứ: Việt Nam',
  'price': 8200000,
  'stock': '48:1, 50:2, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Taupe',
              'hex': '#8c8578',
              'group': 'Nâu',
              'images': [['images/products/quan-au-elba-zefiro-taupe-1.webp',
                          'Quần âu Elba vải Zefiro màu taupe hai ly, mặt trước'],
                         ['images/products/quan-au-elba-zefiro-taupe-2.webp',
                          'Cận cạp và hai ly quần Elba Zefiro màu taupe']]},
             {'name': 'Xanh Petroleum',
              'hex': '#3d7f8a',
              'group': 'Xanh dương',
              'images': [['images/products/quan-au-elba-zefiro-petroleum-1.webp',
                          'Quần âu Elba vải Zefiro xanh Petroleum, mặt trước'],
                         ['images/products/quan-au-elba-zefiro-petroleum-2.webp',
                          'Cận cạp và ly quần Elba Zefiro xanh Petroleum']]}]},
 {'category': 'trousers',
  'order': 9,
  'name': 'Quần Âu Nam Elba Bằng Len Iride Màu Xanh Thép',
  'slug': 'quan-au-elba-iride-xanh-thep',
  'code': 'RP3I0LOAA1F4545',
  'description': 'Quần âu nam Elba bằng len Iride màu xanh thép, phom dáng relaxed fit thoải mái. Thiết kế cạp nối dài '
                 'với khuy cài, khóa kéo phía trước và hai ly đôi tạo độ rủ tự nhiên. Hai túi xéo bên hông cùng đỉa '
                 'thắt lưng hoàn thiện kiểu dáng. Chất vải có sự kết hợp tinh tế giữa các sợi len khác màu, tạo hiệu '
                 'ứng sắc độ thay đổi nhẹ theo ánh sáng. Dễ dàng kết hợp cùng áo khoác may đo hoặc áo len.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: RP3I0LOAA1F4545\n'
                 '* Mã tham chiếu: 814121765\n'
                 '* Phom dáng: Relaxed fit\n'
                 '* Thiết kế: Hai ly đôi\n'
                 '* Cạp quần: Cạp nối dài, khuy cài\n'
                 '* Chiều rộng cạp: 45 cm\n'
                 '* Ống quần: 21 cm (đo trên size 50)\n'
                 '* Nguồn gốc len: 100% len từ các nguồn được xác minh, đáp ứng tiêu chuẩn môi trường và xã hội cao '
                 'hơn.\n'
                 'Chất liệu: 100% len\n'
                 'Xuất xứ: Việt Nam',
  'price': 6900000,
  'stock': '48:1, 50:1, 52:1',
  'size_type': 'trousers',
  'care': '',
  'colors': [{'name': 'Xanh thép',
              'hex': '#6d7a8a',
              'group': 'Xám',
              'images': [['images/products/quan-au-elba-iride-xanh-thep-1.webp',
                          'Quần âu Elba len Iride xanh thép hai ly, mặt trước'],
                         ['images/products/quan-au-elba-iride-xanh-thep-2.webp',
                          'Cận cạp nối dài có khuy và ly quần Elba xanh thép']]}]},
 {'category': 'accessories',
  'order': 0,
  'name': 'Cà Vạt Lụa Xếp Ly Màu Xám Chì Và Hồng',
  'slug': 'ca-vat-lua-xep-ly-xam-hong',
  'code': 'OY1D00OD4175814',
  'description': 'Cà vạt được chế tác từ chất liệu lụa 100%, nổi bật với thiết kế xếp ly xen kẽ, tạo hiệu ứng kết cấu '
                 'tinh tế và làm nổi bật sự tương phản giữa hai gam màu xám chì và hồng. Sản phẩm dễ dàng kết hợp cùng '
                 'áo sơ mi và áo khoác vest, mang đến phong cách thanh lịch, hiện đại và đầy cuốn hút.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: OY1D00OD4175814\n'
                 '* Mã tham chiếu: 813950193\n'
                 '* Thiết kế: Xếp ly xen kẽ\n'
                 '* Kích thước: 8 × 150 cm\n'
                 'Chất liệu: 100% Silk (lụa)\n'
                 'Xuất xứ: Việt Nam',
  'price': 2900000,
  'stock': '4',
  'size_type': 'one_size',
  'care': '',
  'colors': [{'name': 'Xám chì và hồng',
              'hex': '#6b6577',
              'group': 'Tím',
              'images': [['images/products/ca-vat-lua-xep-ly-xam-hong-1.webp',
                          'Cà vạt lụa xếp ly sọc chéo xám chì và hồng'],
                         ['images/products/ca-vat-lua-xep-ly-xam-hong-2.webp', 'Cận mặt lụa xếp ly xám chì và hồng']]},
             {'name': 'Xanh ngọc và xanh navy',
              'hex': '#3e6f86',
              'group': 'Xanh dương',
              'images': [['images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-1.webp',
                          'Cà vạt lụa xếp ly sọc chéo xanh ngọc và xanh navy'],
                         ['images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-2.webp',
                          'Cận mặt lụa xếp ly xanh ngọc và xanh navy']]}]},
 {'category': 'accessories',
  'order': 1,
  'name': 'Cà Vạt Lụa Xếp Ly Màu Xanh Ngọc Và Xanh Navy',
  'slug': 'ca-vat-lua-xep-ly-xanh-ngoc-navy',
  'code': 'OY1D00OD4174641',
  'description': 'Cà vạt được chế tác từ chất liệu lụa 100%, nổi bật với thiết kế xếp ly xen kẽ, tạo hiệu ứng kết cấu '
                 'tinh tế và làm nổi bật sự kết hợp hài hòa giữa hai gam màu xanh ngọc và xanh navy. Sản phẩm dễ dàng '
                 'kết hợp cùng áo sơ mi và áo khoác vest, mang đến phong cách thanh lịch, hiện đại và đầy cuốn hút.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: OY1D00OD4174641\n'
                 '* Mã tham chiếu: 813950192\n'
                 '* Thiết kế: Xếp ly xen kẽ\n'
                 '* Kích thước: 8 × 150 cm\n'
                 'Chất liệu: 100% Silk (lụa)\n'
                 'Xuất xứ: Việt Nam',
  'price': 2900000,
  'stock': '3',
  'size_type': 'one_size',
  'care': '',
  'colors': [{'name': 'Xanh ngọc và xanh navy',
              'hex': '#3e6f86',
              'group': 'Xanh dương',
              'images': [['images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-1.webp',
                          'Cà vạt lụa xếp ly sọc chéo xanh ngọc và xanh navy'],
                         ['images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-2.webp',
                          'Cận mặt lụa xếp ly xanh ngọc và xanh navy']]},
             {'name': 'Xám chì và hồng',
              'hex': '#6b6577',
              'group': 'Tím',
              'images': [['images/products/ca-vat-lua-xep-ly-xam-hong-1.webp',
                          'Cà vạt lụa xếp ly sọc chéo xám chì và hồng'],
                         ['images/products/ca-vat-lua-xep-ly-xam-hong-2.webp',
                          'Cận mặt lụa xếp ly xám chì và hồng']]}]},
 {'category': 'accessories',
  'order': 2,
  'name': 'Cà Vạt Lụa Dệt Kim Tricot Màu Nâu',
  'slug': 'ca-vat-tricot-nau',
  'code': 'O90A00PD40I2000',
  'description': 'Cà vạt được chế tác từ chất liệu lụa 100% với kỹ thuật dệt kim Tricot truyền thống bằng máy dệt dạng '
                 'ống, giúp sợi lụa giữ được độ mềm mại vượt trội và màu sắc sống động. Ra đời từ những năm 1950, cà '
                 'vạt Tricot từng là phụ kiện đặc trưng dành cho số ít người yêu thích phong cách khác biệt. Với thiết '
                 'kế độc đáo và tính linh hoạt cao, sản phẩm mang đến điểm nhấn mới lạ, giúp hoàn thiện phong cách '
                 'thời trang thanh lịch và cá tính.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: O90A00PD40I2000\n'
                 '* Mã tham chiếu: 814127220\n'
                 '* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)\n'
                 '* Kích thước: 7 × 150 cm\n'
                 'Chất liệu: 100% Silk (lụa)\n'
                 'Xuất xứ: Việt Nam',
  'price': 2600000,
  'stock': '3',
  'size_type': 'one_size',
  'care': '',
  'colors': [{'name': 'Nâu',
              'hex': '#3a2a20',
              'group': 'Nâu',
              'images': [['images/products/ca-vat-tricot-nau-1.webp', 'Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn'],
                         ['images/products/ca-vat-tricot-nau-2.webp', 'Cận mặt dệt kim Tricot màu nâu']]},
             {'name': 'Xanh navy',
              'hex': '#1a1f2e',
              'group': 'Xanh dương',
              'images': [['images/products/ca-vat-tricot-navy-1.webp',
                          'Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn'],
                         ['images/products/ca-vat-tricot-navy-2.webp', 'Cận mặt dệt kim Tricot màu xanh navy']]},
             {'name': 'Xanh thép',
              'hex': '#4b5f78',
              'group': 'Xanh dương',
              'images': [['images/products/ca-vat-tricot-xanh-thep-1.webp',
                          'Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn'],
                         ['images/products/ca-vat-tricot-xanh-thep-2.webp', 'Cận mặt dệt kim Tricot màu xanh thép']]}]},
 {'category': 'accessories',
  'order': 3,
  'name': 'Cà Vạt Lụa Dệt Kim Tricot Màu Xanh Navy',
  'slug': 'ca-vat-tricot-navy',
  'code': 'O90A00PD40I4000',
  'description': 'Cà vạt được chế tác từ chất liệu lụa 100% với kỹ thuật dệt kim Tricot truyền thống bằng máy dệt dạng '
                 'ống, giúp sợi lụa duy trì độ mềm mại vượt trội và màu sắc sống động. Ra đời từ những năm 1950, cà '
                 'vạt Tricot từng là phụ kiện mang dấu ấn riêng của những người yêu thích phong cách khác biệt. Với '
                 'thiết kế độc đáo và tính linh hoạt cao, sản phẩm tạo điểm nhấn mới lạ, góp phần hoàn thiện phong '
                 'cách thanh lịch và hiện đại.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: O90A00PD40I4000\n'
                 '* Mã tham chiếu: 814127221\n'
                 '* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)\n'
                 '* Kích thước: 7 × 150 cm\n'
                 'Chất liệu: 100% Silk (lụa)\n'
                 'Xuất xứ: Việt Nam',
  'price': 2600000,
  'stock': '4',
  'size_type': 'one_size',
  'care': '',
  'colors': [{'name': 'Xanh navy',
              'hex': '#1a1f2e',
              'group': 'Xanh dương',
              'images': [['images/products/ca-vat-tricot-navy-1.webp',
                          'Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn'],
                         ['images/products/ca-vat-tricot-navy-2.webp', 'Cận mặt dệt kim Tricot màu xanh navy']]},
             {'name': 'Nâu',
              'hex': '#3a2a20',
              'group': 'Nâu',
              'images': [['images/products/ca-vat-tricot-nau-1.webp', 'Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn'],
                         ['images/products/ca-vat-tricot-nau-2.webp', 'Cận mặt dệt kim Tricot màu nâu']]},
             {'name': 'Xanh thép',
              'hex': '#4b5f78',
              'group': 'Xanh dương',
              'images': [['images/products/ca-vat-tricot-xanh-thep-1.webp',
                          'Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn'],
                         ['images/products/ca-vat-tricot-xanh-thep-2.webp', 'Cận mặt dệt kim Tricot màu xanh thép']]}]},
 {'category': 'accessories',
  'order': 4,
  'name': 'Cà Vạt Lụa Dệt Kim Tricot Màu Xanh Thép (Steel Blue)',
  'slug': 'ca-vat-tricot-xanh-thep',
  'code': 'O90A00PD40I4800',
  'description': 'Cà vạt dệt kim lụa màu xanh thép. Chất liệu dệt kim cổ điển được sản xuất bằng máy dệt ống, giúp sợi '
                 'tơ tằm giữ được độ mềm mại vượt trội và màu sắc sống động. Cà vạt dệt kim xuất hiện từ những năm '
                 '1950 và từng là dấu ấn phong cách riêng của số ít người. Được xem là phụ kiện mang phong cách khác '
                 'biệt, mẫu cà vạt này mang đến tính linh hoạt trong cách phối đồ cùng nét độc đáo riêng.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: O90A00PD40I4800\n'
                 '* Mã tham chiếu: 814127222\n'
                 '* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)\n'
                 '* Kích thước: 7 × 150 cm\n'
                 'Chất liệu: 100% Silk (lụa)\n'
                 'Xuất xứ: Việt Nam',
  'price': 2600000,
  'stock': '2',
  'size_type': 'one_size',
  'care': '',
  'colors': [{'name': 'Xanh thép',
              'hex': '#4b5f78',
              'group': 'Xanh dương',
              'images': [['images/products/ca-vat-tricot-xanh-thep-1.webp',
                          'Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn'],
                         ['images/products/ca-vat-tricot-xanh-thep-2.webp', 'Cận mặt dệt kim Tricot màu xanh thép']]},
             {'name': 'Nâu',
              'hex': '#3a2a20',
              'group': 'Nâu',
              'images': [['images/products/ca-vat-tricot-nau-1.webp', 'Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn'],
                         ['images/products/ca-vat-tricot-nau-2.webp', 'Cận mặt dệt kim Tricot màu nâu']]},
             {'name': 'Xanh navy',
              'hex': '#1a1f2e',
              'group': 'Xanh dương',
              'images': [['images/products/ca-vat-tricot-navy-1.webp',
                          'Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn'],
                         ['images/products/ca-vat-tricot-navy-2.webp', 'Cận mặt dệt kim Tricot màu xanh navy']]}]},
 {'category': 'accessories',
  'order': 5,
  'name': 'Khăn Cài Túi Áo Vest Nam Màu Nâu Xám Dệt Kim',
  'slug': 'khan-cai-tui-det-kim-nau-xam',
  'code': 'O71B00PD40J2011',
  'description': 'Khăn cài túi áo vest dệt kim phối màu nâu và xám đậm, được làm từ chất liệu cashmere và lụa. Lấy cảm '
                 'hứng từ những mẫu cà vạt trứ danh của thương hiệu, chiếc khăn sở hữu kết cấu đặc biệt được tạo nên '
                 'bằng máy dệt ống, giúp các sợi tơ tằm duy trì độ mềm mại vượt trội và màu sắc sống động. Được xem là '
                 'phụ kiện mang phong cách khác biệt, sản phẩm tạo điểm nhấn độc đáo và hiện đại cho những bộ suit '
                 'hoặc áo khoác trang trọng.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: O71B00PD40J2011\n'
                 '* Mã tham chiếu: 814121563\n'
                 '* Kiểu dệt: Dệt kim\n'
                 '* Kích thước: 33 × 33 cm\n'
                 'Chất liệu: 100% lụa\n'
                 'Xuất xứ: Việt Nam',
  'price': 1900000,
  'stock': '3',
  'size_type': 'one_size',
  'care': 'pocket',
  'colors': [{'name': 'Nâu và xám',
              'hex': '#4a3a30',
              'group': 'Nâu',
              'images': [['images/products/khan-cai-tui-det-kim-nau-xam-1.webp',
                          'Khăn cài túi dệt kim màu nâu viền xám'],
                         ['images/products/khan-cai-tui-det-kim-nau-xam-2.webp', 'Cận chất liệu dệt kim nâu và xám']]},
             {'name': 'Xanh navy và xám',
              'hex': '#262d3d',
              'group': 'Xanh dương',
              'images': [['images/products/khan-cai-tui-det-kim-navy-xam-1.webp',
                          'Khăn cài túi dệt kim xanh navy viền xám'],
                         ['images/products/khan-cai-tui-det-kim-navy-xam-2.webp',
                          'Cận chất liệu dệt kim xanh navy và xám']]}]},
 {'category': 'accessories',
  'order': 6,
  'name': 'Khăn Cài Túi Áo Vest Nam Dệt Kim Màu Xanh Navy Và Xám',
  'slug': 'khan-cai-tui-det-kim-navy-xam',
  'code': 'O71B00PD40J4114',
  'description': 'Khăn cài túi áo vest nam dệt kim phối màu xanh navy và xám. Lấy cảm hứng từ những mẫu cà vạt đặc '
                 'trưng của thương hiệu, khăn có kết cấu dệt ống độc đáo, mang lại độ mềm mại và màu sắc sống động. '
                 'Phụ kiện tạo điểm nhấn hiện đại, khác biệt cho bộ suit hoặc áo khoác trang trọng.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: O71B00PD40J4114\n'
                 '* Mã tham chiếu: 814121564\n'
                 '* Kiểu dệt: Dệt kim\n'
                 '* Kích thước: 33 × 33 cm\n'
                 'Chất liệu: 100% lụa\n'
                 'Xuất xứ: Việt Nam',
  'price': 1900000,
  'stock': '3',
  'size_type': 'one_size',
  'care': 'pocket',
  'colors': [{'name': 'Xanh navy và xám',
              'hex': '#262d3d',
              'group': 'Xanh dương',
              'images': [['images/products/khan-cai-tui-det-kim-navy-xam-1.webp',
                          'Khăn cài túi dệt kim xanh navy viền xám'],
                         ['images/products/khan-cai-tui-det-kim-navy-xam-2.webp',
                          'Cận chất liệu dệt kim xanh navy và xám']]},
             {'name': 'Nâu và xám',
              'hex': '#4a3a30',
              'group': 'Nâu',
              'images': [['images/products/khan-cai-tui-det-kim-nau-xam-1.webp',
                          'Khăn cài túi dệt kim màu nâu viền xám'],
                         ['images/products/khan-cai-tui-det-kim-nau-xam-2.webp',
                          'Cận chất liệu dệt kim nâu và xám']]}]},
 {'category': 'accessories',
  'order': 7,
  'name': 'Thắt Lưng Nam Da Bê Vân Hạt Màu Nâu',
  'slug': 'that-lung-da-be-van-hat-nau',
  'code': 'OBMM0LOE7352000',
  'description': 'Thắt lưng nam da bê vân hạt màu nâu, nổi bật với khóa lục giác phủ palladium và khắc logo Brioni. Bề '
                 'mặt khóa không chứa niken, được xử lý chống trầy xước. Thiết kế dễ dàng kết hợp cùng quần âu hoặc '
                 'quần denim, tạo điểm nhấn tinh tế cho trang phục hằng ngày.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: OBMM0LOE7352000\n'
                 '* Mã tham chiếu: 814331831\n'
                 '* Chất liệu: Da bê vân hạt\n'
                 '* Mặt trong: Da bê\n'
                 '* Khóa: Khóa lục giác phủ palladium\n'
                 '* Chi tiết: Logo Brioni khắc trên khóa\n'
                 '* Đặc điểm: Không chứa niken, chống trầy xước\n'
                 'Thành phần: 100% da\n'
                 'Xuất xứ: Việt Nam',
  'price': 3500000,
  'stock': '3',
  'size_type': 'one_size',
  'care': 'leather',
  'colors': [{'name': 'Nâu',
              'hex': '#3b2620',
              'group': 'Nâu',
              'images': [['images/products/that-lung-da-be-van-hat-nau-1.webp',
                          'Thắt lưng da bê vân hạt màu nâu, khóa lục giác'],
                         ['images/products/that-lung-da-be-van-hat-nau-2.webp',
                          'Người mẫu đeo thắt lưng da nâu với quần âu xám']]},
             {'name': 'Đen',
              'hex': '#141414',
              'group': 'Đen',
              'images': [['images/products/that-lung-da-be-van-hat-den-1.webp',
                          'Thắt lưng da bê vân hạt màu đen, khóa lục giác'],
                         ['images/products/that-lung-da-be-van-hat-den-2.webp',
                          'Người mẫu đeo thắt lưng da đen với quần âu xám']]}]},
 {'category': 'accessories',
  'order': 8,
  'name': 'Thắt Lưng Nam Da Bê Vân Hạt Màu Đen',
  'slug': 'that-lung-da-be-van-hat-den',
  'code': 'OBMM0LOE7351000',
  'description': 'Thắt lưng nam da bê vân hạt màu đen, thiết kế khóa lục giác hiện đại, kết hợp đầu dây nhọn tạo điểm '
                 'nhấn tinh tế.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: OBMM0LOE7351000\n'
                 '* Mã tham chiếu: 814318927\n'
                 '* Kiểu khóa: Khóa lục giác\n'
                 '* Đầu dây: Dạng nhọn\n'
                 '* Bề mặt: Vân hạt\n'
                 'Chất liệu: 100% da\n'
                 'Xuất xứ: Việt Nam',
  'price': 3500000,
  'stock': '4',
  'size_type': 'one_size',
  'care': 'leather',
  'colors': [{'name': 'Đen',
              'hex': '#141414',
              'group': 'Đen',
              'images': [['images/products/that-lung-da-be-van-hat-den-1.webp',
                          'Thắt lưng da bê vân hạt màu đen, khóa lục giác'],
                         ['images/products/that-lung-da-be-van-hat-den-2.webp',
                          'Người mẫu đeo thắt lưng da đen với quần âu xám']]},
             {'name': 'Nâu',
              'hex': '#3b2620',
              'group': 'Nâu',
              'images': [['images/products/that-lung-da-be-van-hat-nau-1.webp',
                          'Thắt lưng da bê vân hạt màu nâu, khóa lục giác'],
                         ['images/products/that-lung-da-be-van-hat-nau-2.webp',
                          'Người mẫu đeo thắt lưng da nâu với quần âu xám']]}]},
 {'category': 'accessories',
  'order': 9,
  'name': 'Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Be',
  'slug': 'that-lung-nubuck-duc-lo-be',
  'code': 'OBLS0LPD7319600',
  'description': 'Thắt lưng nam làm từ da bê nubuck màu be, bề mặt đục lỗ li ti tạo kết cấu độc đáo. Thiết kế khóa bo '
                 'góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Phù hợp phối cùng trang '
                 'phục công sở và thường ngày.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: OBLS0LPD7319600\n'
                 '* Mã tham chiếu: 814119612\n'
                 '* Bề mặt: Da đục lỗ li ti\n'
                 '* Khóa: Phủ palladium sáng bóng, bo góc tròn\n'
                 '* Chi tiết: Logo chữ B\n'
                 '* Chiều rộng: 35 mm\n'
                 'Chất liệu: 100% da\n'
                 'Xuất xứ: Việt Nam',
  'price': 3200000,
  'stock': '3',
  'size_type': 'one_size',
  'care': 'leather',
  'colors': [{'name': 'Be',
              'hex': '#c19a6b',
              'group': 'Nâu',
              'images': [['images/products/that-lung-nubuck-duc-lo-be-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu be, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-be-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck màu be']]},
             {'name': 'Xanh midnight',
              'hex': '#1c2130',
              'group': 'Xanh dương',
              'images': [['images/products/that-lung-nubuck-duc-lo-midnight-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-midnight-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck xanh midnight']]},
             {'name': 'Nâu',
              'hex': '#4a2e24',
              'group': 'Nâu',
              'images': [['images/products/that-lung-nubuck-duc-lo-nau-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-nau-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck màu nâu']]}]},
 {'category': 'accessories',
  'order': 10,
  'name': 'Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Xanh Midnight',
  'slug': 'that-lung-nubuck-duc-lo-midnight',
  'code': 'OBLS0LPD7314000',
  'description': 'Thắt lưng nam làm từ da bê nubuck màu xanh midnight, bề mặt đục lỗ li ti tạo điểm nhấn hiện đại. '
                 'Thiết kế khóa bo góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Dễ dàng '
                 'kết hợp cùng trang phục công sở và thường ngày.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: OBLS0LPD7314000\n'
                 '* Mã tham chiếu: 814121748\n'
                 '* Bề mặt: Da đục lỗ li ti\n'
                 '* Khóa: Phủ palladium sáng bóng, bo góc tròn\n'
                 '* Chi tiết: Logo chữ B\n'
                 '* Chiều rộng: 35 mm\n'
                 'Chất liệu: 100% da\n'
                 'Xuất xứ: Việt Nam',
  'price': 3200000,
  'stock': '3',
  'size_type': 'one_size',
  'care': 'leather',
  'colors': [{'name': 'Xanh midnight',
              'hex': '#1c2130',
              'group': 'Xanh dương',
              'images': [['images/products/that-lung-nubuck-duc-lo-midnight-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-midnight-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck xanh midnight']]},
             {'name': 'Be',
              'hex': '#c19a6b',
              'group': 'Nâu',
              'images': [['images/products/that-lung-nubuck-duc-lo-be-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu be, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-be-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck màu be']]},
             {'name': 'Nâu',
              'hex': '#4a2e24',
              'group': 'Nâu',
              'images': [['images/products/that-lung-nubuck-duc-lo-nau-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-nau-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck màu nâu']]}]},
 {'category': 'accessories',
  'order': 11,
  'name': 'Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Nâu',
  'slug': 'that-lung-nubuck-duc-lo-nau',
  'code': 'OBLS0LPD7312000',
  'description': 'Thắt lưng nam làm từ da bê nubuck màu nâu, bề mặt đục lỗ li ti tạo kết cấu khác biệt. Thiết kế khóa '
                 'bo góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Phù hợp với cả trang '
                 'phục thanh lịch và thường ngày.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: OBLS0LPD7312000\n'
                 '* Mã tham chiếu: 814121394\n'
                 '* Bề mặt: Da đục lỗ li ti\n'
                 '* Khóa: Phủ palladium sáng bóng, bo góc tròn\n'
                 '* Chi tiết: Logo chữ B\n'
                 '* Chiều rộng: 35 mm\n'
                 'Chất liệu: 100% da\n'
                 'Xuất xứ: Việt Nam',
  'price': 3200000,
  'stock': '2',
  'size_type': 'one_size',
  'care': 'leather',
  'colors': [{'name': 'Nâu',
              'hex': '#4a2e24',
              'group': 'Nâu',
              'images': [['images/products/that-lung-nubuck-duc-lo-nau-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-nau-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck màu nâu']]},
             {'name': 'Be',
              'hex': '#c19a6b',
              'group': 'Nâu',
              'images': [['images/products/that-lung-nubuck-duc-lo-be-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu be, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-be-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck màu be']]},
             {'name': 'Xanh midnight',
              'hex': '#1c2130',
              'group': 'Xanh dương',
              'images': [['images/products/that-lung-nubuck-duc-lo-midnight-1.webp',
                          'Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc'],
                         ['images/products/that-lung-nubuck-duc-lo-midnight-2.webp',
                          'Đầu dây và khóa thắt lưng nubuck xanh midnight']]}]},
 {'category': 'accessories',
  'order': 12,
  'name': 'Kính Mát Nam Gọng Titan Hai Cầu',
  'slug': 'kinh-mat-titan-hai-cau-vuong',
  'code': 'ODE400P3ZAF8111',
  'description': 'Kính mát nam dáng vuông gọng titan hai cầu, sản xuất tại Nhật Bản. Thiết kế khung titan nguyên bản '
                 'với tròng kính màu đen, kết hợp logo Brioni trên tròng kính và càng kính. Kiểu dáng nhẹ, mang phong '
                 'cách hiện đại.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: ODE400P3ZAF8111\n'
                 '* Mã tham chiếu: 809646986\n'
                 '* Chi tiết: Logo Brioni trên tròng kính và càng kính\n'
                 'Thành phần: 100% sợi tổng hợp khác\n'
                 'Xuất xứ: Nhật Bản',
  'price': 9800000,
  'stock': '2',
  'size_type': 'one_size',
  'care': 'glasses',
  'colors': [{'name': 'Bạc, tròng đen',
              'hex': '#c9c9cc',
              'group': 'Xám',
              'images': [['images/products/kinh-mat-titan-hai-cau-vuong-1.webp',
                          'Kính mát dáng vuông gọng titan bạc hai cầu, tròng đen, nhìn chính diện'],
                         ['images/products/kinh-mat-titan-hai-cau-vuong-2.webp',
                          'Kính mát gọng titan bạc nhìn nghiêng']]}]},
 {'category': 'accessories',
  'order': 13,
  'name': 'Kính Mát Nam Gọng Titan Hai Cầu Phối Màu Vàng Và Xám Đậm',
  'slug': 'kinh-mat-titan-phi-cong-vang',
  'code': '702445I3B008012',
  'description': 'Kính mát nam dáng phi công gọng titan màu vàng, tròng kính xám đậm. Thiết kế khung bát giác với cầu '
                 'kính đôi, điểm nhấn họa tiết sọc đặc trưng của thương hiệu trên viền và cầu kính. Logo Brioni được '
                 'khắc tinh tế trên càng kính.\n'
                 'Thông tin sản phẩm\n'
                 '* Mã sản phẩm: 702445I3B008012\n'
                 '* Mã tham chiếu: 810569987\n'
                 '* Chất liệu tròng kính: Nylon\n'
                 '* Khung kính: 100% titan\n'
                 '* Chi tiết: Logo chữ B ở đuôi càng kính, logo Brioni khắc trên càng kính\n'
                 '* Kiểu dáng: Gọng bát giác\n'
                 '* Tương thích với tròng kính cận\n'
                 '* Kích thước: 56',
  'price': 9800000,
  'stock': '2',
  'size_type': 'one_size',
  'care': 'glasses',
  'colors': [{'name': 'Vàng, tròng xám đậm',
              'hex': '#d8c58f',
              'group': 'Nâu',
              'images': [['images/products/kinh-mat-titan-phi-cong-vang-1.webp',
                          'Kính mát dáng phi công gọng titan vàng, tròng xám đậm, nhìn chính diện'],
                         ['images/products/kinh-mat-titan-phi-cong-vang-2.webp',
                          'Kính mát phi công gọng titan vàng nhìn nghiêng']]}]}]


def load(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    Product = apps.get_model("catalog", "Product")
    Color = apps.get_model("catalog", "ProductColor")
    Image = apps.get_model("catalog", "ProductImage")
    cats = {c.slug: c for c in Category.objects.all()}
    for p in PRODUCTS:
        category = cats.get(p["category"])
        if category is None:
            continue
        price = Decimal(p["price"]) if p["price"] else None
        product = Product.objects.filter(slug=p["slug"]).first()
        if product is None:
            product = Product.objects.create(
                category=category, name=p["name"], slug=p["slug"], sort_order=p["order"],
                code=p["code"], description=p["description"], price=price,
                sell_online=bool(price), stock=p["stock"], size_type=p["size_type"],
                care_guide=p["care"],
            )
        else:
            if OLD_NAMES.get(p["slug"]) == product.name:
                product.name = p["name"]
            product.sort_order = p["order"]
            product.size_type = p["size_type"]
            product.care_guide = product.care_guide or p["care"]
            product.code = product.code or p["code"]
            product.description = product.description or p["description"]
            product.stock = product.stock or p["stock"]
            if product.price is None and price:
                product.price = price
                product.sell_online = True
            product.save()

        colors = {c.name: c for c in Color.objects.filter(product=product)}
        for c_order, c in enumerate(p["colors"]):
            color = colors.get(c["name"])
            if color is None:
                color = Color.objects.create(product=product, name=c["name"], hex=c["hex"],
                                             group=c["group"], sort_order=c_order)
            have = set(Image.objects.filter(product=product, color=color).values_list("static_path", flat=True))
            for i_order, (path, alt) in enumerate(c["images"]):
                if path not in have:
                    Image.objects.create(product=product, color=color, static_path=path,
                                         alt=alt, sort_order=i_order)


def unload(apps, schema_editor):
    # Chỉ xóa sản phẩm do migration này tạo (không thuộc 7 suit ban đầu).
    Product = apps.get_model("catalog", "Product")
    original = {"suit-do-ruou-xuong-ca", "suit-nau-hai-hang-khuy", "suit-navy-ke-o-chim",
                "suit-plume-be-hai-hang-khuy", "suit-plume-nau-dam-len-lua",
                "suit-brunico-xam-sharkskin", "suit-brunico-xam-than-xuong-ca"}
    Product.objects.filter(slug__in=[p["slug"] for p in PRODUCTS]).exclude(slug__in=original).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0004_product_detail_fields"),
    ]

    operations = [
        migrations.RunPython(load, unload),
    ]
