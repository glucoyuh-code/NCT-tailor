"""Giỏ hàng, đặt hàng, tra cứu và quản lý đơn mua online."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from backoffice.models import Customer
from backoffice.permissions import ROLE_GROUPS
from catalog.models import Product

from .models import OnlineOrder

CHECKOUT = {
    "full_name": "Nguyễn Văn An", "phone": "0905 123 456", "email": "",
    "delivery_method": "ship", "address": "12 Bạch Đằng, Hải Châu, Đà Nẵng",
    "payment_method": "cod", "note": "", "consent": "on",
}


def make_staff(username="nv", role="store"):
    user = get_user_model().objects.create_user(username, password="x", is_staff=True)
    if role:
        user.groups.add(Group.objects.get_or_create(name=ROLE_GROUPS[role])[0])
    return user


class ShopFlowTests(TestCase):
    def setUp(self):
        self.product = Product.objects.get(slug="suit-do-ruou-xuong-ca")
        Product.objects.filter(pk=self.product.pk).update(price=Decimal("9500000"), sell_online=True)
        self.product.refresh_from_db()
        self.color = self.product.colors.get()

    def add(self, **extra):
        data = {"product": self.product.pk, "color": self.color.pk, "quantity": "1"}
        data.update(extra)
        return self.client.post(reverse("cart_add"), data)

    def test_buy_button_only_for_online_products(self):
        self.assertContains(self.client.get(self.product.get_absolute_url()), "Thêm vào giỏ")
        other = Product.objects.get(slug="suit-nau-hai-hang-khuy")
        Product.objects.filter(pk=other.pk).update(sell_online=False)
        self.assertNotContains(self.client.get(other.get_absolute_url()), "Thêm vào giỏ")
        r = self.client.post(reverse("cart_add"), {"product": other.pk, "quantity": "1"}, follow=True)
        self.assertContains(r, "chưa mở bán online")
        self.assertContains(self.client.get(reverse("cart")), "Giỏ hàng của bạn đang trống")

    def test_empty_cart_and_checkout_redirect(self):
        self.assertContains(self.client.get(reverse("cart")), "đang trống")
        self.assertRedirects(self.client.get(reverse("checkout")), reverse("cart"))
        self.assertEqual(self.client.post(reverse("cart_add"), {"product": "999"}).status_code, 404)
        self.assertEqual(self.client.get(reverse("cart_add")).status_code, 405)

    def test_full_checkout_creates_order_customer_and_log(self):
        self.add(quantity="2")
        r = self.client.get(reverse("cart"))
        self.assertContains(r, "19.000.000 ₫")
        r = self.client.post(reverse("checkout"), CHECKOUT)
        self.assertRedirects(r, reverse("checkout_success"), fetch_redirect_response=False)
        order = OnlineOrder.objects.get()
        self.assertEqual((order.subtotal, order.status, order.payment_status), (Decimal("19000000"), "pending", "unpaid"))
        item = order.items.get()
        self.assertEqual((item.product, item.product_name, item.color_name, item.quantity, item.unit_price),
                         (self.product, self.product.name, "Tím đậm", 2, Decimal("9500000")))
        self.assertEqual(order.customer.phone, "0905 123 456")
        self.assertEqual(order.events.get().message, "Khách đặt đơn trên website")
        success = self.client.get(reverse("checkout_success"))
        self.assertContains(success, order.code)
        self.assertEqual(self.client.get(reverse("checkout_success")).status_code, 302)   # chỉ hiện một lần
        self.assertContains(self.client.get(reverse("cart")), "đang trống")

    def test_quantity_tampering_is_clamped(self):
        self.add(quantity="999")
        self.add(quantity="-5")
        self.add(quantity="abc")
        self.client.post(reverse("checkout"), CHECKOUT)
        self.assertEqual(OnlineOrder.objects.get().items.get().quantity, 10)

    def test_price_comes_from_database_not_client(self):
        self.add(price="1")
        Product.objects.filter(pk=self.product.pk).update(price=Decimal("9900000"))
        self.client.post(reverse("checkout"), CHECKOUT)
        self.assertEqual(OnlineOrder.objects.get().subtotal, Decimal("9900000"))

    def test_product_withdrawn_before_checkout(self):
        self.add()
        Product.objects.filter(pk=self.product.pk).update(sell_online=False)
        r = self.client.post(reverse("checkout"), CHECKOUT, follow=True)
        self.assertContains(r, "không còn bán online")
        self.assertFalse(OnlineOrder.objects.exists())

    def test_foreign_color_is_ignored(self):
        other_color = Product.objects.get(slug="suit-nau-hai-hang-khuy").colors.get()
        self.add(color=other_color.pk)
        self.client.post(reverse("checkout"), CHECKOUT)
        self.assertEqual(OnlineOrder.objects.get().items.get().color_name, "")

    def test_checkout_validation(self):
        self.add()
        cases = {
            "address for delivery": ({"address": ""}, "Vui lòng nhập địa chỉ giao hàng đầy đủ."),
            "bad phone": ({"phone": "abc"}, "Số điện thoại chứa ký tự không hợp lệ."),
            "short phone": ({"phone": "0905"}, "9–15 chữ số"),
            "no consent": ({"consent": ""}, "Vui lòng xác nhận"),
            "bad email": ({"email": "a@"}, "Email chưa đúng định dạng."),
            "no name": ({"full_name": ""}, "Vui lòng nhập họ và tên."),
            "bad delivery": ({"delivery_method": "drone"}, "Select a valid choice."),
        }
        for label, (extra, message) in cases.items():
            with self.subTest(label):
                self.assertContains(self.client.post(reverse("checkout"), {**CHECKOUT, **extra}), message)
        self.client.post(reverse("checkout"), {**CHECKOUT, "website": "spam"})
        self.assertFalse(OnlineOrder.objects.exists())

    def test_pickup_does_not_need_address(self):
        self.add()
        self.client.post(reverse("checkout"), {**CHECKOUT, "delivery_method": "pickup", "address": "bỏ qua"})
        order = OnlineOrder.objects.get()
        self.assertEqual((order.delivery_method, order.address), ("pickup", ""))

    def test_track_order(self):
        self.add()
        self.client.post(reverse("checkout"), CHECKOUT)
        order = OnlineOrder.objects.get()
        url = reverse("track_order")
        # Tra bằng mã đơn (không phân biệt hoa thường, có khoảng trắng)
        r = self.client.post(url, {"query": " " + order.code.lower() + " "})
        self.assertContains(r, f"{order.code} · Chờ xác nhận")
        self.assertNotContains(r, "Nguyễn Văn An")          # không lộ thông tin cá nhân
        self.assertNotContains(r, "12 Bạch Đằng")
        # Tra bằng số điện thoại, nhiều cách viết
        for phone in ("0905 123 456", "+84 905-123-456"):
            with self.subTest(phone):
                self.assertContains(self.client.post(url, {"query": phone}), f"{order.code} · Chờ xác nhận")
        # Không khớp / sai định dạng / để trống (TC-16)
        for query in ("0905999999", "OD99999", "DH00001"):
            with self.subTest(query):
                self.assertContains(self.client.post(url, {"query": query}), "Không tìm thấy đơn")
        for query in ("XX00001", "09abc123", "12345"):
            with self.subTest(query):
                self.assertContains(self.client.post(url, {"query": query}), "Nhập mã đơn (VD")
        self.assertContains(self.client.post(url, {"query": ""}), "Vui lòng nhập mã đơn hoặc số điện thoại.")


class OnlineOrderAdminTests(TestCase):
    def setUp(self):
        product = Product.objects.get(slug="suit-do-ruou-xuong-ca")
        Product.objects.filter(pk=product.pk).update(price=Decimal("9500000"), sell_online=True)
        self.client.post(reverse("cart_add"), {"product": product.pk, "quantity": "1"})
        self.client.post(reverse("checkout"), CHECKOUT)
        self.order = OnlineOrder.objects.get()
        self.user = make_staff()
        self.client.force_login(self.user)
        self.url = reverse("backoffice:online_order_detail", args=[self.order.pk])

    def act(self, **data):
        return self.client.post(self.url, data, follow=True)

    def refresh(self):
        self.order.refresh_from_db()
        return self.order

    def test_list_and_permissions(self):
        r = self.client.get(reverse("backoffice:online_order_list"))
        self.assertContains(r, self.order.code)
        self.assertEqual(r.context["pending_count"], 1)
        self.client.force_login(make_staff("kho", role="warehouse"))
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_happy_path_with_log(self):
        self.act(action="shipping_fee", shipping_fee="30.000")
        self.assertEqual(self.refresh().total, Decimal("9530000"))
        self.act(action="status", status="confirmed")
        self.act(action="status", status="shipping")
        r = self.act(action="status", status="completed")
        self.assertContains(r, "chỉ hoàn tất khi đã ghi nhận thanh toán")
        self.act(action="payment", payment_status="paid")
        self.act(action="status", status="completed")
        self.assertEqual((self.refresh().status, self.order.payment_status), ("completed", "paid"))
        messages = list(self.order.events.values_list("message", "created_by_name"))
        self.assertIn(("Trạng thái: Đang giao hàng → Hoàn tất", "nv"), messages)
        self.assertEqual(len(messages), 6)

    def test_invalid_transitions(self):
        for bad in ("completed", "shipping", "ready", "bogus", "pending"):
            with self.subTest(bad):
                self.assertContains(self.act(action="status", status=bad), "Không thể chuyển đơn")
        self.act(action="status", status="confirmed")
        self.assertContains(self.act(action="status", status="ready"), "Không thể chuyển đơn")   # đơn giao tận nơi
        self.assertEqual(self.refresh().status, "confirmed")

    def test_cancel_needs_reason_and_is_final(self):
        self.assertContains(self.act(action="status", status="cancelled", cancel_reason="  "), "lý do hủy")
        self.act(action="status", status="cancelled", cancel_reason="Khách đổi ý")
        self.assertEqual((self.refresh().status, self.order.cancel_reason), ("cancelled", "Khách đổi ý"))
        self.assertContains(self.act(action="status", status="confirmed"), "Không thể chuyển đơn")
        self.assertContains(self.act(action="payment", payment_status="paid"), "Đơn đã hủy")

    def test_payment_and_fee_validation(self):
        self.assertContains(self.act(action="payment", payment_status="refunded"), "Chỉ hoàn tiền cho đơn đã thanh toán.")
        self.assertContains(self.act(action="payment", payment_status="unpaid"), "không hợp lệ")
        for fee in ("-1", "abc", "1.5e3", "999999999999"):
            with self.subTest(fee):
                self.assertContains(self.act(action="shipping_fee", shipping_fee=fee), "Phí giao hàng không hợp lệ")
        self.act(action="status", status="confirmed")
        self.act(action="status", status="shipping")
        self.assertContains(self.act(action="shipping_fee", shipping_fee="10000"), "trước khi giao")
        self.assertEqual(self.refresh().shipping_fee, 0)
        self.assertContains(self.act(action="hack"), "Thao tác không hợp lệ.")

    def test_order_keeps_price_after_product_change(self):
        Product.objects.filter(slug="suit-do-ruou-xuong-ca").update(price=Decimal("1"))
        self.assertContains(self.client.get(self.url), "9.500.000 ₫")

    def test_customer_link_is_kept(self):
        self.assertTrue(Customer.objects.filter(pk=self.order.customer_id, online_orders=self.order).exists())
