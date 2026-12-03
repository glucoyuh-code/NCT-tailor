"""Cập nhật tiến độ 1-Click, tra cứu đơn may bằng mã + SĐT, chat gắn mã đơn."""

import datetime as dt
import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from backoffice.models import Customer
from backoffice.permissions import ROLE_GROUPS, ROLE_STORE
from orders.models import TailoringOrder
from support.models import SupportTicket


class ProgressAndTrackingTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(full_name="Khách Thử", phone="0905 111 222")
        self.order = TailoringOrder.objects.create(
            customer=self.customer, stage="cutting",
            expected_delivery_date=dt.date.today() + dt.timedelta(days=7),
        )
        user = get_user_model().objects.create_user("nv", password="x12345678", is_staff=True)
        user.groups.add(Group.objects.get_or_create(name=ROLE_GROUPS[ROLE_STORE])[0])
        self.staff = user

    def test_one_click_moves_to_next_stage(self):
        self.client.force_login(self.staff)
        url = reverse("backoffice:tailoring_order_detail", args=[self.order.pk])
        page = self.client.get(url)
        self.assertContains(page, "Sang bước tiếp theo")
        self.client.post(url, {"action": "next_stage"})
        self.order.refresh_from_db()
        self.assertEqual(self.order.stage, "fitting")

    def test_no_next_stage_at_last_step_or_when_closed(self):
        self.order.stage = "completed"
        self.assertIsNone(self.order.next_stage)
        self.order.stage, self.order.status = "cutting", "cancelled"
        self.assertIsNone(self.order.next_stage)

    def test_public_tracking_by_code_or_phone(self):
        url = reverse("track_order")
        by_code = self.client.post(url, {"query": self.order.order_code})
        self.assertContains(by_code, "Đơn may " + self.order.order_code)
        self.assertContains(by_code, "đang ở bước này")
        self.assertContains(by_code, f'data-order-code="{self.order.order_code}"')
        by_phone = self.client.post(url, {"query": "0905 111 222"})
        self.assertContains(by_phone, "Đơn may " + self.order.order_code)
        other = self.client.post(url, {"query": "0905999999"})
        self.assertNotContains(other, "Đơn may " + self.order.order_code)
        self.assertContains(other, "Không tìm thấy đơn")

    def test_phone_lists_every_order_of_that_customer(self):
        second = TailoringOrder.objects.create(customer=self.order.customer)
        r = self.client.post(reverse("track_order"), {"query": "0905111222"})
        self.assertContains(r, "Tìm thấy 2 đơn")
        self.assertContains(r, second.order_code)
        self.assertNotContains(r, "data-order-code")   # nhiều đơn → chat không gắn sẵn mã

    def test_chat_handoff_carries_order_code(self):
        self.client.post(reverse("chat_api"), json.dumps({"message": "Khi nào xong?", "order": self.order.order_code}),
                         content_type="application/json")
        self.client.post(reverse("chat_handoff"), {"full_name": "Khách Thử", "phone": "0905111222", "consent": "on"})
        ticket = SupportTicket.objects.get()
        self.assertEqual(ticket.reference, self.order.order_code)
        self.assertEqual(ticket.topic, "tailoring")
        self.assertIn(self.order.order_code, json.dumps(ticket.transcript, ensure_ascii=False))
