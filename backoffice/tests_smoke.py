"""Rà soát toàn hệ thống: mọi trang Admin và website đều mở được với dữ liệu thật."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from aftercare.models import AlterationTicket
from backoffice.models import Customer, ServiceRequest
from catalog.models import Category, Product
from inventory.models import Fabric
from inventory.services import record_movement
from orders.models import TailoringOrder, TailoringOrderItem
from pages.models import Booking
from shop.models import OnlineOrder, OnlineOrderItem
from support.models import SupportTicket


class SmokeTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("ql", password="x", is_staff=True)
        self.user.groups.add(Group.objects.get(name="Quản lý"))
        self.client.force_login(self.user)
        c = Customer.objects.create(full_name="Khách", phone="0905000001")
        req = ServiceRequest.objects.create(customer=c, service_type="alteration")
        fabric = Fabric.objects.create(code="F1", name="Wool", material="Wool", color="Navy")
        order = TailoringOrder.objects.create(customer=c, service_request=req)
        TailoringOrderItem.objects.create(order=order, product_type="suit", fabric=fabric, unit_price=1)
        record_movement(fabric=fabric, movement_type="in", quantity="5", reason="Nhập", user=self.user)
        record_movement(fabric=fabric, movement_type="out", quantity="1", reason="Cắt", user=self.user, order=order)
        booking = Booking.objects.create(date=timezone.localdate(), time="09:00", service="bespoke", people=1,
                                         name="Khách", phone="0905000001", customer=c, service_request=req)
        product = Product.objects.first()
        online = OnlineOrder.objects.create(customer=c, full_name="Khách", phone="0905000001", delivery_method="pickup",
                                            payment_method="cod", subtotal=Decimal("100"))
        OnlineOrderItem.objects.create(order=online, product=product, product_name=product.name, unit_price=Decimal("100"), quantity=1)
        ticket = AlterationTicket.objects.create(customer=c, tailoring_order=order, service_request=req, garment="Quần", work="Lên lai")
        support = SupportTicket.objects.create(full_name="Khách", phone="0905000001", message="Hỏi",
                                               transcript=[{"from": "khach", "text": "chào", "at": "09:00"}], source="chatbot")
        self.objects = dict(c=c, req=req, fabric=fabric, order=order, booking=booking, product=product,
                            online=online, ticket=ticket, support=support, category=Category.objects.first())

    def test_every_admin_page_opens(self):
        o = self.objects
        pages = [
            ("dashboard", []), ("customer_list", []), ("customer_create", []), ("customer_detail", [o["c"].pk]),
            ("customer_edit", [o["c"].pk]), ("service_request_list", []), ("service_request_create", []),
            ("service_request_detail", [o["req"].pk]), ("appointment_list", []), ("appointment_create", []),
            ("appointment_detail", [o["booking"].pk]), ("tailoring_order_list", []), ("tailoring_order_create", []),
            ("tailoring_order_detail", [o["order"].pk]), ("tailoring_order_edit", [o["order"].pk]),
            ("aftercare_list", []), ("aftercare_create", []), ("aftercare_detail", [o["ticket"].pk]),
            ("aftercare_edit", [o["ticket"].pk]), ("fabric_list", []), ("fabric_create", []),
            ("fabric_detail", [o["fabric"].pk]), ("fabric_edit", [o["fabric"].pk]), ("fabric_movement_list", []),
            ("fabric_movement_create", []), ("product_list", []), ("product_create", []),
            ("product_edit", [o["product"].pk]), ("category_list", []), ("category_edit", [o["category"].pk]),
            ("online_order_list", []), ("online_order_detail", [o["online"].pk]), ("support_list", []),
            ("support_detail", [o["support"].pk]), ("staff_list", []), ("staff_create", []),
            ("staff_edit", [self.user.pk]), ("reports", []), ("site_settings", []), ("account_list", []),
        ]
        for name, args in pages:
            with self.subTest(name):
                self.assertEqual(self.client.get(reverse(f"backoffice:{name}", args=args)).status_code, 200)

    def test_public_pages_open(self):
        self.client.logout()
        for url in ["/", "/services/", "/personal-tailoring/", "/group-tailoring/", "/alterations/", "/appointment/",
                    "/suits/", self.objects["product"].get_absolute_url(), "/products/shirts/", "/cart/",
                    "/track-order/", "/support/", "/account/login/", "/account/register/", "/faqs/", "/search/?q=suit", "/policies/"]:
            with self.subTest(url):
                self.assertEqual(self.client.get(url).status_code, 200)
        for old in ["/bespoke/", "/rental/", "/service-request/", "/contact/", "/journal/", "/fabrics/", "/virtual-try-on/"]:
            with self.subTest(old):
                self.assertEqual(self.client.get(old).status_code, 301)

    def test_links_between_records_are_kept(self):
        o = self.objects
        c = o["c"]
        self.assertEqual(
            {c.service_requests.count(), c.tailoring_orders.count(), c.online_orders.count(), c.alteration_tickets.count()}, {1})
        self.assertEqual(o["order"].service_request, o["req"])
        self.assertEqual(o["order"].fabric_movements.get().fabric, o["fabric"])
        self.assertEqual(o["booking"].service_request, o["req"])
        self.assertEqual(o["ticket"].tailoring_order, o["order"])
        from django.db.models import ProtectedError
        for obj in (c, o["fabric"], o["order"], o["product"]):
            with self.subTest(type(obj).__name__), self.assertRaises(ProtectedError):
                obj.delete()
