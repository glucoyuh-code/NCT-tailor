"""Chatbot + Gemini: chỉ gọi AI khi bộ luật không hiểu, che thông tin cá nhân, lỗi thì quay về bộ luật."""

import json
from types import SimpleNamespace
from unittest import mock

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from . import ai_chat

UNKNOWN = "đi đám cưới buổi tối nên mặc màu gì cho hợp"


def fake_client(payload=None, exc=None):
    calls = []

    class Models:
        def generate_content(self, **kwargs):
            calls.append(kwargs)
            if exc:
                raise exc
            return SimpleNamespace(text=payload if isinstance(payload, str) else json.dumps(payload))

    client = SimpleNamespace(models=Models())
    return mock.patch("google.genai.Client", return_value=client), calls


@override_settings(CHAT_AI_ENABLED=True, CHAT_AI_RATE_LIMIT=3)
class ChatAITests(TestCase):
    def setUp(self):
        cache.clear()
        self.key = mock.patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"})
        self.key.start()
        self.addCleanup(self.key.stop)

    def ask(self, message):
        r = self.client.post(reverse("chat_api"), json.dumps({"message": message}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        return r.json()

    def test_unknown_question_answered_by_gemini_with_valid_links_only(self):
        patcher, calls = fake_client({"reply": "Bạn có thể chọn tuxedo đen.", "pages": ["appointment"],
                                      "product_slugs": ["suit-do-ruou-xuong-ca", "khong-ton-tai"]})
        with patcher:
            a = self.ask(UNKNOWN)
        self.assertEqual(a["reply"], "Bạn có thể chọn tuxedo đen.")
        self.assertTrue(a["ai"])
        urls = [l["url"] for l in a["links"]]
        self.assertEqual(urls, ["/suits/suit-do-ruou-xuong-ca/", reverse("appointment")])
        system = calls[0]["config"].system_instruction
        self.assertIn("Không bịa giá", system)
        self.assertIn("suit-do-ruou-xuong-ca", system)
        self.assertNotIn("test-key", system)

    def test_rules_still_answer_known_topics_without_gemini(self):
        patcher, calls = fake_client({"reply": "x"})
        with patcher:
            self.assertIn("3 dịch vụ", self.ask("dịch vụ của tiệm")["reply"])
            self.ask("OD00001")
        self.assertEqual(calls, [])

    def test_personal_data_masked_and_history_sent(self):
        patcher, calls = fake_client({"reply": "Ok"})
        with patcher:
            self.ask(UNKNOWN)
            self.ask("mình là An 0905 123 456, an@example.com, áo nào hợp dáng gầy")
        self.assertEqual(len(calls), 2)
        sent = json.dumps(calls[-1]["contents"], ensure_ascii=False)
        self.assertNotIn("0905", sent)
        self.assertNotIn("an@example.com", sent)
        self.assertIn("[số]", sent)
        self.assertIn(UNKNOWN, sent)  # lịch sử hội thoại

    def test_errors_fall_back_to_rules(self):
        from google.genai import errors
        for exc, payload in [(errors.APIError(429, {}), None), (TimeoutError(), None), (None, "không phải json")]:
            patcher, _ = fake_client(payload, exc)
            with self.subTest(exc=exc, payload=payload), patcher:
                a = self.ask(UNKNOWN)
                self.assertIn("Mình chưa hiểu rõ", a["reply"])
                self.assertNotIn("fallback", a)

    def test_handoff_from_ai(self):
        patcher, _ = fake_client({"reply": "Mình chuyển bạn tới nhân viên nhé.", "handoff": True})
        with patcher:
            a = self.ask("áo bị lỗi đường may muốn đổi")
        self.assertTrue(a["handoff"])
        self.assertEqual(a["suggestions"], [])

    def test_rate_limit_and_no_key(self):
        patcher, calls = fake_client({"reply": "AI"})
        with patcher:
            replies = [self.ask(UNKNOWN)["reply"] for _ in range(4)]
        self.assertEqual(replies[:3], ["AI"] * 3)
        self.assertIn("Mình chưa hiểu rõ", replies[3])
        cache.clear()
        with mock.patch.dict("os.environ", {"GEMINI_API_KEY": ""}), patcher:
            self.assertIn("Mình chưa hiểu rõ", self.ask(UNKNOWN)["reply"])
        self.assertEqual(len(calls), 3)

    def test_mask_keeps_prices(self):
        self.assertEqual(ai_chat.mask_personal("suit dưới 10.000.000, size 48 50"), "suit dưới 10.000.000, size 48 50")


class ViewedProductTests(TestCase):
    """Chatbot mở từ trang chi tiết: biết sản phẩm khách đang xem, gửi kèm link cho nhân viên."""

    def setUp(self):
        cache.clear()
        from catalog.models import Product
        self.product = Product.objects.get(slug="suit-do-ruou-xuong-ca")

    def ask(self, message, product="suit-do-ruou-xuong-ca"):
        r = self.client.post(reverse("chat_api"), json.dumps({"message": message, "product": product}),
                             content_type="application/json")
        return r.json()

    def test_pdp_exposes_product_for_chatbot(self):
        r = self.client.get(self.product.get_absolute_url())
        self.assertContains(r, 'data-product-slug="suit-do-ruou-xuong-ca"')

    def test_rules_use_viewed_product(self):
        with mock.patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            a = self.ask("giá bao nhiêu")
            self.assertIn("12.900.000 ₫", a["reply"])
            self.assertIn("Giá sản phẩm này?", a["suggestions"])
            self.assertIn("48 (còn 1), 50 (còn 2), 52 (còn 1)", self.ask("còn size nào")["reply"])
            # không có sản phẩm → như cũ
            self.assertIn("Bạn nhắn tên sản phẩm", self.ask("giá bao nhiêu", product="")["reply"])
            self.assertIn("Bạn nhắn tên sản phẩm", self.ask("giá bao nhiêu", product="khong-co")["reply"])

    def test_handoff_ticket_contains_product_link_once(self):
        from .models import SupportTicket
        self.ask("giá bao nhiêu")
        self.ask("gặp nhân viên")
        r = self.client.post(reverse("chat_handoff"), {"full_name": "An", "phone": "0905123456", "consent": "on"})
        self.assertTrue(r.json()["ok"])
        log = SupportTicket.objects.get().transcript
        system = [m for m in log if m["from"] == "he_thong"]
        self.assertEqual(len(system), 1)
        self.assertIn("http://testserver/suits/suit-do-ruou-xuong-ca/", system[0]["text"])

    @override_settings(CHAT_AI_ENABLED=True)
    def test_gemini_gets_viewed_product_details(self):
        patcher, calls = fake_client({"reply": "Bộ này hợp sơ mi trắng."})
        with mock.patch.dict("os.environ", {"GEMINI_API_KEY": "k"}), patcher:
            a = self.ask("bộ này phối với áo sơ mi màu gì")
        self.assertEqual(a["reply"], "Bộ này hợp sơ mi trắng.")
        system = calls[0]["config"].system_instruction
        self.assertIn("SẢN PHẨM KHÁCH ĐANG XEM", system)
        self.assertIn("Tồn kho theo size: 44: 0", system)
        self.assertNotIn("he_thong", json.dumps(calls[0]["contents"]))
        self.assertNotIn("testserver", json.dumps(calls[0]["contents"]))
