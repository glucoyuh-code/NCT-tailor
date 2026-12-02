"""Phiếu chỉnh sửa & hậu mãi: liên kết, phí, trạng thái, dữ liệu sai, phân quyền."""

import datetime as dt
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from backoffice.models import Customer, ServiceRequest
from backoffice.permissions import ROLE_GROUPS
from inventory.models import Fabric, StockMovement
from orders.models import TailoringOrder

from .models import AlterationTicket


def staff(username="nv", role="store"):
    user = get_user_model().objects.create_user(username, password="x", is_staff=True, first_name="Hà")
    if role:
        user.groups.add(Group.objects.get_or_create(name=ROLE_GROUPS[role])[0])
    return user


class AftercareTests(TestCase):
    def setUp(self):
        self.user = staff()
        self.client.force_login(self.user)
        self.customer = Customer.objects.create(full_name="Phạm Long", phone="0905222333")
        self.other = Customer.objects.create(full_name="Khách khác", phone="0905444555")
        self.order = TailoringOrder.objects.create(customer=self.customer)
        self.request = ServiceRequest.objects.create(
            customer=self.customer, service_type="alteration", description="Quần dài quá",
            service_details=[{"key": "alteration_items", "label": "Món", "value": "Quần âu"},
                             {"key": "alteration_works", "label": "Phần", "value": "Lên / xuống lai quần"},
                             {"key": "item_count", "label": "Số món", "value": "2"}],
        )

    def payload(self, **extra):
        data = {"customer": self.customer.pk, "tailoring_order": "", "service_request": "",
                "garment": "Quần âu navy", "work": "Lên lai 2 cm", "item_count": "1",
                "received_date": timezone.localdate().isoformat(), "due_date": "", "staff_notes": ""}
        data.update(extra)
        return data

    def create(self, **extra):
        self.client.post(reverse("backoffice:aftercare_create"), self.payload(**extra))
        return AlterationTicket.objects.latest("pk")

    def act(self, ticket, **data):
        return self.client.post(reverse("backoffice:aftercare_detail", args=[ticket.pk]), data, follow=True)

    def test_create_linked_to_original_order(self):
        t = self.create(tailoring_order=self.order.pk)
        self.assertEqual((t.customer, t.tailoring_order, t.fee_type, t.status), (self.customer, self.order, "pending", "received"))
        self.assertEqual(t.created_by_name, "Hà")
        self.assertContains(self.client.get(reverse("backoffice:tailoring_order_detail", args=[self.order.pk])), t.code)
        self.assertContains(self.client.get(reverse("backoffice:customer_detail", args=[self.customer.pk])), t.code)

    def test_prefill_from_order_and_request(self):
        r = self.client.get(reverse("backoffice:aftercare_create") + f"?order={self.order.pk}")
        self.assertEqual(r.context["form"].initial, {"customer": self.customer.pk, "tailoring_order": self.order.pk})
        r = self.client.get(reverse("backoffice:aftercare_create") + f"?request={self.request.pk}")
        initial = r.context["form"].initial
        self.assertEqual((initial["garment"], initial["item_count"]), ("Quần âu", 2))
        self.assertIn("Lên / xuống lai quần", initial["work"])
        self.assertContains(self.client.get(reverse("backoffice:service_request_detail", args=[self.request.pk])),
                            "+ Tạo phiếu chỉnh sửa")

    def test_invalid_data(self):
        cases = {
            "order of another customer": ({"tailoring_order": self.order.pk, "customer": self.other.pk}, "Đơn may gốc phải thuộc đúng khách hàng."),
            "request of another customer": ({"service_request": self.request.pk, "customer": self.other.pk}, "Yêu cầu dịch vụ phải thuộc đúng khách hàng."),
            "due before received": ({"due_date": (timezone.localdate() - dt.timedelta(days=1)).isoformat()}, "không được trước ngày nhận đồ"),
            "zero items": ({"item_count": "0"}, "Ensure this value is greater than or equal to 1"),
            "no garment": ({"garment": ""}, "This field is required"),
            "no customer": ({"customer": ""}, "This field is required"),
        }
        for label, (extra, message) in cases.items():
            with self.subTest(label):
                self.assertContains(self.client.post(reverse("backoffice:aftercare_create"), self.payload(**extra)), message)
        self.assertFalse(AlterationTicket.objects.exists())

    def test_fee_confirmation(self):
        t = self.create()
        self.assertContains(self.act(t, action="fee", fee_type="paid", fee_amount=""), "cần số tiền lớn hơn 0")
        self.assertContains(self.act(t, action="fee", fee_type="paid", fee_amount="-5"), "Số tiền không hợp lệ")
        self.assertContains(self.act(t, action="fee", fee_type="paid", fee_amount="1e5"), "Số tiền không hợp lệ")
        self.assertContains(self.act(t, action="fee", fee_type="pending"), "Vui lòng chọn Miễn phí hoặc Có phí.")
        self.act(t, action="fee", fee_type="paid", fee_amount="150.000", fee_note="Khách đồng ý")
        t.refresh_from_db()
        self.assertEqual((t.fee_type, t.fee_amount, t.fee_confirmed_by, t.fee_note), ("paid", Decimal("150000"), self.user, "Khách đồng ý"))
        self.assertIsNotNone(t.fee_confirmed_at)
        self.act(t, action="fee", fee_type="free", fee_amount="999", fee_note="Bảo hành đơn DH")
        t.refresh_from_db()
        self.assertEqual((t.fee_type, t.fee_amount), ("free", Decimal("0")))

    def test_status_flow_requires_fee_before_delivery(self):
        t = self.create()
        self.act(t, action="status", status="in_progress")
        self.act(t, action="status", status="ready")
        r = self.act(t, action="status", status="delivered")
        self.assertContains(r, "Cần xác nhận phí")
        self.act(t, action="fee", fee_type="free")
        self.act(t, action="status", status="delivered")
        t.refresh_from_db()
        self.assertEqual(t.status, "delivered")
        self.assertIsNotNone(t.delivered_at)
        # đã đóng: không đổi phí, không sửa, không đổi trạng thái
        self.assertContains(self.act(t, action="fee", fee_type="paid", fee_amount="1000"), "Phiếu đã đóng")
        self.assertContains(self.act(t, action="status", status="received"), "Không thể chuyển phiếu")
        self.client.post(reverse("backoffice:aftercare_edit", args=[t.pk]), self.payload(garment="Đổi"))
        t.refresh_from_db()
        self.assertEqual(t.garment, "Quần âu navy")

    def test_skipping_steps_is_rejected(self):
        t = self.create()
        for bad in ("ready", "delivered", "bogus"):
            with self.subTest(bad):
                self.assertContains(self.act(t, action="status", status=bad), "Không thể chuyển phiếu")
        self.act(t, action="status", status="cancelled")
        t.refresh_from_db()
        self.assertEqual(t.status, "cancelled")

    def test_list_filters_and_metrics(self):
        a = self.create(garment="Áo vest")
        self.create(garment="Sơ mi")
        self.act(a, action="fee", fee_type="free")
        r = self.client.get(reverse("backoffice:aftercare_list"))
        self.assertEqual((r.context["open_count"], r.context["fee_pending_count"]), (2, 1))
        r = self.client.get(reverse("backoffice:aftercare_list") + "?fee=pending")
        self.assertEqual([t.garment for t in r.context["tickets"]], ["Sơ mi"])
        r = self.client.get(reverse("backoffice:aftercare_list") + f"?q={a.code}")
        self.assertEqual(list(r.context["tickets"]), [a])

    def test_no_stock_movement_and_permissions(self):
        fabric = Fabric.objects.create(code="F1", name="Wool", material="Wool", color="Navy")
        self.create(tailoring_order=self.order.pk)
        self.assertFalse(StockMovement.objects.exists())
        self.assertEqual(fabric.stock_quantity, 0)
        self.client.force_login(staff("kho", role="warehouse"))
        self.assertEqual(self.client.get(reverse("backoffice:aftercare_list")).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("backoffice:aftercare_list")).status_code, 302)
