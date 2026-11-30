"""Đơn hàng của tôi: chỉ thấy dữ liệu của mình, tự gắn khi đã đăng nhập, điền sẵn form."""

import datetime as dt
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from aftercare.models import AlterationTicket
from backoffice.models import Customer, ServiceRequest
from catalog.models import Product
from orders.models import TailoringOrder, TailoringOrderItem
from pages.models import Booking
from shop.models import OnlineOrder
from support.models import SupportTicket

from .models import CustomerAccount

User = get_user_model()


def make_account(phone, name):
    user = User.objects.create_user(f"kh{phone}", password="May-do#2026", first_name=name)
    return CustomerAccount.objects.create(user=user, phone=phone, address="12 Bạch Đằng, Đà Nẵng")


class MyOrdersTests(TestCase):
    def setUp(self):
        cache.clear()
        self.me = make_account("0905000111", "An")
        self.other = make_account("0905000222", "Bình")
        self.my_customer = Customer.objects.create(full_name="An", phone="0905000111", account=self.me, chest=98)
        other_customer = Customer.objects.create(full_name="Bình", phone="0905000222", account=self.other)
        self.my_order = TailoringOrder.objects.create(customer=self.my_customer, stage="cutting", staff_notes="BÍ MẬT NỘI BỘ",
                                                      measurement_snapshot={"chest": "98"})
        TailoringOrderItem.objects.create(order=self.my_order, product_type="suit", fabric_name="Wool navy", unit_price=Decimal("9000000"))
        self.other_order = TailoringOrder.objects.create(customer=other_customer)
        self.other_online = OnlineOrder.objects.create(customer=other_customer, full_name="Bình", phone="0905000222",
                                                       delivery_method="pickup", payment_method="cod", subtotal=Decimal("100"))
        self.client.force_login(self.me.user, backend="accounts.backends.PhoneBackend")

    def test_lists_only_my_records(self):
        r = self.client.get(reverse("account_orders"))
        self.assertContains(r, self.my_order.order_code)
        self.assertNotContains(r, self.other_order.order_code)
        self.assertNotContains(r, self.other_online.code)

    def test_cannot_open_other_peoples_orders(self):
        self.assertEqual(self.client.get(reverse("account_order_tailoring", args=[self.other_order.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("account_order_online", args=[self.other_online.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("account_order_tailoring", args=[99999])).status_code, 404)

    def test_tailoring_detail_progress_without_internal_notes(self):
        r = self.client.get(reverse("account_order_tailoring", args=[self.my_order.pk]))
        self.assertContains(r, "Đang cắt may — đang ở bước này")
        self.assertContains(r, "Wool navy")
        self.assertContains(r, "9.000.000 ₫")
        self.assertNotContains(r, "BÍ MẬT NỘI BỘ")

    def test_unlinked_old_record_with_same_phone_is_hidden(self):
        old = Customer.objects.create(full_name="An (cũ)", phone="0905000111")        # chưa được nhân viên xác nhận
        old_order = TailoringOrder.objects.create(customer=old)
        self.assertNotContains(self.client.get(reverse("account_orders")), old_order.order_code)
        self.assertEqual(self.client.get(reverse("account_order_tailoring", args=[old_order.pk])).status_code, 404)
        old.account = self.me
        old.save()
        self.assertContains(self.client.get(reverse("account_orders")), old_order.order_code)

    def test_empty_state(self):
        self.client.force_login(make_account("0905000333", "Chi").user, backend="accounts.backends.PhoneBackend")
        self.assertContains(self.client.get(reverse("account_orders")), "Chưa có đơn hàng hay lịch hẹn nào")

    def test_requires_login(self):
        self.client.logout()
        url = reverse("account_order_tailoring", args=[self.my_order.pk])
        self.assertRedirects(self.client.get(url), f"{reverse('account_login')}?next={url}")


class AutoLinkTests(TestCase):
    """Khách đã đăng nhập: đơn / yêu cầu / lịch hẹn / hỗ trợ tự gắn vào tài khoản và hiện ngay."""

    def setUp(self):
        cache.clear()
        self.me = make_account("0905000111", "An")
        self.client.force_login(self.me.user, backend="accounts.backends.PhoneBackend")

    def test_checkout_prefilled_and_linked(self):
        product = Product.objects.get(slug="suit-do-ruou-xuong-ca")
        Product.objects.filter(pk=product.pk).update(price=Decimal("9500000"), sell_online=True)
        self.client.post(reverse("cart_add"), {"product": product.pk, "quantity": "1"})
        initial = self.client.get(reverse("checkout")).context["form"].initial
        self.assertEqual((initial["phone"], initial["address"]), ("0905000111", "12 Bạch Đằng, Đà Nẵng"))
        self.client.post(reverse("checkout"), {"full_name": "An", "phone": "0905000111", "delivery_method": "ship",
                                               "address": "12 Bạch Đằng, Đà Nẵng", "payment_method": "cod", "consent": "on"})
        order = OnlineOrder.objects.get()
        self.assertEqual(order.customer.account, self.me)
        self.assertContains(self.client.get(reverse("account_orders")), order.code)
        self.assertEqual(self.client.get(reverse("account_order_online", args=[order.pk])).status_code, 200)

    def test_service_request_linked(self):
        page = self.client.get(reverse("alterations"))
        self.assertEqual(page.context["form"].initial["phone"], "0905000111")
        self.client.post(reverse("alterations"), {"full_name": "An", "phone": "0905000111", "contact_channel": "phone",
                                                  "consent": "on", "alteration_items": ["trousers"],
                                                  "alteration_works": ["hem"], "item_count": "1"})
        req = ServiceRequest.objects.get()
        self.assertEqual(req.customer.account, self.me)
        self.assertContains(self.client.get(reverse("account_orders")), req.request_code)

    def test_booking_linked_and_prefilled(self):
        self.assertContains(self.client.get(reverse("appointment")), 'value="0905000111"')
        day = (timezone.localdate() + dt.timedelta(days=3)).isoformat()
        self.client.post(reverse("booking_create"), {"date": day, "time": "10:00", "service": "bespoke", "people": "1",
                                                     "name": "An", "phone": "0905000111"})
        booking = Booking.objects.get()
        self.assertEqual(booking.account, self.me)
        self.assertContains(self.client.get(reverse("account_orders")), "Lịch hẹn tại cửa hàng")

    def test_support_linked(self):
        self.client.post(reverse("support"), {"full_name": "An", "phone": "0905000111", "topic": "other",
                                              "message": "Tôi muốn hỏi về đơn", "consent": "on"})
        ticket = SupportTicket.objects.get()
        self.assertEqual(ticket.account, self.me)
        self.assertContains(self.client.get(reverse("account_orders")), ticket.code)

    def test_guest_actions_are_not_linked(self):
        self.client.logout()
        self.client.post(reverse("support"), {"full_name": "Khách", "phone": "0905000111", "topic": "other",
                                              "message": "Khách chưa đăng nhập", "consent": "on"})
        self.assertIsNone(SupportTicket.objects.get().account)

    def test_aftercare_visible_after_staff_creates_for_linked_customer(self):
        customer = Customer.objects.create(full_name="An", phone="0905000111", account=self.me)
        AlterationTicket.objects.create(customer=customer, garment="Quần âu", work="Lên lai", fee_type="free")
        r = self.client.get(reverse("account_orders"))
        self.assertContains(r, "Quần âu")
        self.assertContains(r, "Miễn phí")
