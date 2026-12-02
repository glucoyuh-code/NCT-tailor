"""Thử đồ ảo AI: kiểm tra ảnh, đồng ý, lưu tạm, phân quyền xem/xóa (Gemini được giả lập)."""

import io
import os
import shutil
import tempfile
import time
from unittest import mock

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from . import tryon_ai

SLUG = "suit-navy-ke-o-chim"


def png_bytes(size=(600, 900), fmt="PNG"):
    buf = io.BytesIO()
    Image.new("RGB", size, (40, 60, 90)).save(buf, format=fmt)
    return buf.getvalue()


def upload(name="me.png", data=None, ctype="image/png"):
    return SimpleUploadedFile(name, png_bytes() if data is None else data, content_type=ctype)


TMP = tempfile.mkdtemp(prefix="tryon-test-")


@override_settings(TRYON_TMP_DIR=TMP, TRYON_RATE_LIMIT=100)
class TryOnTests(TestCase):
    def setUp(self):
        cache.clear()
        self.url = reverse("product_tryon_generate", args=["suits", SLUG])

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP, ignore_errors=True)

    def post(self, **extra):
        data = {"consent": "yes", "photo": upload()}
        data.update(extra)
        return self.client.post(self.url, data)

    # --- trang sản phẩm
    def test_product_page_has_button_and_no_key_in_html(self):
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "secret-test-key"}):
            html = self.client.get(reverse("suit_detail", args=[SLUG])).content.decode()
        self.assertIn("data-tryon-open", html)
        self.assertNotIn("secret-test-key", html)

    def test_old_demo_url_redirects_to_popup(self):
        r = self.client.get(reverse("suit_tryon", args=[SLUG]))
        self.assertRedirects(r, reverse("suit_detail", args=[SLUG]) + "#thu-do-ao", fetch_redirect_response=False)

    # --- kiểm tra đầu vào
    def test_requires_consent(self):
        r = self.post(consent="")
        self.assertEqual((r.status_code, r.json()["code"]), (400, "no_consent"))

    def test_missing_file(self):
        r = self.client.post(self.url, {"consent": "yes"})
        self.assertEqual(r.json()["code"], "missing_file")

    def test_rejects_wrong_extension(self):
        r = self.post(photo=upload(name="me.gif", ctype="image/gif"))
        self.assertEqual((r.status_code, r.json()["code"]), (415, "bad_type"))

    def test_rejects_fake_image_content(self):
        r = self.post(photo=upload(data=b"<?php echo 1; ?>" * 50))
        self.assertEqual((r.status_code, r.json()["code"]), (415, "bad_content"))

    def test_rejects_webp_renamed_png(self):
        r = self.post(photo=upload(data=png_bytes(fmt="WEBP")))
        self.assertEqual(r.json()["code"], "bad_content")

    @override_settings(TRYON_MAX_UPLOAD_MB=0)
    def test_rejects_too_large(self):
        self.assertEqual(self.post().json()["code"], "too_large")

    def test_rejects_too_small(self):
        r = self.post(photo=upload(data=png_bytes(size=(100, 120))))
        self.assertEqual(r.json()["code"], "too_small")

    def test_not_configured_without_key(self):
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
            r = self.post()
        self.assertEqual((r.status_code, r.json()["code"]), (503, "not_configured"))

    def test_garment_from_uploaded_media_image(self):
        """Ảnh sản phẩm tải lên qua Admin (media/) cũng dùng được để thử đồ."""
        from catalog.models import Product, ProductImage

        product = Product.objects.get(slug=SLUG)
        media = tempfile.mkdtemp(prefix="tryon-media-")
        self.addCleanup(shutil.rmtree, media, True)
        with self.settings(MEDIA_ROOT=media):
            product.images.all().delete()
            ProductImage.objects.create(
                product=product, alt="Ảnh tải lên",
                image=SimpleUploadedFile("suit.png", png_bytes(), content_type="image/png"),
            )
            garment, color_name = tryon_ai.product_image(Product.objects.get(slug=SLUG))
        self.assertTrue(garment.startswith(b"\xff\xd8"))
        self.assertEqual(color_name, "")

    def test_product_without_images(self):
        from catalog.models import Product

        product = Product.objects.get(slug=SLUG)
        product.images.all().delete()
        with self.assertRaises(tryon_ai.TryOnError) as ctx:
            tryon_ai.product_image(product)
        self.assertEqual(ctx.exception.code, "no_product_image")

    def test_every_category_has_tryon(self):
        """Sản phẩm danh mục khác (sơ mi) cũng có nút, endpoint và prompt riêng."""
        from catalog.models import Category, Product, ProductImage

        shirt = Product.objects.create(category=Category.objects.get(slug="shirts"), name="Sơ mi Oxford")
        ProductImage.objects.create(product=shirt, alt="Sơ mi", static_path="images/products/suit-navy-ke-o-chim-1.webp")
        html = self.client.get(shirt.get_absolute_url()).content.decode()
        self.assertIn("data-tryon-open", html)
        self.assertIn(reverse("product_tryon_generate", args=["shirts", shirt.slug]), html)
        self.assertRedirects(self.client.get(f"/products/shirts/{shirt.slug}/thu-do-ao/"),
                             shirt.get_absolute_url() + "#thu-do-ao", fetch_redirect_response=False)
        with mock.patch.object(tryon_ai, "generate", return_value=(png_bytes(), "image/png")) as gen:
            r = self.client.post(reverse("product_tryon_generate", args=["shirts", shirt.slug]),
                                 {"consent": "yes", "photo": upload()})
        self.assertEqual(r.status_code, 200, r.content)
        prompt = gen.call_args.args[2]
        self.assertIn("NCT Tailor shirt", prompt)
        self.assertIn("Replace only the shirt", prompt)

    def test_prompt_per_category(self):
        self.assertIn("Replace only the trousers", tryon_ai.build_prompt("Q", "", "trousers"))
        self.assertIn("Add the accessory", tryon_ai.build_prompt("Cà vạt", "Đỏ", "accessories"))
        self.assertIn("colour: Đỏ", tryon_ai.build_prompt("Cà vạt", "Đỏ", "accessories"))
        self.assertIn("NCT Tailor garment", tryon_ai.build_prompt("X", "", "danh-muc-moi"))

    def test_unknown_product_404(self):
        r = self.client.post(reverse("product_tryon_generate", args=["suits", "khong-co"]), {"consent": "yes"})
        self.assertEqual(r.status_code, 404)

    # --- thành công, xem, tải, xóa
    @mock.patch.object(tryon_ai, "generate", return_value=(png_bytes(), "image/png"))
    def test_success_flow(self, gen):
        from catalog.models import ProductColor

        color = ProductColor.objects.get(product__slug=SLUG, name="Xanh midnight")
        r = self.post(color=str(color.pk))
        self.assertEqual(r.status_code, 200, r.content)
        data = r.json()
        person, garment, prompt = gen.call_args.args
        self.assertTrue(person.startswith(b"\xff\xd8"))  # ảnh khách đã mã hóa lại JPEG
        self.assertTrue(garment.startswith(b"\xff\xd8"))
        self.assertIn("Xanh midnight", prompt)

        img = self.client.get(data["result_url"])
        self.assertEqual((img.status_code, img["Content-Type"]), (200, "image/png"))
        self.assertIn("no-store", img["Cache-Control"])
        dl = self.client.get(data["download_url"])
        self.assertIn("attachment", dl["Content-Disposition"])

        # Phiên khác không xem / xóa được
        other = self.client_class()
        self.assertEqual(other.get(data["result_url"]).status_code, 404)
        self.assertFalse(other.post(data["delete_url"]).json()["deleted"])

        # Chủ ảnh xóa được, sau đó ảnh biến mất
        self.assertTrue(self.client.post(data["delete_url"]).json()["deleted"])
        self.assertEqual(self.client.get(data["result_url"]).status_code, 404)

    @mock.patch.object(tryon_ai, "generate", return_value=(png_bytes(), "image/png"))
    def test_expired_results_are_cleaned(self, _gen):
        data = self.post().json()
        rid = data["result_url"].rstrip("/").split("/")[-1]
        path = tryon_ai._result_path(rid)
        old = time.time() - 3600
        os.utime(path, (old, old))
        self.assertEqual(self.client.get(data["result_url"]).status_code, 404)
        self.assertFalse(path.exists())

    def test_cleanup_command(self):
        path = tryon_ai.tmp_dir() / ("a" * 32 + ".png")
        path.write_bytes(b"x")
        old = time.time() - 3600
        os.utime(path, (old, old))
        self.assertGreaterEqual(tryon_ai.cleanup_expired(), 1)
        self.assertFalse(path.exists())

    def test_result_id_cannot_escape_folder(self):
        self.assertIsNone(tryon_ai._result_path("../../config/settings"))

    @override_settings(TRYON_RATE_LIMIT=1)
    @mock.patch.object(tryon_ai, "generate", return_value=(png_bytes(), "image/png"))
    def test_rate_limit(self, _gen):
        self.assertEqual(self.post().status_code, 200)
        r = self.post()
        self.assertEqual((r.status_code, r.json()["code"]), (429, "rate_limited"))

    @mock.patch.object(tryon_ai, "generate", side_effect=tryon_ai.TryOnError("Hệ thống đang quá tải.", 429, "busy"))
    def test_gemini_error_is_friendly_json(self, _gen):
        r = self.post()
        self.assertEqual((r.status_code, r.json()["error"]), (429, "Hệ thống đang quá tải."))


class GenerateTests(TestCase):
    """generate(): ánh xạ phản hồi/lỗi của SDK google-genai (client giả lập)."""

    def run_with(self, response=None, error=None):
        client = mock.MagicMock()
        if error:
            client.models.generate_content.side_effect = error
        else:
            client.models.generate_content.return_value = response
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "k"}), \
                mock.patch("google.genai.Client", return_value=client):
            return tryon_ai.generate(b"p", b"g", "prompt"), client

    def test_returns_image_bytes(self):
        part = mock.Mock(inline_data=mock.Mock(data=b"IMG", mime_type="image/png"))
        resp = mock.Mock(candidates=[mock.Mock(content=mock.Mock(parts=[part]))])
        (data, mime), client = self.run_with(response=resp)
        self.assertEqual((data, mime), (b"IMG", "image/png"))
        kwargs = client.models.generate_content.call_args.kwargs
        self.assertEqual(kwargs["model"], tryon_ai.model_name())
        self.assertEqual(len(kwargs["contents"]), 3)  # prompt + ảnh khách + ảnh sản phẩm

    def test_no_image_in_response(self):
        part = mock.Mock(inline_data=None)
        resp = mock.Mock(candidates=[mock.Mock(content=mock.Mock(parts=[part]), finish_reason="SAFETY")])
        with self.assertRaises(tryon_ai.TryOnError) as ctx:
            self.run_with(response=resp)
        self.assertEqual(ctx.exception.code, "no_image")

    def test_api_errors_are_mapped(self):
        from google.genai import errors

        for http, code in [(429, "busy"), (403, "auth"), (400, "rejected"), (500, "upstream")]:
            err = errors.APIError(http, {"error": {"message": "x", "status": "S"}})
            with self.assertRaises(tryon_ai.TryOnError) as ctx:
                self.run_with(error=err)
            self.assertEqual(ctx.exception.code, code)

    def test_network_error(self):
        with self.assertRaises(tryon_ai.TryOnError) as ctx:
            self.run_with(error=TimeoutError())
        self.assertEqual(ctx.exception.code, "timeout")
