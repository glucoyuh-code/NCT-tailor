"""Dashboard, Báo cáo, Cài đặt: số liệu thật, ngày sai, phân quyền, website phản ánh cài đặt."""

import datetime as dt
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from aftercare.models import AlterationTicket
from backoffice.models import Customer, ServiceRequest
from catalog.models import Product
from inventory.models import Fabric
from inventory.services import record_movement
from orders.models import TailoringOrder, TailoringOrderItem
from pages.models import SiteSettings
from shop.models import OnlineOrder, OnlineOrderItem
from support.models import SupportTicket

from .permissions import ROLE_GROUPS

User = get_user_model()


def account(username, role):
    user = User.objects.create_user(username, password="x", is_staff=True)
    user.groups.add(Group.objects.get(name=ROLE_GROUPS[role]))
    return user


class ReportTests(TestCase):
    def setUp(self):
        self.manager = account("ql", "manager")
        self.client.force_login(self.manager)
        today = timezone.localdate()
        c = Customer.objects.create(full_name="Khách A", phone="0905000001")
        order = TailoringOrder.objects.create(customer=c, stage="completed", status="delivered", actual_delivery_date=today, discount=Decimal("500000"))
        TailoringOrderItem.objects.create(order=order, product_type="suit", quantity=1, unit_price=Decimal("9000000"))
        TailoringOrder.objects.create(customer=c)                                   # đang thực hiện
        product = Product.objects.first()
        done = OnlineOrder.objects.create(customer=c, full_name="A", phone="0905000001", delivery_method="ship",
                                          address="12 Bạch Đằng", payment_method="cod", subtotal=Decimal("2000000"),
                                          shipping_fee=Decimal("30000"), status="completed", payment_status="paid")
        OnlineOrderItem.objects.create(order=done, product=product, product_name=product.name, unit_price=Decimal("2000000"), quantity=1)
        OnlineOrder.objects.create(customer=c, full_name="A", phone="0905000001", delivery_method="pickup",
                                   payment_method="cod", subtotal=Decimal("1000000"))          # chờ xác nhận, không tính doanh thu
        AlterationTicket.objects.create(customer=c, garment="Quần", work="Lên lai", status="delivered",
                                        fee_type="paid", fee_amount=Decimal("150000"), delivered_at=timezone.now())
        AlterationTicket.objects.create(customer=c, garment="Áo", work="Bóp eo", status="delivered",
                                        fee_type="free", delivered_at=timezone.now())
        ServiceRequest.objects.create(customer=c, service_type="personal")
        ServiceRequest.objects.create(customer=c, service_type="alteration")
        fabric = Fabric.objects.create(code="F1", name="Wool", material="Wool", color="Navy")
        record_movement(fabric=fabric, movement_type="in", quantity="10", reason="Nhập", user=self.manager)
        record_movement(fabric=fabric, movement_type="out", quantity="3.2", reason="Cắt", user=self.manager)
        SupportTicket.objects.create(full_name="A", phone="0905000001", message="Hỏi giá", source="chatbot")

    def test_numbers_from_real_data(self):
        ctx = self.client.get(reverse("backoffice:reports")).context
        self.assertEqual(ctx["tailoring"]["delivered"], 1)
        self.assertEqual(ctx["tailoring"]["delivered_value"], Decimal("8500000"))
        self.assertEqual(ctx["tailoring"]["active_now"], 1)
        self.assertEqual(ctx["online"]["revenue"], Decimal("2030000"))
        self.assertEqual((ctx["online"]["created"], ctx["online"]["completed"]), (2, 1))
        self.assertEqual((ctx["aftercare"]["fees"], ctx["aftercare"]["free"]), (Decimal("150000"), 1))
        self.assertEqual({r["label"]: r["count"] for r in ctx["requests"]}["May đo cá nhân"], 1)
        self.assertEqual((ctx["fabric"]["in"], ctx["fabric"]["out"]), (Decimal("10"), Decimal("3.2")))
        self.assertEqual(ctx["fabric"]["top_out"][0]["meters"], Decimal("3.2"))
        self.assertEqual(str(ctx["fabric"]["out"]), "3.20")            # không hiện 3.2000000000001
        self.assertContains(self.client.get(reverse("backoffice:reports")), "3.20 m")
        self.assertEqual(ctx["fabric"]["low"], 0)
        self.assertEqual((ctx["support"]["created"], ctx["support"]["from_chatbot"]), (1, 1))

    def test_period_outside_data_is_empty(self):
        past = timezone.localdate() - dt.timedelta(days=400)
        ctx = self.client.get(reverse("backoffice:reports"), {"from": (past - dt.timedelta(days=5)).isoformat(), "to": past.isoformat()}).context
        self.assertEqual((ctx["tailoring"]["delivered"], ctx["online"]["revenue"], ctx["fabric"]["out"]), (0, 0, 0))

    def test_invalid_periods_fall_back_to_this_month(self):
        today = timezone.localdate()
        cases = [({"from": "abc", "to": "2026-01-01"}, "Ngày không hợp lệ"),
                 ({"from": "2026-05-10", "to": "2026-05-01"}, "Ngày bắt đầu phải trước"),
                 ({"from": "2020-01-01", "to": "2026-01-01"}, "tối đa 1 năm")]
        for params, msg in cases:
            with self.subTest(params):
                r = self.client.get(reverse("backoffice:reports"), params)
                self.assertContains(r, msg)
                self.assertEqual(r.context["start"], today.replace(day=1))

    def test_reports_and_settings_manager_only(self):
        for role in ("store", "warehouse"):
            self.client.force_login(account(f"u_{role}", role))
            for name in ("reports", "site_settings"):
                with self.subTest(role=role, page=name):
                    self.assertEqual(self.client.get(reverse(f"backoffice:{name}")).status_code, 403)

    def test_dashboard_store_counts(self):
        self.client.force_login(account("ch", "store"))
        ctx = self.client.get(reverse("backoffice:dashboard")).context
        self.assertEqual((ctx["active_orders"], ctx["pending_online"], ctx["support_new"], ctx["pending_requests"]), (1, 1, 1, 2))
        self.assertEqual(ctx["aftercare_open"], 0)
        self.assertNotIn("revenue", ctx)                         # doanh thu chỉ Quản lý thấy

    def test_dashboard_revenue_for_manager(self):
        res = self.client.get(reverse("backoffice:dashboard"))
        rev = res.context["revenue"]
        # đơn may 8.500.000 + online 2.030.000 + phí chỉnh sửa 150.000
        self.assertEqual((rev["today"], rev["week"], rev["month"]["total"]),
                         (Decimal("10680000"), Decimal("10680000"), Decimal("10680000")))
        self.assertEqual([s["value"] for s in rev["sources"]], [Decimal("8500000"), Decimal("2030000"), Decimal("150000")])
        self.assertEqual(len(rev["bars"]), 30)
        self.assertTrue(rev["bars"][-1]["is_today"])
        self.assertEqual(rev["bars"][-1]["total"], rev["peak"])
        self.assertIsNone(rev["change"])                          # tháng trước không có doanh thu
        self.assertContains(res, "10.680.000 ₫")
        self.assertContains(res, 'id="dash-live"')

    def test_dashboard_live_fragment(self):
        res = self.client.get(reverse("backoffice:dashboard") + "?live=1")
        self.assertTemplateUsed(res, "backoffice/_dashboard_live.html")
        self.assertTemplateNotUsed(res, "backoffice/base.html")
        self.assertContains(res, "Doanh thu")
        self.assertNotContains(res, "<html")

    def test_revenue_change_vs_last_month(self):
        from .report_views import revenue_overview
        today = timezone.localdate()
        last_month = today.replace(day=1) - dt.timedelta(days=1)
        same_day = last_month.replace(day=min(today.day, last_month.day))
        c = Customer.objects.first()
        old = TailoringOrder.objects.create(customer=c, stage="completed", status="delivered", actual_delivery_date=same_day)
        TailoringOrderItem.objects.create(order=old, product_type="suit", quantity=1, unit_price=Decimal("5340000"))
        rev = revenue_overview(today)
        self.assertEqual(rev["prev_month"], Decimal("5340000"))
        self.assertEqual(rev["change"], 100)                      # 10.680.000 so với 5.340.000


class SettingsTests(TestCase):
    def setUp(self):
        self.client.force_login(account("ql", "manager"))

    def form(self, **extra):
        data = {"store_name": "NCT Tailor", "street": "334 Hải Phòng", "city": "Đà Nẵng, Việt Nam",
                "visit_note": "Tiếp khách theo lịch hẹn", "opening_hours": "", "phone": "", "email": "",
                "instagram_url": "", "facebook_url": "", "tiktok_url": "", "youtube_url": ""}
        data.update(extra)
        return self.client.post(reverse("backoffice:site_settings"), data)

    def test_defaults_match_current_site(self):
        html = self.client.get("/").content.decode()
        self.assertIn("334 Hải Phòng, Đà Nẵng, Việt Nam", html)
        self.assertIn("social__pending", html)

    def test_saved_settings_appear_on_site_and_chatbot(self):
        self.form(street="12 Trần Phú", opening_hours="9:00–19:00", phone="0236 123 4567",
                  instagram_url="https://instagram.com/nct.tailor")
        s = SiteSettings.load()
        self.assertEqual(s.updated_by_name, "ql")
        html = self.client.get("/").content.decode()
        self.assertIn("12 Trần Phú", html)
        self.assertIn('href="https://instagram.com/nct.tailor"', html)
        import json
        ask = lambda m: self.client.post(reverse("chat_api"), json.dumps({"message": m}), content_type="application/json").json()["reply"]
        self.assertIn("0236 123 4567", ask("số điện thoại của tiệm"))
        self.assertIn("9:00–19:00", ask("tiệm ở đâu"))

    def test_invalid_settings(self):
        cases = {
            "bad phone": ({"phone": "gọi tôi"}, "ký tự không hợp lệ"),
            "wrong social": ({"facebook_url": "https://example.com/x"}, "phải là trang facebook.com"),
            "not url": ({"youtube_url": "abc"}, "Enter a valid URL"),
            "bad email": ({"email": "a@"}, "Enter a valid email address"),
            "empty name": ({"store_name": ""}, "This field is required"),
        }
        for label, (extra, msg) in cases.items():
            with self.subTest(label):
                self.assertContains(self.form(**extra), msg)
        self.assertFalse(SiteSettings.objects.exists())
