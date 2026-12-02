"""Hỗ trợ khách hàng: form, chatbot (chỉ dữ liệu thật), chuyển nhân viên, Admin, phân quyền."""

import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from backoffice.models import Customer
from backoffice.permissions import ROLE_GROUPS
from catalog.models import Product
from shop.models import OnlineOrder

from .chatbot import MAX_TURNS, normalize
from .models import SupportTicket

FORM = {"full_name": "Lê Mai", "phone": "0905 777 888", "email": "", "topic": "online_order",
        "reference": "od00001", "message": "Tôi muốn đổi địa chỉ giao hàng", "consent": "on"}


def staff(username="nv", role="store"):
    user = get_user_model().objects.create_user(username, password="x", is_staff=True)
    if role:
        user.groups.add(Group.objects.get_or_create(name=ROLE_GROUPS[role])[0])
    return user


class SupportFormTests(TestCase):
    def test_submit_creates_ticket(self):
        r = self.client.post(reverse("support"), FORM, follow=True)
        t = SupportTicket.objects.get()
        self.assertContains(r, f"Đã nhận yêu cầu {t.code}")
        self.assertEqual((t.source, t.status, t.reference, t.topic), ("form", "new", "OD00001", "online_order"))

    def test_invalid(self):
        cases = {
            "no name": ({"full_name": ""}, "Vui lòng nhập họ và tên."),
            "bad phone": ({"phone": "abc"}, "ký tự không hợp lệ"),
            "short message": ({"message": "hi"}, "Nội dung quá ngắn"),
            "bad ref": ({"reference": "XYZ"}, "Mã đơn có dạng"),
            "no consent": ({"consent": ""}, "Vui lòng xác nhận"),
        }
        for label, (extra, msg) in cases.items():
            with self.subTest(label):
                self.assertContains(self.client.post(reverse("support"), {**FORM, **extra}), msg)
        self.client.post(reverse("support"), {**FORM, "website": "spam"})
        self.assertFalse(SupportTicket.objects.exists())

    def test_menu_links_to_support_and_widget_on_pages(self):
        html = self.client.get("/").content.decode()
        self.assertIn(f'href="{reverse("support")}"', html)
        self.assertIn("data-chatbot", html)
        self.assertIn("js/chatbot.js", html)


class ChatbotTests(TestCase):
    def ask(self, message):
        r = self.client.post(reverse("chat_api"), json.dumps({"message": message}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        return r.json()

    def test_normalize(self):
        self.assertEqual(normalize("Đặt LỊCH hẹn!!"), "dat lich hen")

    def test_services_and_no_rental(self):
        self.assertIn("3 dịch vụ chính", self.ask("NCT có những dịch vụ gì?")["reply"])
        reply = self.ask("Cho mình thuê vest cưới được không")["reply"]
        self.assertIn("không cung cấp dịch vụ cho thuê", reply)
        self.assertIn("Bespoke", self.ask("bespoke là gì")["reply"])
        self.assertIn("May đo theo nhóm", self.ask("may đồng phục công ty")["reply"])
        self.assertIn("Chỉnh sửa & hậu mãi", self.ask("sửa lai quần")["reply"])

    def test_booking_and_address(self):
        a = self.ask("đặt lịch hẹn thế nào")
        self.assertEqual(a["links"][0]["url"], reverse("appointment"))
        self.assertIn("334 Hải Phòng", self.ask("tiệm ở đâu")["reply"])

    def test_does_not_invent_phone_or_price(self):
        reply = self.ask("cho xin số điện thoại hotline")["reply"]
        self.assertIn("sẽ được cập nhật", reply)
        self.assertNotRegex(reply, r"\d{9,}")
        Product.objects.filter(slug="suit-do-ruou-xuong-ca").update(price=None)
        reply = self.ask("giá suit plume tím đậm vân xương cá bao nhiêu")["reply"]
        self.assertIn("giá được tư vấn trực tiếp", reply)
        Product.objects.filter(slug="suit-do-ruou-xuong-ca").update(price=Decimal("9500000"))
        self.assertIn("9.500.000 ₫", self.ask("giá suit plume tím đậm vân xương cá bao nhiêu")["reply"])

    def test_order_lookup_needs_matching_phone(self):
        customer = Customer.objects.create(full_name="An", phone="0905123456")
        order = OnlineOrder.objects.create(customer=customer, full_name="An", phone="0905123456",
                                           delivery_method="pickup", payment_method="cod", subtotal=Decimal("100"))
        a = self.ask(f"kiểm tra đơn {order.code}")
        self.assertIn("số điện thoại", a["reply"])
        self.assertIn("Chờ xác nhận", self.ask("0905 123 456")["reply"])
        self.assertIn("chưa tìm thấy", self.ask(f"{order.code} 0911222333")["reply"])
        self.assertIn("chưa tìm thấy", self.ask("OD99999 0905123456")["reply"])

    def test_fallback_and_bad_input(self):
        a = self.ask("asdfgh qwerty")
        self.assertIn("chưa hiểu", a["reply"])
        self.assertIn("Gặp nhân viên", a["suggestions"])
        self.assertEqual(self.client.post(reverse("chat_api"), "{bad", content_type="application/json").status_code, 400)
        self.assertEqual(self.client.get(reverse("chat_api")).status_code, 405)
        self.assertIn("chưa hiểu", self.ask("x" * 5000)["reply"])   # cắt 500 ký tự, vẫn trả lời

    def test_turn_limit(self):
        for _ in range(MAX_TURNS):
            self.ask("chào")
        self.assertTrue(self.ask("chào")["handoff"])

    def test_handoff_creates_ticket_with_transcript(self):
        self.ask("tiệm ở đâu")
        a = self.ask("cho tôi gặp nhân viên")
        self.assertTrue(a["handoff"])
        r = self.client.post(reverse("chat_handoff"), {"full_name": "Võ Bình", "phone": "0905111000", "consent": "on"})
        self.assertTrue(r.json()["ok"])
        t = SupportTicket.objects.get()
        self.assertEqual(t.source, "chatbot")
        self.assertEqual(len(t.transcript), 4)
        self.assertEqual(t.transcript[0], {"from": "khach", "text": "tiệm ở đâu", "at": t.transcript[0]["at"]})
        bad = self.client.post(reverse("chat_handoff"), {"full_name": "", "phone": "12"})
        self.assertEqual(bad.status_code, 400)
        self.assertIn("full_name", bad.json()["errors"])


class SupportAdminTests(TestCase):
    def setUp(self):
        self.client.post(reverse("support"), FORM)
        self.ticket = SupportTicket.objects.get()
        self.user = staff()
        self.client.force_login(self.user)
        self.url = reverse("backoffice:support_detail", args=[self.ticket.pk])

    def act(self, **data):
        return self.client.post(self.url, data, follow=True)

    def test_workflow(self):
        self.act(action="assign", assigned_to=str(self.user.pk))
        self.ticket.refresh_from_db()
        self.assertEqual((self.ticket.assigned_to, self.ticket.status), (self.user, "in_progress"))
        r = self.act(action="status", status="resolved")
        self.assertContains(r, "Ghi lại ít nhất một lần liên hệ")
        self.act(action="note", kind="contact", channel="Zalo", text="Đã nhắn khách xác nhận địa chỉ mới")
        self.act(action="status", status="resolved")
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, "resolved")
        self.assertIsNotNone(self.ticket.resolved_at)
        page = self.client.get(self.url)
        self.assertContains(page, "Đã liên hệ (Zalo)")

    def test_invalid_actions(self):
        self.assertContains(self.act(action="status", status="bogus"), "Trạng thái không hợp lệ.")
        self.assertContains(self.act(action="note", kind="contact", channel="Bồ câu", text="x"), "kênh liên hệ hợp lệ")
        self.assertContains(self.act(action="note", kind="internal", text="  "), "Vui lòng nhập nội dung.")
        kho = staff("kho", role="warehouse")
        self.assertContains(self.act(action="assign", assigned_to=str(kho.pk)), "Nhân viên không hợp lệ.")
        self.assertContains(self.act(action="link_customer", customer_id="999"), "Không tìm thấy hồ sơ khách.")
        self.assertContains(self.act(action="x"), "Thao tác không hợp lệ.")

    def test_manual_customer_match(self):
        c = Customer.objects.create(full_name="Lê Mai", phone="+84 905 777 888")
        self.assertEqual(self.client.get(self.url).context["matches"], [c])
        self.act(action="link_customer", customer_id=str(c.pk))
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.customer, c)

    def test_list_filters_and_permissions(self):
        r = self.client.get(reverse("backoffice:support_list") + "?status=new")
        self.assertEqual(list(r.context["tickets"]), [self.ticket])
        self.assertEqual(len(self.client.get(reverse("backoffice:support_list") + "?source=chatbot").context["tickets"]), 0)
        self.client.force_login(staff("kho2", role="warehouse"))
        self.assertEqual(self.client.get(reverse("backoffice:support_list")).status_code, 403)
