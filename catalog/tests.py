"""Sản phẩm & CMS: dữ liệu chuyển từ website, trang công khai, Admin và dữ liệu sai."""

import base64
import shutil
import tempfile
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from backoffice.permissions import ROLE_GROUPS

from .models import Category, Product, ProductImage

TEMP_MEDIA = tempfile.mkdtemp()
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


def png(name="a.png"):
    return SimpleUploadedFile(name, PNG, content_type="image/png")


def staff(username="nv", role="store"):
    user = get_user_model().objects.create_user(username, password="x", is_staff=True)
    if role:
        group, _ = Group.objects.get_or_create(name=ROLE_GROUPS[role])
        user.groups.add(group)
    return user


class ImportedProductsTests(TestCase):
    """Migration đã chép 7 suit ban đầu + sản phẩm của giao diện mới (0005)."""

    def test_products_imported_with_colors_images_and_tryon(self):
        counts = {c.slug: c.products.count() for c in Category.objects.all()}
        self.assertEqual(counts, {"suits": 13, "weddings": 10, "shirts": 10, "vests": 0,
                                  "trousers": 10, "accessories": 14})
        p = Product.objects.get(slug="suit-do-ruou-xuong-ca")
        self.assertEqual(p.name, "Suit Plume tím đậm vân xương cá Super 160's")
        self.assertEqual(p.price, Decimal("12900000"))
        self.assertTrue(p.sell_online)
        self.assertEqual((p.code, p.size_type, p.stock), ("RA9U23OEA115100", "suit", "48:1, 50:2, 52:1"))
        self.assertEqual(p.colors.get().hex, "#4a2c33")
        self.assertEqual(p.images.count(), 3)  # thêm ảnh quần
        self.assertEqual(Product.objects.get(slug="suit-plume-nau-dam-len-lua").name,
                         "Suit Plume Iride Màu Nâu Đậm, Len và Lụa")
        tie = Product.objects.get(slug="ca-vat-lua-xep-ly-xam-hong")
        self.assertEqual((tie.size_type, tie.stock_data, tie.care_key), ("one_size", 4, "tie"))
        self.assertEqual(p.images.first().url, "/static/images/products/suit-do-ruou-xuong-ca-1.webp")
        self.assertEqual(
            set(Category.objects.values_list("slug", flat=True)),
            {"suits", "weddings", "shirts", "vests", "trousers", "accessories"},
        )

    def test_public_pages_still_work(self):
        r = self.client.get("/suits/")
        self.assertEqual(len(r.context["products"]), 13)
        self.assertContains(r, "/static/images/products/suit-do-ruou-xuong-ca-1.webp")
        self.assertContains(r, 'href="/suits/suit-do-ruou-xuong-ca/"')
        d = self.client.get("/suits/suit-do-ruou-xuong-ca/")
        self.assertContains(d, "12.900.000 ₫")
        # Thử đồ ảo AI là popup trên trang chi tiết; địa chỉ demo cũ chuyển về đó.
        self.assertContains(d, "data-tryon-open")
        self.assertRedirects(self.client.get("/suits/suit-do-ruou-xuong-ca/thu-do-ao/"),
                             "/suits/suit-do-ruou-xuong-ca/#thu-do-ao", fetch_redirect_response=False)
        self.assertRedirects(self.client.get("/suits/suit-plume-be-hai-hang-khuy/thu-do-ao/"),
                             "/suits/suit-plume-be-hai-hang-khuy/#thu-do-ao", fetch_redirect_response=False)
        self.assertEqual(self.client.get("/suits/khong-ton-tai/").status_code, 404)


class PublicVisibilityTests(TestCase):
    def setUp(self):
        self.product = Product.objects.get(slug="suit-do-ruou-xuong-ca")

    def test_price_shown_when_set(self):
        Product.objects.filter(pk=self.product.pk).update(price=Decimal("9500000"))
        self.assertContains(self.client.get(self.product.get_absolute_url()), "9.500.000 ₫")

    def test_hidden_product_disappears(self):
        Product.objects.filter(pk=self.product.pk).update(is_visible=False)
        self.assertEqual(self.client.get("/suits/suit-do-ruou-xuong-ca/").status_code, 404)
        self.assertEqual(len(self.client.get("/suits/").context["products"]), 12)

    def test_hidden_category_hides_everything(self):
        Category.objects.filter(slug="suits").update(is_visible=False)
        self.assertEqual(self.client.get("/suits/").status_code, 404)
        self.assertEqual(self.client.get("/suits/suit-do-ruou-xuong-ca/").status_code, 404)

    def test_builtin_category_short_route(self):
        shirts = Category.objects.get(slug="shirts")
        self.assertEqual(shirts.get_absolute_url(), "/shirts/")
        p = Product.objects.create(category=shirts, name="Sơ mi Oxford trắng", size_type="shirt")
        ProductImage.objects.create(product=p, static_path="images/products/suit-do-ruou-xuong-ca-1.webp", alt="Sơ mi")
        self.assertEqual(p.slug, "so-mi-oxford-trang")
        self.assertEqual(p.get_absolute_url(), "/shirts/so-mi-oxford-trang/")
        r = self.client.get(p.get_absolute_url())
        self.assertContains(r, "Sơ mi Oxford trắng")
        self.assertContains(r, 'href="/shirts/"')
        self.assertContains(r, 'data-size-option="38"')  # size sơ mi
        self.assertEqual(self.client.get("/suits/so-mi-oxford-trang/").status_code, 404)

    def test_new_category_route(self):
        """Danh mục tạo mới trong Admin dùng /products/<slug>/."""
        cat = Category.objects.create(name="Áo khoác", slug="ao-khoac")
        self.assertEqual(cat.get_absolute_url(), "/products/ao-khoac/")
        self.assertContains(self.client.get("/products/ao-khoac/"), "Bộ sưu tập đang được cập nhật.")
        p = Product.objects.create(category=cat, name="Áo khoác dạ")
        ProductImage.objects.create(product=p, static_path="images/products/suit-do-ruou-xuong-ca-1.webp", alt="Áo")
        self.assertEqual(p.get_absolute_url(), "/products/ao-khoac/ao-khoac-da/")
        r = self.client.get(p.get_absolute_url())
        self.assertContains(r, "Áo khoác dạ")
        self.assertContains(r, 'href="/products/ao-khoac/"')
        self.assertEqual(self.client.get("/products/suits/ao-khoac-da/").status_code, 404)


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ProductAdminTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.user = staff()
        self.client.force_login(self.user)
        self.shirts = Category.objects.get(slug="shirts")

    def payload(self, **extra):
        data = {
            "name": "Sơ mi Oxford", "category": self.shirts.pk, "slug": "", "price": "",
            "description": "", "is_visible": "on", "sort_order": "0",
            "colors-TOTAL_FORMS": "1", "colors-INITIAL_FORMS": "0", "colors-MIN_NUM_FORMS": "0", "colors-MAX_NUM_FORMS": "1000",
            "colors-0-name": "Trắng", "colors-0-hex": "#ffffff", "colors-0-group": "Trắng", "colors-0-sort_order": "0",
            "images-TOTAL_FORMS": "1", "images-INITIAL_FORMS": "0", "images-MIN_NUM_FORMS": "0", "images-MAX_NUM_FORMS": "1000",
            "images-0-image": png(), "images-0-alt": "Sơ mi Oxford trắng", "images-0-color": "", "images-0-sort_order": "0",
        }
        data.update(extra)
        return data

    def test_list_and_permissions(self):
        r = self.client.get(reverse("backoffice:product_list"))
        self.assertEqual(r.context["total"], 57)
        self.assertEqual(r.context["no_price"], 0)  # mọi sản phẩm nhập sẵn đều có giá tạm
        self.client.logout()
        self.assertEqual(self.client.get(reverse("backoffice:product_list")).status_code, 302)
        self.client.force_login(staff("kho", role="warehouse"))
        self.assertEqual(self.client.get(reverse("backoffice:product_list")).status_code, 403)

    def test_create_product_with_image_and_price(self):
        r = self.client.post(reverse("backoffice:product_create"), self.payload(price="650000", sell_online="on"))
        p = Product.objects.get(name="Sơ mi Oxford")
        self.assertRedirects(r, reverse("backoffice:product_edit", args=[p.pk]))
        self.assertEqual((p.price, p.sell_online, p.slug), (Decimal("650000"), True, "so-mi-oxford"))
        self.assertTrue(p.images.get().image.name.startswith("products/"))
        self.assertEqual(p.colors.get().name, "Trắng")
        page = self.client.get("/products/shirts/so-mi-oxford/")
        self.assertContains(page, "650.000 ₫")
        self.assertContains(page, "/media/products/")

    def test_invalid_data(self):
        cases = {
            "online without price": ({"sell_online": "on"}, "Cần nhập giá trước khi cho phép mua online."),
            "zero price": ({"price": "0"}, "Giá phải lớn hơn 0"),
            "negative price": ({"price": "-5"}, "Giá phải lớn hơn 0"),
            "duplicate slug": ({"slug": "suit-do-ruou-xuong-ca"}, "Đường dẫn đã được dùng"),
            "bad hex": ({"colors-0-hex": "red"}, "Mã màu dạng #RRGGBB."),
            "no category": ({"category": ""}, "This field is required"),
            "visible without image": ({"images-0-image": "", "images-0-alt": ""}, "phải có ít nhất một ảnh"),
        }
        for label, (extra, message) in cases.items():
            with self.subTest(label):
                r = self.client.post(reverse("backoffice:product_create"), self.payload(**extra))
                self.assertEqual(r.status_code, 200)
                self.assertContains(r, message)
        self.assertEqual(Product.objects.count(), 57)

    def test_image_too_large(self):
        big = SimpleUploadedFile("big.png", PNG + b"0" * (5 * 1024 * 1024), content_type="image/png")
        r = self.client.post(reverse("backoffice:product_create"), self.payload(**{"images-0-image": big}))
        self.assertContains(r, "Ảnh tối đa 5 MB.")

    def test_not_an_image(self):
        fake = SimpleUploadedFile("x.png", b"not an image", content_type="image/png")
        r = self.client.post(reverse("backoffice:product_create"), self.payload(**{"images-0-image": fake}))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Product.objects.count(), 57)

    def test_hidden_product_without_image_allowed_but_cannot_be_shown(self):
        self.client.post(reverse("backoffice:product_create"),
                         self.payload(is_visible="", **{"images-0-image": "", "images-0-alt": ""}))
        p = Product.objects.get(name="Sơ mi Oxford")
        self.assertFalse(p.is_visible)
        r = self.client.post(reverse("backoffice:product_toggle_visibility", args=[p.pk]), follow=True)
        self.assertContains(r, "Cần thêm ít nhất một ảnh")
        p.refresh_from_db()
        self.assertFalse(p.is_visible)

    def test_edit_existing_product_keeps_static_images(self):
        p = Product.objects.get(slug="suit-do-ruou-xuong-ca")
        r = self.client.get(reverse("backoffice:product_edit", args=[p.pk]))
        images = r.context["images"]
        colors = r.context["colors"]
        data = {"name": p.name, "category": p.category_id, "slug": p.slug, "price": "12000000",
                "description": "Len Super 160's", "is_visible": "on", "sort_order": "0"}
        for fs, prefix in ((colors, "colors"), (images, "images")):
            n = fs.initial_form_count()      # chỉ gửi các dòng đã có, bỏ dòng trống
            data.update({f"{prefix}-TOTAL_FORMS": str(n), f"{prefix}-INITIAL_FORMS": str(n),
                         f"{prefix}-MIN_NUM_FORMS": "0", f"{prefix}-MAX_NUM_FORMS": "1000"})
            for i, f in enumerate(fs.forms[:n]):
                for name in f.fields:
                    if name in ("DELETE", "image"):
                        continue
                    if name == "id":
                        value = f.instance.pk
                    elif name == "product":
                        value = p.pk
                    else:
                        value = f.initial.get(name, "")
                    data[f"{prefix}-{i}-{name}"] = "" if value is None else value
        r = self.client.post(reverse("backoffice:product_edit", args=[p.pk]), data)
        self.assertEqual(r.status_code, 302, r.context and [r.context["form"].errors, r.context["images"].errors])
        p.refresh_from_db()
        self.assertEqual(p.price, Decimal("12000000"))
        self.assertEqual(p.images.count(), 3)
        self.assertContains(self.client.get(p.get_absolute_url()), "12.000.000 ₫")

    def test_category_management(self):
        url = reverse("backoffice:category_list")
        self.client.post(url, {"name": "Cà vạt", "slug": "", "description": "", "sort_order": "7", "is_visible": "on"})
        self.assertTrue(Category.objects.filter(slug="ca-vat").exists())
        r = self.client.post(url, {"name": "Trùng", "slug": "shirts", "sort_order": "1"})
        self.assertContains(r, "Đường dẫn đã được dùng cho danh mục khác.")
        suits = Category.objects.get(slug="suits")
        self.client.post(reverse("backoffice:category_edit", args=[suits.pk]),
                         {"name": "Suit may đo", "slug": "doi-duong-dan", "sort_order": "1", "is_visible": "on"})
        suits.refresh_from_db()
        self.assertEqual((suits.name, suits.slug), ("Suit may đo", "suits"))   # /suits/ cố định
