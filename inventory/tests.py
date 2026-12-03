"""Kiểm thử nghiệp vụ Kho vải (model + services)."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from backoffice.models import Customer
from orders.models import TailoringOrder

from .models import Fabric, StockMovement
from .services import exported_for_order, order_fabric_usage, record_movement


def make_fabric(code="VL-01", stock=None, **extra):
    fabric = Fabric.objects.create(
        code=code, name=extra.pop("name", "Wool navy"), material=extra.pop("material", "Wool 100%"),
        color=extra.pop("color", "Navy"), supplier=extra.pop("supplier", "Vải Hòa Phát"), **extra,
    )
    if stock is not None:
        Fabric.objects.filter(pk=fabric.pk).update(stock_quantity=Decimal(str(stock)))
        fabric.refresh_from_db()
    return fabric


def make_order(status="active"):
    customer = Customer.objects.create(full_name="Trần Minh", phone="0905000111")
    return TailoringOrder.objects.create(customer=customer, status=status)


class StockLevelTests(TestCase):
    """Ngưỡng cảnh báo (TD-02, TD-04): 0 = Hết hàng; trên 0 và dưới 3 m = Sắp hết; từ 3 m = Còn hàng."""

    CASES = [
        ("0", Fabric.LEVEL_OUT, "Hết hàng"),
        ("2.5", Fabric.LEVEL_LOW, "Sắp hết"),
        ("2.9", Fabric.LEVEL_LOW, "Sắp hết"),
        ("3", Fabric.LEVEL_OK, "Còn hàng"),
        ("3.1", Fabric.LEVEL_OK, "Còn hàng"),
    ]

    def test_levels(self):
        for i, (stock, level, label) in enumerate(self.CASES):
            with self.subTest(stock=stock):
                fabric = make_fabric(code=f"F{i}", stock=stock)
                self.assertEqual(fabric.stock_level, level)
                self.assertEqual(fabric.stock_level_label, label)

    def test_querysets_match_levels(self):
        for i, (stock, _, _) in enumerate(self.CASES):
            make_fabric(code=f"F{i}", stock=stock)
        self.assertEqual(list(Fabric.objects.out_of_stock().values_list("code", flat=True)), ["F0"])
        self.assertEqual(sorted(Fabric.objects.low_stock().values_list("code", flat=True)), ["F1", "F2"])
        self.assertEqual(sorted(Fabric.objects.in_stock().values_list("code", flat=True)), ["F3", "F4"])
        self.assertEqual([f.code for f in Fabric.objects.needs_attention()], ["F0", "F1", "F2"])

    def test_discontinued_not_counted_as_needing_attention(self):
        make_fabric(code="OLD", stock="0", status=Fabric.STATUS_DISCONTINUED)
        self.assertFalse(Fabric.objects.needs_attention().exists())

    def test_database_rejects_negative_stock(self):
        fabric = make_fabric()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Fabric.objects.filter(pk=fabric.pk).update(stock_quantity=Decimal("-1"))


class MovementTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("kho", password="x", is_staff=True, first_name="Lan")
        self.fabric = make_fabric(stock="10")

    def move(self, kind, qty, reason="Kiểm tra", **extra):
        return record_movement(fabric=self.fabric, movement_type=kind, quantity=qty,
                               reason=reason, user=self.user, **extra)

    def stock(self):
        self.fabric.refresh_from_db()
        return self.fabric.stock_quantity

    def test_stock_in(self):
        m = self.move("in", "5.5", "Nhập từ nhà cung cấp")
        self.assertEqual(self.stock(), Decimal("15.50"))
        self.assertEqual((m.change, m.balance_before, m.balance_after), (Decimal("5.5"), Decimal("10"), Decimal("15.5")))
        self.assertEqual((m.created_by, m.created_by_name), (self.user, "Lan"))
        self.assertIsNotNone(m.created_at)

    def test_stock_out_exact_amount_leaves_zero(self):
        self.move("out", "10")
        self.assertEqual(self.stock(), Decimal("0"))
        self.assertEqual(self.fabric.stock_level, Fabric.LEVEL_OUT)

    def test_stock_out_more_than_available_is_rejected(self):
        with self.assertRaises(ValidationError) as ctx:
            self.move("out", "10.01")
        self.assertIn("Không đủ vải", str(ctx.exception))
        self.assertEqual(self.stock(), Decimal("10"))
        self.assertFalse(StockMovement.objects.exists())

    def test_stock_out_from_zero_is_rejected(self):
        self.move("out", "10")
        with self.assertRaises(ValidationError):
            self.move("out", "0.5")
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_out_to_low_stock_thresholds(self):
        self.move("out", "7")      # còn 3 m → chưa cảnh báo (ngưỡng là dưới 3 m)
        self.assertEqual(self.fabric.stock_level, Fabric.LEVEL_OK)
        self.move("out", "0.1")    # 2.9 m → Sắp hết
        self.assertEqual(self.fabric.stock_level, Fabric.LEVEL_LOW)
        self.move("in", "0.2")     # 3.1 m → Còn hàng
        self.assertEqual(self.fabric.stock_level, Fabric.LEVEL_OK)
        self.move("out", "0.6")    # 2.5 m → Sắp hết
        self.assertEqual(self.stock(), Decimal("2.5"))
        self.assertEqual(self.fabric.stock_level, Fabric.LEVEL_LOW)

    def test_invalid_quantities(self):
        for qty in ("0", "-2", "abc", "1.005", "", "NaN", "1000000"):
            with self.subTest(qty=qty), self.assertRaises(ValidationError):
                self.move("in", qty)
        self.assertEqual(self.stock(), Decimal("10"))

    def test_comma_decimal_is_accepted(self):
        self.move("in", "2,5")
        self.assertEqual(self.stock(), Decimal("12.5"))

    def test_reason_required(self):
        with self.assertRaises(ValidationError):
            self.move("adjust", "8", reason="   ")
        self.assertEqual(self.stock(), Decimal("10"))

    def test_adjust_sets_counted_stock(self):
        m = self.move("adjust", "8.25", "Kiểm kê cuối tháng")
        self.assertEqual(m.change, Decimal("-1.75"))
        self.assertEqual(self.stock(), Decimal("8.25"))
        self.move("adjust", "0", "Vải hỏng do ẩm")
        self.assertEqual(self.stock(), Decimal("0"))

    def test_adjust_rejects_negative_and_no_change(self):
        with self.assertRaises(ValidationError):
            self.move("adjust", "-1")
        with self.assertRaises(ValidationError):
            self.move("adjust", "10")
        self.assertFalse(StockMovement.objects.exists())

    def test_discontinued_fabric_blocks_stock_in_but_allows_out(self):
        Fabric.objects.filter(pk=self.fabric.pk).update(status=Fabric.STATUS_DISCONTINUED)
        self.fabric.refresh_from_db()
        with self.assertRaises(ValidationError):
            self.move("in", "1")
        self.move("out", "2")
        self.assertEqual(self.stock(), Decimal("8"))

    def test_order_link_and_usage(self):
        order = make_order()
        self.move("out", "3.2", "Cắt suit", order=order)
        self.move("in", "0.4", "Trả lại vải thừa", order=order)
        self.assertEqual(exported_for_order(self.fabric, order), Decimal("2.8"))
        usage = order_fabric_usage(order)
        self.assertEqual([(u["fabric"], u["meters"]) for u in usage], [(self.fabric, Decimal("2.8"))])

    def test_cannot_export_for_closed_order(self):
        for status in ("cancelled", "delivered"):
            with self.subTest(status), self.assertRaises(ValidationError):
                self.move("out", "1", order=make_order(status=status))
        self.assertEqual(self.stock(), Decimal("10"))

    def test_fabric_with_movements_cannot_be_deleted(self):
        self.assertTrue(self.fabric.can_hard_delete)
        self.move("in", "1")
        self.assertFalse(self.fabric.can_hard_delete)
        from django.db.models import ProtectedError
        with self.assertRaises(ProtectedError):
            self.fabric.delete()


# ====================================================================== Admin Panel

import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse

TEMP_MEDIA = tempfile.mkdtemp()


def tiny_png():
    import base64
    return SimpleUploadedFile("vai.png", base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    ), content_type="image/png")


class StaffTestCase(TestCase):
    """Đăng nhập bằng tài khoản Quản lý (được làm mọi thao tác kho và đơn may)."""

    def setUp(self):
        from django.contrib.auth.models import Group

        self.staff = get_user_model().objects.create_user("nv_kho", password="x", is_staff=True)
        self.staff.groups.add(Group.objects.get(name="Quản lý"))
        self.client.force_login(self.staff)


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class FabricCatalogueViewTests(StaffTestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def test_requires_staff_login(self):
        self.client.logout()
        for name in ("fabric_list", "fabric_create", "fabric_movement_list", "fabric_movement_create"):
            with self.subTest(name):
                self.assertEqual(self.client.get(reverse(f"backoffice:{name}")).status_code, 302)

    def test_sidebar_links_to_inventory(self):
        html = self.client.get(reverse("backoffice:dashboard")).content.decode()
        self.assertIn(f'href="{reverse("backoffice:fabric_list")}"', html)

    def test_create_with_opening_stock_and_image(self):
        response = self.client.post(reverse("backoffice:fabric_create"), {
            "code": " vl-navy-01 ", "name": "Wool navy", "material": "Wool 100%", "color": "Navy",
            "supplier": "Vải Hòa Phát", "initial_stock": "12.5", "image": tiny_png(),
        })
        fabric = Fabric.objects.get()
        self.assertRedirects(response, reverse("backoffice:fabric_detail", args=[fabric.pk]))
        self.assertEqual(fabric.code, "VL-NAVY-01")
        self.assertEqual(fabric.stock_quantity, Decimal("12.5"))
        self.assertTrue(fabric.image.name.startswith("fabrics/"))
        m = fabric.movements.get()
        self.assertEqual((m.movement_type, m.change, m.created_by), ("in", Decimal("12.5"), self.staff))

    def test_create_validation(self):
        make_fabric(code="VL-01")
        response = self.client.post(reverse("backoffice:fabric_create"), {
            "code": "vl-01", "name": "", "material": "Wool", "color": "Đen", "initial_stock": "-1",
        })
        self.assertContains(response, "Mã vải đã tồn tại.")
        self.assertEqual(Fabric.objects.count(), 1)
        self.assertFalse(StockMovement.objects.exists())

    def test_edit_cannot_change_stock(self):
        fabric = make_fabric(stock="5")
        self.client.post(reverse("backoffice:fabric_edit", args=[fabric.pk]), {
            "code": fabric.code, "name": "Tên mới", "material": "Linen", "color": "Be",
            "supplier": "", "notes": "", "stock_quantity": "999", "initial_stock": "50",
        })
        fabric.refresh_from_db()
        self.assertEqual((fabric.name, fabric.material), ("Tên mới", "Linen"))
        self.assertEqual(fabric.stock_quantity, Decimal("5"))
        self.assertFalse(StockMovement.objects.exists())

    def test_list_metrics_search_and_filters(self):
        make_fabric(code="A0", stock="0", name="Linen trắng", material="Linen")
        make_fabric(code="A1", stock="2.5", color="Xám")
        make_fabric(code="A2", stock="2.9")
        make_fabric(code="A3", stock="3.1", supplier="Thành Công")
        make_fabric(code="Z9", stock="0", status=Fabric.STATUS_DISCONTINUED)
        url = reverse("backoffice:fabric_list")
        r = self.client.get(url)
        self.assertEqual((r.context["fabric_total"], r.context["fabric_low"], r.context["fabric_out"]), (4, 2, 1))
        self.assertEqual(r.context["fabric_discontinued"], 1)
        html = r.content.decode()
        self.assertEqual(html.count("stock-badge stock-badge--out"), 2)
        self.assertEqual(html.count("stock-badge stock-badge--low"), 2)
        self.assertEqual(html.count("stock-badge stock-badge--ok"), 1)

        def codes(query):
            return [f.code for f in self.client.get(url + query).context["fabrics"]]

        self.assertEqual(codes("?level=low"), ["A1", "A2"])
        self.assertEqual(codes("?level=out&status=active"), ["A0"])
        self.assertEqual(codes("?level=ok"), ["A3"])
        self.assertEqual(codes("?status=discontinued"), ["Z9"])
        self.assertEqual(codes("?material=linen"), ["A0"])
        self.assertEqual(codes("?q=thành công"), ["A3"])
        self.assertEqual(codes("?q=xám"), ["A1"])
        self.assertEqual(codes("?level=bogus"), ["A0", "A1", "A2", "A3", "Z9"])

    def test_detail_shows_red_warnings(self):
        for i, (stock, text) in enumerate([("0", "Hết hàng"), ("2.5", "Sắp hết"), ("2.9", "Sắp hết")]):
            fabric = make_fabric(code=f"D{i}", stock=stock)
            with self.subTest(stock):
                r = self.client.get(reverse("backoffice:fabric_detail", args=[fabric.pk]))
                self.assertContains(r, 'role="alert"')
                self.assertContains(r, f"<strong>{text}</strong>")
        ok = make_fabric(code="D9", stock="3")
        r = self.client.get(reverse("backoffice:fabric_detail", args=[ok.pk]))
        self.assertNotContains(r, 'role="alert"')
        self.assertContains(r, "stock-badge--ok")

    def test_discontinue_instead_of_delete(self):
        fabric = make_fabric(stock="4")
        record_movement(fabric=fabric, movement_type="out", quantity="1", reason="Cắt mẫu", user=self.staff)
        r = self.client.post(reverse("backoffice:fabric_delete", args=[fabric.pk]), follow=True)
        self.assertContains(r, "không thể xóa")
        self.assertTrue(Fabric.objects.filter(pk=fabric.pk).exists())
        self.assertNotContains(self.client.get(reverse("backoffice:fabric_detail", args=[fabric.pk])),
                               reverse("backoffice:fabric_delete", args=[fabric.pk]))

        self.client.post(reverse("backoffice:fabric_toggle_status", args=[fabric.pk]))
        fabric.refresh_from_db()
        self.assertEqual(fabric.status, Fabric.STATUS_DISCONTINUED)
        self.assertEqual(fabric.movements.count(), 1)
        self.client.post(reverse("backoffice:fabric_toggle_status", args=[fabric.pk]))
        fabric.refresh_from_db()
        self.assertTrue(fabric.is_active)

    def test_fabric_without_history_can_be_deleted(self):
        fabric = make_fabric()
        self.assertEqual(self.client.get(reverse("backoffice:fabric_delete", args=[fabric.pk])).status_code, 405)
        self.client.post(reverse("backoffice:fabric_delete", args=[fabric.pk]))
        self.assertFalse(Fabric.objects.exists())


class MovementViewTests(StaffTestCase):
    def setUp(self):
        super().setUp()
        self.fabric = make_fabric(code="VL-02", stock="3.1")
        self.url = reverse("backoffice:fabric_movement_create")

    def post(self, **data):
        payload = {"fabric": self.fabric.pk, "movement_type": "out", "quantity": "1", "reason": "Cắt may"}
        payload.update(data)
        return self.client.post(self.url, payload)

    def stock(self):
        self.fabric.refresh_from_db()
        return self.fabric.stock_quantity

    def test_stock_in_from_detail_form(self):
        r = self.post(movement_type="in", quantity="20", reason="Nhập lô tháng 12")
        self.assertRedirects(r, reverse("backoffice:fabric_detail", args=[self.fabric.pk]))
        self.assertEqual(self.stock(), Decimal("23.1"))
        m = StockMovement.objects.get()
        self.assertEqual((m.created_by, m.created_by_name), (self.staff, "nv_kho"))
        detail = self.client.get(reverse("backoffice:fabric_detail", args=[self.fabric.pk]))
        self.assertContains(detail, "Nhập lô tháng 12")
        self.assertContains(detail, "+20.00 m")
        self.assertContains(detail, "nv_kho")

    def test_out_over_stock_shows_error_and_keeps_stock(self):
        r = self.post(quantity="3.2")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Không đủ vải: chỉ còn 3.10 m, không thể xuất 3.20 m.")
        self.assertEqual(self.stock(), Decimal("3.1"))
        self.assertFalse(StockMovement.objects.exists())

    def test_out_sequence_through_thresholds(self):
        self.post(quantity="0.1")             # 3.1 → 3.0 : Sắp hết
        self.assertEqual(self.stock(), Decimal("3"))
        self.assertContains(self.client.get(reverse("backoffice:fabric_list")), "stock-badge--low")
        self.post(quantity="0.5")             # → 2.5 : Sắp hết
        self.post(quantity="2.5")             # → 0   : Hết hàng
        self.assertEqual(self.stock(), Decimal("0"))
        r = self.client.get(reverse("backoffice:fabric_list"))
        self.assertEqual((r.context["fabric_low"], r.context["fabric_out"]), (0, 1))
        r = self.post(quantity="0.01")        # hết hàng → không xuất được
        self.assertContains(r, "Không đủ vải")
        self.assertEqual(StockMovement.objects.count(), 3)

    def test_invalid_input(self):
        for data in ({"quantity": "0"}, {"quantity": "-1"}, {"quantity": "abc"}, {"reason": ""},
                     {"movement_type": "steal"}, {"fabric": "9999"}):
            with self.subTest(data):
                self.assertEqual(self.post(**data).status_code, 200)
        self.assertFalse(StockMovement.objects.exists())
        self.assertEqual(self.stock(), Decimal("3.1"))

    def test_adjust_requires_reason_and_sets_counted_stock(self):
        r = self.post(movement_type="adjust", quantity="2", reason="")
        self.assertContains(r, "Vui lòng nhập lý do.")
        self.post(movement_type="adjust", quantity="2", reason="Kiểm kê: 1.1 m bị ố")
        self.assertEqual(self.stock(), Decimal("2"))
        self.assertEqual(StockMovement.objects.get().change, Decimal("-1.1"))

    def test_stock_in_on_discontinued_fabric_is_blocked(self):
        Fabric.objects.filter(pk=self.fabric.pk).update(status=Fabric.STATUS_DISCONTINUED)
        r = self.post(movement_type="in", quantity="5")
        self.assertContains(r, "ngừng sử dụng")
        self.assertEqual(self.stock(), Decimal("3.1"))

    def test_history_page_filters(self):
        self.post(movement_type="in", quantity="2", reason="Nhập thêm")
        self.post(quantity="1", reason="Cắt quần")
        url = reverse("backoffice:fabric_movement_list")
        self.assertEqual(len(self.client.get(url).context["movements"]), 2)
        self.assertEqual([m.reason for m in self.client.get(url + "?type=out").context["movements"]], ["Cắt quần"])
        self.assertEqual(len(self.client.get(url + "?q=VL-02").context["movements"]), 2)
        first = StockMovement.objects.order_by("pk").first()
        self.assertEqual(list(self.client.get(url + f"?q={first.code}").context["movements"]), [first])

    def test_prefill_from_query_string(self):
        r = self.client.get(self.url + f"?fabric={self.fabric.pk}&type=adjust")
        self.assertEqual(r.context["form"].initial, {"fabric": self.fabric.pk, "movement_type": "adjust"})


class OrderLinkTests(StaffTestCase):
    """Liên kết vải với đơn may: không tự trừ kho, không trừ hai lần khi sửa đơn."""

    def setUp(self):
        super().setUp()
        self.fabric = make_fabric(code="VL-SUIT", stock="10")
        self.old = make_fabric(code="VL-OLD", stock="5", status=Fabric.STATUS_DISCONTINUED)
        self.customer = Customer.objects.create(full_name="Lê Huy", phone="0905111222")

    def order_payload(self, **item):
        row = {"items-0-product_type": "suit", "items-0-description": "Suit 2 mảnh",
               "items-0-fabric_name": "", "items-0-fabric": str(self.fabric.pk),
               "items-0-quantity": "1", "items-0-unit_price": "8000000", "items-0-notes": ""}
        row.update({f"items-0-{k}": v for k, v in item.items()})
        return {"customer": self.customer.pk, "service_request": "", "design_notes": "",
                "expected_delivery_date": "", "discount": "0", "staff_notes": "",
                "items-TOTAL_FORMS": "1", "items-INITIAL_FORMS": "0",
                "items-MIN_NUM_FORMS": "1", "items-MAX_NUM_FORMS": "1000", **row}

    def stock(self):
        self.fabric.refresh_from_db()
        return self.fabric.stock_quantity

    def create_order(self):
        self.client.post(reverse("backoffice:tailoring_order_create"), self.order_payload())
        return TailoringOrder.objects.get()

    def test_item_links_fabric_without_touching_stock(self):
        order = self.create_order()
        item = order.items.get()
        self.assertEqual(item.fabric, self.fabric)
        self.assertEqual(item.fabric_name, "Wool navy")     # tự điền tên khi để trống
        self.assertEqual(self.stock(), Decimal("10"))
        self.assertFalse(StockMovement.objects.exists())

    def test_discontinued_fabric_not_offered_for_new_items(self):
        form_html = self.client.get(reverse("backoffice:tailoring_order_create")).content.decode()
        self.assertIn("VL-SUIT", form_html)
        self.assertNotIn("VL-OLD", form_html)
        r = self.client.post(reverse("backoffice:tailoring_order_create"),
                             self.order_payload(fabric=str(self.old.pk)))
        self.assertEqual(r.status_code, 200)
        self.assertFalse(TailoringOrder.objects.exists())

    def test_export_for_order_then_edit_order_does_not_deduct_again(self):
        order = self.create_order()
        url = reverse("backoffice:fabric_movement_create")
        r = self.client.post(url, {"fabric": self.fabric.pk, "movement_type": "out", "quantity": "3.2",
                                   "reason": "Cắt suit", "order": order.pk, "next": "order"})
        self.assertRedirects(r, reverse("backoffice:tailoring_order_detail", args=[order.pk]))
        self.assertEqual(self.stock(), Decimal("6.8"))

        # Sửa đơn nhiều lần (đổi số lượng, đổi giá) — kho giữ nguyên.
        item = order.items.get()
        for qty in ("2", "3"):
            payload = self.order_payload(id=str(item.pk), quantity=qty)
            payload["items-INITIAL_FORMS"] = "1"
            self.client.post(reverse("backoffice:tailoring_order_edit", args=[order.pk]), payload)
        self.assertEqual(order.items.get().quantity, 3)
        self.assertEqual(self.stock(), Decimal("6.8"))
        self.assertEqual(StockMovement.objects.count(), 1)

        detail = self.client.get(reverse("backoffice:tailoring_order_detail", args=[order.pk]))
        self.assertContains(detail, "Vải đã xuất cho đơn")
        self.assertContains(detail, "3.20 m")
        self.assertContains(detail, "+ Xuất vải cho đơn")

    def test_second_export_of_same_fabric_needs_confirmation(self):
        order = self.create_order()
        url = reverse("backoffice:fabric_movement_create")
        data = {"fabric": self.fabric.pk, "movement_type": "out", "quantity": "2",
                "reason": "Cắt suit", "order": order.pk}
        self.client.post(url, data)
        r = self.client.post(url, data)
        self.assertContains(r, "đã được xuất 2.00 m cho đơn")
        self.assertEqual(self.stock(), Decimal("8"))
        self.client.post(url, {**data, "confirm_duplicate": "on"})
        self.assertEqual(self.stock(), Decimal("6"))

    def test_return_leftover_and_closed_order(self):
        order = self.create_order()
        url = reverse("backoffice:fabric_movement_create")
        self.client.post(url, {"fabric": self.fabric.pk, "movement_type": "out", "quantity": "3",
                               "reason": "Cắt", "order": order.pk})
        self.client.post(url, {"fabric": self.fabric.pk, "movement_type": "in", "quantity": "0.5",
                               "reason": "Trả vải thừa", "order": order.pk})
        self.assertEqual(self.stock(), Decimal("7.5"))
        TailoringOrder.objects.filter(pk=order.pk).update(status="cancelled")
        r = self.client.post(url, {"fabric": self.fabric.pk, "movement_type": "out", "quantity": "1",
                                   "reason": "Cắt", "order": order.pk, "confirm_duplicate": "on"})
        self.assertContains(r, "Chỉ xuất vải cho đơn may đang thực hiện.")
        detail = self.client.get(reverse("backoffice:tailoring_order_detail", args=[order.pk]))
        self.assertNotContains(detail, "+ Xuất vải cho đơn")
        self.assertContains(detail, "2.50 m")

    def test_prefill_from_order(self):
        order = self.create_order()
        r = self.client.get(reverse("backoffice:fabric_movement_create") + f"?order={order.pk}")
        self.assertEqual(r.context["form"].initial["movement_type"], "out")
        self.assertEqual(r.context["order"], order)

    def test_fabric_on_order_cannot_be_deleted(self):
        fresh = make_fabric(code="VL-NEW")
        self.client.post(reverse("backoffice:tailoring_order_create"), self.order_payload(fabric=str(fresh.pk)))
        self.assertFalse(fresh.can_hard_delete)
        self.client.post(reverse("backoffice:fabric_delete", args=[fresh.pk]))
        self.assertTrue(Fabric.objects.filter(pk=fresh.pk).exists())


class DashboardInventoryTests(StaffTestCase):
    def test_dashboard_counts_and_red_alerts(self):
        make_fabric(code="K0", stock="0")
        make_fabric(code="K1", stock="2.5")
        make_fabric(code="K2", stock="2.9")
        make_fabric(code="K3", stock="3.1")
        make_fabric(code="K9", stock="0", status=Fabric.STATUS_DISCONTINUED)
        r = self.client.get(reverse("backoffice:dashboard"))
        ctx = r.context
        self.assertEqual((ctx["fabric_total"], ctx["fabric_low"], ctx["fabric_out"]), (4, 2, 1))
        self.assertEqual([f.code for f in ctx["fabric_alerts"]], ["K0", "K1", "K2"])
        html = r.content.decode()
        self.assertIn("Cảnh báo kho vải", html)
        self.assertIn("2 / 1", html)
        self.assertIn("stock-badge stock-badge--out", html)
        self.assertEqual(html.count("stock-badge stock-badge--low"), 2)
        self.assertNotIn("K3 —", html)
        self.assertNotIn("K9 —", html)

    def test_no_alert_panel_when_stock_is_healthy(self):
        make_fabric(code="OK", stock="3.1")
        html = self.client.get(reverse("backoffice:dashboard")).content.decode()
        self.assertNotIn("Cảnh báo kho vải", html)
        self.assertIn("0 / 0", html)
