"""Đặt lịch tư vấn tại cửa hàng (/appointment/ + API) — hành vi phía khách phải giữ nguyên."""

import datetime as dt

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking


def day(n=3):
    return (timezone.localdate() + dt.timedelta(days=n)).isoformat()


SLOT = {"date": day(), "time": "10:00", "service": "bespoke", "people": "1"}
CONTACT = {"name": "Trần Bình", "phone": "0905 111 222", "email": "", "note": "Muốn xem vải"}


class PublicBookingApiTests(TestCase):
    def test_check_then_create(self):
        r = self.client.post(reverse("booking_check"), SLOT).json()
        self.assertTrue(r["ok"] and r["available"])
        r = self.client.post(reverse("booking_create"), {**SLOT, **CONTACT})
        self.assertEqual(r.status_code, 201)
        data = r.json()
        self.assertTrue(data["booked"])
        b = Booking.objects.get()
        self.assertEqual((b.status, b.source, b.customer, b.service_request), ("booked", "website", None, None))
        self.assertEqual(b.note, "Muốn xem vải")

    def test_taken_slot_suggests_alternatives(self):
        self.client.post(reverse("booking_create"), {**SLOT, **CONTACT})
        r = self.client.post(reverse("booking_check"), SLOT).json()
        self.assertFalse(r["available"])
        self.assertTrue(r["suggestions"])
        r = self.client.post(reverse("booking_create"), {**SLOT, **CONTACT, "name": "Khác"}).json()
        self.assertFalse(r["booked"])
        self.assertEqual(Booking.objects.count(), 1)

    def test_cancelled_booking_frees_the_slot(self):
        self.client.post(reverse("booking_create"), {**SLOT, **CONTACT})
        Booking.objects.update(status="cancelled")
        r = self.client.post(reverse("booking_check"), SLOT).json()
        self.assertTrue(r["available"])
        r = self.client.post(reverse("booking_create"), {**SLOT, **CONTACT, "name": "Khách mới"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Booking.objects.exclude(status="cancelled").count(), 1)

    def test_validation_errors_unchanged(self):
        r = self.client.post(reverse("booking_create"), {**SLOT, "name": "", "phone": "12"}).json()
        self.assertFalse(r["ok"])
        self.assertIn("name", r["errors"])
        self.assertIn("phone", r["errors"])

    def test_public_booking_does_not_create_customer_or_request(self):
        from backoffice.models import Customer, ServiceRequest

        self.client.post(reverse("booking_create"), {**SLOT, **CONTACT})
        self.assertEqual(Customer.objects.count(), 0)
        self.assertEqual(ServiceRequest.objects.count(), 0)

    def test_appointment_page(self):
        r = self.client.get(reverse("appointment"))
        self.assertContains(r, "data-check-url")
        self.assertContains(r, reverse("services"))


class ProductPagesTests(TestCase):
    """Trang danh sách theo danh mục + trang chi tiết sản phẩm."""

    def test_category_pages_and_header_links(self):
        from . import content

        for cat, info in content.CATEGORIES.items():
            with self.subTest(cat):
                r = self.client.get(reverse(cat))
                self.assertEqual(r.status_code, 200)
                self.assertContains(r, f"<h1 class=\"sr-only\">{info['title']}</h1>", html=False)
        home = self.client.get(reverse("home")).content.decode()
        # Header (Shirts/Weddings) và menu (Áo sơ mi/Vest cưới) cùng trỏ một trang
        for cat in ("shirts", "weddings", "vests", "trousers", "accessories"):
            self.assertGreaterEqual(home.count(f'href="{reverse(cat)}"'), 2)

    def test_wedding_product(self):
        r = self.client.get(reverse("weddings"))
        self.assertEqual(r.content.decode().count('class="pcard"'), 10)
        url = reverse("wedding_detail", args=["blazer-virgilio-trang-barathea"])
        self.assertContains(r, f'href="{url}"')
        d = self.client.get(url)
        for snippet in ("REQV0MP6A0M9000", "16.900.000 ₫", "Thông tin sản phẩm", "Vest cưới", "data-sg-size", "data-cart"):
            self.assertContains(d, snippet)
        # Thử đồ ảo AI (popup); địa chỉ thử đồ cũ chuyển về trang chi tiết
        self.assertContains(d, "data-tryon-open")
        self.assertContains(d, reverse("product_tryon_generate", args=["weddings", "blazer-virgilio-trang-barathea"]))
        tryon = reverse("wedding_tryon", args=["blazer-virgilio-trang-barathea"])
        self.assertRedirects(self.client.get(tryon), url + "#thu-do-ao", fetch_redirect_response=False)

    def test_new_wedding_products(self):
        d = self.client.get(reverse("wedding_detail", args=["suit-brunico-navy-glen-plaid"]))
        for snippet in ("RA000MOEA514100", "14.500.000 ₫", "Glen Plaid", "Rộng ống: 20 cm"):
            self.assertContains(d, snippet)
        d = self.client.get(reverse("wedding_detail", args=["blazer-virgilio-bordeaux-nhung"]))
        self.assertContains(d, "RGGB1COA0256100")
        self.assertContains(d, "Nửa vòng eo: 50,5 cm")
        for slug, code in (("tuxedo-den-barathea-ve-sam", "RT051SP6A0M0000"), ("tuxedo-policleto-den", "RT030LP6A0M0000"),
                           ("tuxedo-policleto-midnight", "RT030LO5E0K0000"), ("suit-ba-manh-brunico-navy-windowpane", "Windowpane"),
                           ("suit-lipari-nau-hai-hang-khuy", "RA010RODA092500"), ("suit-lipari-navy-twill", "RA010LP5AMJ0000"),
                           ("suit-brunico-navy-windowpane-210", "RA000RODA064100")):
            self.assertContains(self.client.get(reverse("wedding_detail", args=[slug])), code)

    def test_shirts(self):
        r = self.client.get(reverse("shirts"))
        self.assertEqual(r.content.decode().count('class="pcard"'), 10)
        # áo đen và áo navy: mỗi thẻ có 2 ô màu
        for slug in ("so-mi-evening-den-french-cuff", "so-mi-xanh-navy"):
            d2 = self.client.get(reverse("shirt_detail", args=[slug]))
            self.assertContains(d2, "so-mi-xanh-navy-1.webp")
            self.assertContains(d2, "so-mi-evening-den-french-cuff-1.webp")
        self.assertContains(self.client.get(reverse("shirt_detail", args=["so-mi-formal-trang"])), "RCL8JSPZ0249000")
        self.assertContains(self.client.get(reverse("shirt_detail", args=["so-mi-xanh-navy"])), "RCL8IQPZ0244100")
        for slug, code in (("so-mi-chambray-hong-nhat", "RCH10MPB05C5800"), ("so-mi-formal-navy-slim-fit", "RCH10MPB05C4800")):
            d3 = self.client.get(reverse("shirt_detail", args=[slug]))
            self.assertContains(d3, code)
            self.assertContains(d3, "so-mi-chambray-hong-nhat-1.webp")
            self.assertContains(d3, "so-mi-formal-navy-slim-fit-1.webp")
        self.assertContains(self.client.get(reverse("shirt_detail", args=["so-mi-fil-a-fil-xanh-nhat"])), "RCB10LOD04P4800")
        silk = self.client.get(reverse("shirt_detail", args=["so-mi-evening-lua-nau-dam"]))
        self.assertContains(silk, "RCX00LOE41B2500")
        self.assertContains(silk, "Ưu tiên giặt khô chuyên dụng.")
        for slug, code in (("so-mi-evening-twill-nau-dam", "RCX00LOD0012500"), ("so-mi-formal-xanh-da-troi-french-cuff", "RCL8JYPZ0244900")):
            self.assertContains(self.client.get(reverse("shirt_detail", args=[slug])), code)
        d = self.client.get(reverse("shirt_detail", args=["so-mi-evening-den-french-cuff"]))
        for snippet in ("RCX00LPZ0241000", "3.900.000 ₫", 'data-size-option="40"', 'data-sg-row="40">',
                        'data-label-uk="15¾"', "<th scope=\"col\">Cổ</th>", "nước tối đa 30°C", "data-cart",
                        "data-tryon-open"):
            self.assertContains(d, snippet)
        self.assertNotContains(d, "size-guide-figure.webp")
        self.assertNotContains(d, 'data-size-option="50"')

    def test_trousers_page_and_size_guide_ready(self):
        from catalog.models import Product

        from . import product_details as pd

        r = self.client.get(reverse("trousers"))
        self.assertContains(r, "Quần âu")
        self.assertEqual(r.content.decode().count('class="pcard"'), 10)
        self.assertContains(self.client.get(reverse("trouser_detail", args=["quan-au-elba-iride-xanh-thep"])), "RP3I0LOAA1F4545")
        for slug, code in (("that-lung-nubuck-duc-lo-be", "OBLS0LPD7319600"), ("that-lung-nubuck-duc-lo-midnight", "OBLS0LPD7314000"),
                           ("that-lung-nubuck-duc-lo-nau", "OBLS0LPD7312000")):
            b3 = self.client.get(reverse("accessory_detail", args=[slug]))
            self.assertContains(b3, code)
            self.assertEqual(b3.content.decode().count("data-swatch="), 3)
        d = self.client.get(reverse("trouser_detail", args=["quan-au-tigullio-taupe"]))
        self.assertContains(d, "size-guide-trousers.webp")
        self.assertContains(d, ">1. Eo:</p>")
        self.assertNotContains(d, "data-sg-track")
        self.assertNotContains(d, "Dài trong")
        for snippet in ("RPC60NOCA619696", "4.900.000 ₫", "<th scope=\"col\">Hông</th>",
                        'data-label-uk="34"', "quan-au-tigullio-navy-1.webp"):
            self.assertContains(d, snippet)
        self.assertNotContains(d, "size-guide-figure.webp")
        self.assertContains(self.client.get(reverse("trouser_detail", args=["quan-au-tigullio-navy"])), "RPC60NOCA614100")
        for slug, code in (("quan-au-tigullio-zefiro-royal-blue", "RPC60MOA4784300"), ("quan-au-tigullio-tim-dam", "RPC60MODA615100"),
                           ("quan-au-elba-zefiro-petroleum", "RP3I0LOA4784646"), ("quan-au-elba-zefiro-taupe", "RP3I0LOA4782900")):
            self.assertContains(self.client.get(reverse("trouser_detail", args=[slug])), code)
        self.assertNotContains(self.client.get(reverse("suit_detail", args=["suit-navy-ke-o-chim"])), "size-guide-trousers.webp")
        for slug, code in (("quan-au-elba-trang-nga", "RP3I0LPC0249100"), ("quan-au-tigullio-sharkskin-taupe", "RPC60NO4A7R9700"),
                           ("quan-au-tigullio-gabardine-taupe", "RPC60LOEA369500")):
            self.assertContains(self.client.get(reverse("trouser_detail", args=[slug])), code)
        # suit vẫn giữ bảng 5 cột, đánh số và thanh trượt
        suit = self.client.get(reverse("suit_detail", args=["suit-navy-ke-o-chim"]))
        self.assertContains(suit, "data-sg-track")
        self.assertContains(suit, "1. Chiều rộng vai:")
        g = pd.get_details(Product(name="x", size_type="trousers"))["size_guide"]
        self.assertEqual(g["columns"], ["Eo", "Hông"])
        self.assertEqual(g["figure"], "images/size-guide-trousers.webp")
        self.assertFalse(g["scroll"])
        row44 = {row["size"]: row for row in g["rows"]}["44"]
        self.assertEqual(row44["values"], ['74 cm - 29.1"', '91 cm - 35.8"'])
        self.assertEqual({row["size"]: row for row in g["rows"]}["50"]["labels"]["UK"], "34")

    def test_accessories_ties(self):
        r = self.client.get(reverse("accessories"))
        self.assertEqual(r.content.decode().count('class="pcard"'), 14)
        for slug, code in (("kinh-mat-titan-hai-cau-vuong", "ODE400P3ZAF8111"), ("kinh-mat-titan-phi-cong-vang", "702445I3B008012")):
            g = self.client.get(reverse("accessory_detail", args=[slug]))
            self.assertContains(g, code)
            self.assertContains(g, "Không sử dụng dung môi.")
        for slug, code in (("that-lung-nubuck-duc-lo-be", "OBLS0LPD7319600"), ("that-lung-nubuck-duc-lo-midnight", "OBLS0LPD7314000"),
                           ("that-lung-nubuck-duc-lo-nau", "OBLS0LPD7312000")):
            b3 = self.client.get(reverse("accessory_detail", args=[slug]))
            self.assertContains(b3, code)
            self.assertEqual(b3.content.decode().count("data-swatch="), 3)
        self.assertContains(r, "ca-vat-tricot-xanh-thep-2.webp")
        # bộ lọc theo loại, không theo màu
        self.assertContains(r, "Loại sản phẩm")
        for t in ("Cà vạt", "Khăn cài túi", "Thắt lưng", "Kính mát"):
            self.assertContains(r, f'value="{t}" data-color-check')
        self.assertContains(r, 'data-colors="Kính mát"')
        self.assertContains(self.client.get(reverse("suits")), 'value="Xanh dương" data-color-check')
        self.assertContains(r, "that-lung-nubuck-duc-lo-nau-2.webp")
        belt = self.client.get(reverse("accessory_detail", args=["that-lung-da-be-van-hat-nau"]))
        for snippet in ("OBMM0LOE7352000", "Dưỡng da định kỳ", "that-lung-da-be-van-hat-den-1.webp"):
            self.assertContains(belt, snippet)
        # bấm ô màu của sản phẩm cùng dòng → thẻ đổi tên + liên kết sang sản phẩm đó
        navy_url = reverse("accessory_detail", args=["ca-vat-tricot-navy"])
        self.assertContains(r, f'data-title="Cà Vạt Lụa Dệt Kim Tricot Màu Xanh Navy" data-url="{navy_url}" data-slug="ca-vat-tricot-navy"')
        from catalog.models import Product

        nau = Product.objects.get(slug="ca-vat-tricot-nau")
        self.assertContains(r, f'data-card-cart\n                    data-product="{nau.pk}"')
        k = self.client.get(reverse("accessory_detail", args=["khan-cai-tui-det-kim-nau-xam"]))
        for snippet in ("O71B00PD40J2011", "33 × 33 cm", "khăn cài túi dệt kim", "khan-cai-tui-det-kim-navy-xam-1.webp"):
            self.assertContains(k, snippet)
        for slug, code in (("ca-vat-tricot-nau", "O90A00PD40I2000"), ("ca-vat-tricot-navy", "O90A00PD40I4000"),
                           ("ca-vat-tricot-xanh-thep", "O90A00PD40I4800")):
            t = self.client.get(reverse("accessory_detail", args=[slug]))
            self.assertContains(t, code)
            self.assertContains(t, "7 × 150 cm")
            self.assertEqual(t.content.decode().count("data-swatch="), 3)
            self.assertNotContains(t, "data-size-guide")
        d = self.client.get(reverse("accessory_detail", args=["ca-vat-lua-xep-ly-xam-hong"]))
        for snippet in ("OY1D00OD4175814", "2.900.000 ₫", "Còn 4 sản phẩm.", "8 × 150 cm", "data-cart",
                        "ca-vat-lua-xep-ly-xanh-ngoc-navy-1.webp", "giữ được nếp ly"):
            self.assertContains(d, snippet)
        for absent in ("data-size-option", "data-size-guide", 'id="size-guide"'):
            self.assertNotContains(d, absent)
        self.assertContains(d, "data-tryon-open")
        tryon = reverse("accessory_tryon", args=["ca-vat-lua-xep-ly-xam-hong"])
        self.assertRedirects(self.client.get(tryon),
                             reverse("accessory_detail", args=["ca-vat-lua-xep-ly-xam-hong"]) + "#thu-do-ao",
                             fetch_redirect_response=False)
        self.assertContains(self.client.get(reverse("accessory_detail", args=["ca-vat-lua-xep-ly-xanh-ngoc-navy"])), "OY1D00OD4174641")

    def test_empty_category_shows_update_notice(self):
        r = self.client.get(reverse("vests"))
        self.assertContains(r, "Bộ sưu tập đang được cập nhật")
        self.assertNotContains(r, 'class="pcard"')

    def test_suit_listing_has_ten_products_without_visible_count(self):
        r = self.client.get(reverse("suits"))
        self.assertEqual(r.content.decode().count('class="pcard"'), 13)
        self.assertNotContains(r, "sản phẩm</p>")
        self.assertContains(r, "site-header--overlay")
        self.assertContains(self.client.get(reverse("suit_detail", args=["suit-brunico-den-160"])), "RA000MP5ANA0000")
        self.assertNotContains(self.client.get(reverse("vests")), "site-header--overlay")
        self.assertContains(r, "Suit Plume Iride Màu Nâu Đậm, Len và Lụa")

    def test_detail_page(self):
        from catalog.models import Product

        pk = Product.objects.get(slug="suit-do-ruou-xuong-ca").pk
        r = self.client.get(reverse("suit_detail", args=["suit-do-ruou-xuong-ca"]))
        html = r.content.decode()
        for snippet in ("RA9U23OEA115100", "12.900.000 ₫", 'data-price-vnd="12900000"', "Chọn kích cỡ", 'data-size-option="48"',
                        "Hướng dẫn đo kích cỡ", f'data-product="{pk}"', "Thêm vào giỏ hàng", "Xem thêm",
                        "Hướng dẫn chăm sóc sản phẩm", "Ủi ở nhiệt độ tối đa 110°C.",
                        "Tình trạng còn hàng", "Chính sách giao hàng và đổi hàng",
                        "data-tryon-open", "Phom quần Theta"):
            self.assertIn(snippet, html)

    def test_all_suits_have_code_and_description(self):
        from catalog.models import Product

        for p in Product.objects.filter(category__slug="suits"):
            with self.subTest(p.slug):
                r = self.client.get(reverse("suit_detail", args=[p.slug]))
                self.assertEqual(r.status_code, 200)
                self.assertContains(r, "Xuất xứ")
                self.assertContains(r, 'class="pdp2__code"')

    def test_description_parser(self):
        from .product_details import format_price, parse_description

        blocks = parse_description("Đoạn.\nÁo blazer:\n* Một\n* Hai\nChất liệu: 100% len.")
        self.assertEqual([b["type"] for b in blocks], ["p", "heading", "list", "label"])
        self.assertEqual(blocks[2]["items"], ["Một", "Hai"])
        self.assertEqual(format_price(59500000), "59.500.000 ₫")


class SizeGuidePriceStockTests(TestCase):
    def test_size_guide_dialog_on_detail_page(self):
        r = self.client.get(reverse("suit_detail", args=["suit-navy-ke-o-chim"]))
        html = r.content.decode()
        for snippet in ('role="dialog"', "Hướng dẫn về kích cỡ", "data-sg-system", "data-sg-size",
                        ">50</option>", 'data-label-uk="40"', 'data-label-us="40R"', "tương ứng với kích cỡ bạn chọn",
                        "Cách đo", "size-guide-figure.webp", "1. Chiều rộng vai:", "5. Chiều dài tay áo:",
                        "trả sản phẩm miễn phí", 'aria-label="Đóng hướng dẫn kích cỡ"'):
            self.assertIn(snippet, html)
        # mỗi size của ô "Kích cỡ" đều có một dòng trong bảng
        for size in ("44", "50", "58"):
            self.assertIn(f'data-size-option="{size}"', html)
            self.assertIn(f'data-sg-row="{size}"', html)

    def test_chart_values(self):
        from .product_details import size_chart

        row = {r["size"]: r for r in size_chart()}["50"]
        self.assertEqual(row["values"][2], '100 cm - 39.4"')   # ngực = size × 2

    def test_every_suit_has_price_and_stock_at_most_five(self):
        from catalog.models import Product

        from .product_details import get_details

        for p in Product.objects.filter(category__slug="suits"):
            with self.subTest(p.slug):
                stock = p.stock_data
                self.assertGreater(p.price, 0)
                self.assertLessEqual(sum(stock.values()), 5)
                rows = get_details(p)["stock_rows"]
                self.assertEqual(sum(r["qty"] for r in rows), sum(stock.values()))


    def test_every_suit_has_trouser_photo(self):
        from catalog.models import Product

        for p in Product.objects.filter(category__slug="suits"):
            srcs = list(p.images.values_list("static_path", flat=True))
            self.assertTrue(any(s.endswith("-quan.webp") for s in srcs), p.slug)


class PolicyDrawerTests(TestCase):
    def test_policy_drawer_on_detail_page(self):
        html = self.client.get(reverse("suit_detail", args=["suit-navy-ke-o-chim"])).content.decode()
        for snippet in ("data-pol-trigger", 'id="policy-drawer"', 'data-pol-open="shipping"',
                        'data-pol-open="exchange"', 'data-pol-open="packaging"', "Trường hợp đặc biệt",
                        "LÀM THẾ NÀO" if False else "Làm thế nào để đổi sản phẩm?", "nct-packaging.webp",
                        "sắc xanh dương đậm đặc trưng"):
            self.assertIn(snippet, html)
        self.assertNotIn(f'href="{reverse("policies")}" class="pdp2__acc-link"', html)
