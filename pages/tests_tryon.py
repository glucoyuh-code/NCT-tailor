"""Thử đồ ảo AI: kiểm tra ảnh, đồng ý, lưu tạm, phân quyền xem/xóa (Wearo được giả lập)."""

import base64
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
        with mock.patch.dict(os.environ, {"WEARO_API_KEY": "secret-test-key"}):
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
        response = self.post()
        self.assertEqual((response.status_code, response.json()["code"]), (413, "too_large"))

    @override_settings(FILE_UPLOAD_MAX_MEMORY_SIZE=1)
    @mock.patch("django.core.files.uploadhandler.TemporaryFileUploadHandler.new_file")
    @mock.patch.object(tryon_ai, "generate", return_value=png_bytes())
    def test_photo_stays_in_memory_when_django_would_use_disk(self, generate, temporary_upload):
        self.assertEqual(self.post().status_code, 200)
        temporary_upload.assert_not_called()
        generate.assert_called_once()

    @mock.patch.object(tryon_ai, "generate")
    def test_generate_requires_csrf_token(self, generate):
        client = self.client_class(enforce_csrf_checks=True)
        data = {"consent": "yes", "photo": upload()}
        self.assertEqual(client.post(self.url, data).status_code, 403)
        generate.assert_not_called()

        client.get(reverse("suit_detail", args=[SLUG]))
        generate.return_value = png_bytes()
        token = client.cookies["csrftoken"].value
        data["photo"] = upload()
        self.assertEqual(client.post(self.url, data, HTTP_X_CSRFTOKEN=token).status_code, 200)

    def test_rejects_too_small(self):
        r = self.post(photo=upload(data=png_bytes(size=(100, 120))))
        self.assertEqual(r.json()["code"], "too_small")

    def test_not_configured_without_key(self):
        with mock.patch.dict(os.environ, {"WEARO_API_KEY": ""}):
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
        """Sản phẩm danh mục khác (sơ mi) cũng có nút, endpoint và danh mục riêng."""
        from catalog.models import Category, Product, ProductImage

        shirt = Product.objects.create(category=Category.objects.get(slug="shirts"), name="Sơ mi Oxford")
        ProductImage.objects.create(product=shirt, alt="Sơ mi", static_path="images/products/suit-navy-ke-o-chim-1.webp")
        html = self.client.get(shirt.get_absolute_url()).content.decode()
        self.assertIn("data-tryon-open", html)
        self.assertIn(reverse("product_tryon_generate", args=["shirts", shirt.slug]), html)
        self.assertRedirects(self.client.get(f"/products/shirts/{shirt.slug}/thu-do-ao/"),
                             shirt.get_absolute_url() + "#thu-do-ao", fetch_redirect_response=False)
        with mock.patch.object(tryon_ai, "generate", return_value=png_bytes()) as gen:
            r = self.client.post(reverse("product_tryon_generate", args=["shirts", shirt.slug]),
                                 {"consent": "yes", "photo": upload()})
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(gen.call_args.args[2], "shirts")

    def test_unknown_product_404(self):
        r = self.client.post(reverse("product_tryon_generate", args=["suits", "khong-co"]), {"consent": "yes"})
        self.assertEqual(r.status_code, 404)

    # --- thành công, xem, tải, xóa
    @mock.patch.object(tryon_ai, "generate", return_value=png_bytes())
    def test_success_flow(self, gen):
        from catalog.models import ProductColor

        color = ProductColor.objects.get(product__slug=SLUG, name="Xanh midnight")
        r = self.post(color=str(color.pk))
        self.assertEqual(r.status_code, 200, r.content)
        data = r.json()
        person, garment, category = gen.call_args.args
        self.assertTrue(person.startswith(b"\xff\xd8"))  # ảnh khách đã mã hóa lại JPEG
        self.assertTrue(garment.startswith(b"\xff\xd8"))
        self.assertEqual(category, "suits")
        expected_garment, _ = tryon_ai.product_image(color.product, str(color.pk))
        self.assertEqual(garment, expected_garment)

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

    @mock.patch.object(tryon_ai, "generate", return_value=png_bytes())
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
    @mock.patch.object(tryon_ai, "generate", return_value=png_bytes())
    def test_rate_limit(self, _gen):
        self.assertEqual(self.post().status_code, 200)
        r = self.post()
        self.assertEqual((r.status_code, r.json()["code"]), (429, "rate_limited"))

    @mock.patch.object(tryon_ai, "generate", side_effect=tryon_ai.TryOnError("Hệ thống đang quá tải.", 429, "busy"))
    def test_wearo_error_is_friendly_json(self, _gen):
        r = self.post()
        self.assertEqual((r.status_code, r.json()["error"]), (429, "Hệ thống đang quá tải."))


@override_settings(WEARO_RESULT_HOST="results.example.com", WEARO_ORIGIN="https://shop.example.com")
class GenerateTests(TestCase):
    result_url = "https://results.example.com/storage/v1/object/public/try-on-results/account/result.jpg"
    photo = b"photo" * 300
    garment = b"garment" * 300

    def setUp(self):
        self.enterContext(mock.patch.dict(os.environ, {"WEARO_API_KEY": "wearo_test"}))
        self.post = self.enterContext(mock.patch("pages.tryon_ai.requests.post"))
        self.get = self.enterContext(mock.patch("pages.tryon_ai.requests.get"))
        self.reply = self.post.return_value.__enter__.return_value
        self.reply.status_code = 200
        self.reply.json.return_value = {"success": True, "resultUrl": self.result_url}

    def generate(self):
        return tryon_ai.generate(self.photo, self.garment, "weddings")

    def test_sends_standard_tryon_and_downloads_without_api_key(self):
        download = self.get.return_value.__enter__.return_value
        download.status_code = 200
        download.iter_content.return_value = [png_bytes()]
        self.assertEqual(self.generate(), png_bytes())
        args, kwargs = self.post.call_args
        self.assertEqual(args, (tryon_ai.WEARO_ENDPOINT,))
        self.assertEqual(kwargs["headers"], {
            "X-API-Key": "wearo_test", "Origin": "https://shop.example.com",
        })
        self.assertEqual(kwargs["json"], {
            "userPhoto": base64.b64encode(self.photo).decode("ascii"),
            "productImage": base64.b64encode(self.garment).decode("ascii"),
            "clothingType": "Wedding Suit",
        })
        self.assertGreaterEqual(kwargs["timeout"][1], 150)
        self.get.assert_called_once_with(self.result_url, timeout=(5, 20), stream=True, allow_redirects=False)

    def test_downloads_signed_result(self):
        signed_url = self.result_url.replace("/public/", "/sign/") + "?token=test-signature"
        self.reply.json.return_value["resultUrl"] = signed_url
        download = self.get.return_value.__enter__.return_value
        download.status_code = 200
        download.iter_content.return_value = [png_bytes()]
        self.assertEqual(self.generate(), png_bytes())
        self.get.assert_called_once_with(signed_url, timeout=(5, 20), stream=True, allow_redirects=False)

    def test_download_failure_has_safe_diagnostics(self):
        signed_url = self.result_url.replace("/public/", "/sign/") + "?token=test-signature"
        self.reply.json.return_value["resultUrl"] = signed_url
        self.get.side_effect = tryon_ai.requests.ConnectionError(signed_url)
        with self.assertLogs("pages.tryon_ai", level="WARNING") as logs:
            with self.assertRaises(tryon_ai.TryOnError) as ctx:
                self.generate()
        self.assertEqual(ctx.exception.code, "result_unavailable")
        self.assertIn("download ConnectionError", logs.output[0])
        self.assertNotIn("test-signature", logs.output[0])
        self.post.assert_called_once()

    def test_api_errors(self):
        for status, code in ((402, "no_credits"), (403, "auth"), (429, "busy"), (500, "upstream")):
            with self.subTest(status=status):
                self.reply.status_code = status
                with self.assertRaises(tryon_ai.TryOnError) as ctx:
                    self.generate()
                self.assertEqual(ctx.exception.code, code)
        self.get.assert_not_called()

    def test_timeout_is_not_retried(self):
        self.post.side_effect = tryon_ai.requests.Timeout
        with self.assertRaises(tryon_ai.TryOnError) as ctx:
            self.generate()
        self.assertEqual(ctx.exception.code, "timeout")
        self.post.assert_called_once()

    def test_rejects_untrusted_result_url(self):
        self.reply.json.return_value["resultUrl"] = self.result_url.replace("results.example.com", "127.0.0.1")
        with self.assertRaises(tryon_ai.TryOnError):
            self.generate()
        self.get.assert_not_called()

    def test_rejects_download_redirect(self):
        self.get.return_value.__enter__.return_value.status_code = 302
        with self.assertRaises(tryon_ai.TryOnError):
            self.generate()
        self.get.assert_called_once()
