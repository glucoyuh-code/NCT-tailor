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
    """Ngưỡng cảnh báo: 0 = Hết hàng; trên 0 đến 3 m = Sắp hết; trên 3 m = Còn hàng."""

    CASES = [
        ("0", Fabric.LEVEL_OUT, "Hết hàng"),
        ("2.5", Fabric.LEVEL_LOW, "Sắp hết"),
        ("3", Fabric.LEVEL_LOW, "Sắp hết"),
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
        self.assertEqual(list(Fabric.objects.in_stock().values_list("code", flat=True)), ["F3"])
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
        self.move("out", "7")      # còn 3 m → Sắp hết
        self.assertEqual(self.fabric.stock_level, Fabric.LEVEL_LOW)
        self.move("in", "0.1")     # 3.1 m → Còn hàng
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
