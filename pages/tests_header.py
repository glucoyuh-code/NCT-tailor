"""Các nút trên header: tìm kiếm, tài khoản, đặt lịch, giỏ hàng."""

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Product, ProductColor


class SearchTests(TestCase):
    def results(self, q):
        ctx = self.client.get(reverse("search"), {"q": q}).context
        return [p["name"] for p in ctx["products"]], [p["name"] for p in ctx["pages"]]

    def test_vietnamese_queries_with_or_without_accents(self):
        cases = {
            "vest cưới": "Vest cưới", "vest cuoi": "Vest cưới", "sơ mi": "Áo sơ mi",
            "sửa đồ": "Chỉnh sửa & hậu mãi", "đặt lịch": "Đặt lịch hẹn", "giỏ hàng": "Giỏ hàng",
            "bespoke": "May đo cá nhân & Bespoke", "đồng phục": "May đo theo nhóm", "DỊCH VỤ": "Tất cả dịch vụ",
        }
        for q, expected in cases.items():
            with self.subTest(q):
                self.assertIn(expected, self.results(q)[1])

    def test_finds_real_products_by_name_and_colour(self):
        products, _ = self.results("plume tím")
        self.assertEqual(products, ["Suit Plume tím đậm vân xương cá Super 160's"])
        self.assertIn("Suit Brunico xám vân sharkskin len Escorial", self.results("xam")[0])
        found = self.results("suit")[0]
        suits = list(Product.objects.filter(category__slug="suits").values_list("name", flat=True))
        self.assertEqual(len(suits), 13)
        for name in suits:  # mọi suit đều tìm thấy (kèm vest cưới có chữ "suit")
            self.assertIn(name, found)
        r = self.client.get(reverse("search"), {"q": "xuong ca"})
        self.assertContains(r, "/suits/suit-do-ruou-xuong-ca/")
        self.assertContains(r, "12.900.000 ₫")

    def test_new_product_found_and_hidden_product_not(self):
        shirts = Category.objects.get(slug="shirts")
        p = Product.objects.create(category=shirts, name="Sơ mi Oxford", price=Decimal("650000"))
        ProductColor.objects.create(product=p, name="Trắng", hex="#ffffff", group="Trắng")
        self.assertIn("Sơ mi Oxford", self.results("oxford trang")[0])
        self.assertContains(self.client.get(reverse("search"), {"q": "oxford"}), "650.000 ₫")
        Product.objects.filter(pk=p.pk).update(is_visible=False)
        self.assertEqual(self.results("oxford")[0], [])
        Product.objects.filter(slug="suit-do-ruou-xuong-ca").update(is_visible=False)
        self.assertNotIn("Suit Plume tím đậm vân xương cá Super 160's", self.results("plume")[0])

    def test_no_result_and_empty_and_long_query(self):
        self.assertContains(self.client.get(reverse("search"), {"q": "qwertyzz"}), "Không tìm thấy kết quả")
        r = self.client.get(reverse("search"))
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "kết quả cho")
        self.assertEqual(self.client.get(reverse("search"), {"q": "a" * 5000}).status_code, 200)
        self.assertContains(self.client.get(reverse("search"), {"q": "<script>alert(1)</script>"}), "&lt;script&gt;")


class HeaderToolsTests(TestCase):
    def test_all_four_tools_present_and_working(self):
        html = self.client.get("/").content.decode()
        for href in (reverse("search"), reverse("account"), reverse("appointment"), reverse("cart")):
            self.assertIn(f'href="{href}"', html)
        self.assertIn('aria-label="Đăng nhập / Đăng ký"', html)
        self.assertRedirects(self.client.get(reverse("account")), f"{reverse('account_login')}?next=/account/")
        self.assertEqual(self.client.get(reverse("appointment")).status_code, 200)
        self.assertEqual(self.client.get(reverse("cart")).status_code, 200)

    def test_cart_badge_counts_items(self):
        self.assertNotIn("tool__badge", self.client.get("/").content.decode())
        self.assertContains(self.client.get("/"), 'aria-label="Giỏ hàng (trống)"')
        p = Product.objects.get(slug="suit-do-ruou-xuong-ca")
        Product.objects.filter(pk=p.pk).update(price=Decimal("9500000"), sell_online=True)
        self.client.post(reverse("cart_add"), {"product": p.pk, "quantity": "3"})
        html = self.client.get("/").content.decode()
        self.assertIn('aria-label="Giỏ hàng (3 sản phẩm)"', html)
        self.assertIn('<span class="tool__badge" aria-hidden="true">3</span>', html)
        self.client.post(reverse("cart_add"), {"product": p.pk, "quantity": "10"})
        self.assertIn(">9+</span>", self.client.get("/").content.decode())

    def test_mobile_css_keeps_account_and_cart(self):
        from pathlib import Path
        css = Path("static/css/style.css").read_text()
        self.assertNotRegex(css, r"\.tool--account,\s*\.tool--cart\s*\{\s*display:\s*none")


class BookingStylesTests(TestCase):
    """Form đặt lịch dùng ở /appointment/ nên CSS phải nằm trong style.css (tải mọi trang), không chỉ home.css."""

    def test_booking_form_styles_are_global(self):
        from pathlib import Path
        html = self.client.get(reverse("appointment")).content.decode()
        self.assertIn('class="bk', html)
        self.assertIn("css/style.css", html)
        self.assertNotIn("css/home.css", html)
        style = Path("static/css/style.css").read_text()
        for selector in (".bk {", ".bk__grid {", ".bk__field input,", ".bk__steplabel {", ".bk--dark {"):
            self.assertIn(selector, style)
        self.assertNotIn(".bk__", Path("static/css/home.css").read_text())


class MobileHomepageCssTests(TestCase):
    """Điện thoại: header không để logo dính 4 nút; trang chủ có khối CSS thu gọn riêng."""

    def test_mobile_rules_present(self):
        from pathlib import Path
        style = Path("static/css/style.css").read_text()
        home = Path("static/css/home.css").read_text()
        self.assertIn("grid-template-columns: auto 1fr auto;", style)
        self.assertIn("ĐIỆN THOẠI (≤ 640px): thu nhỏ & cân đối", home)
        self.assertIn("--section: 60px;", home)
        self.assertIn("grid-template-columns: 1fr 1fr;", style)        # form đặt lịch 2 cột trên điện thoại
