"""
Kho vải NCT Tailor.

- Fabric: danh mục vải, tồn kho tính bằng mét (không bao giờ âm).
- StockMovement: lịch sử nhập / xuất / điều chỉnh. Không sửa, không xóa;
  tồn kho của Fabric chỉ thay đổi qua inventory/services.py.
"""

from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

# Tồn trên 0 và dưới 3 m là "Sắp hết" (đúng 3 m chưa cảnh báo); bằng 0 là "Hết hàng".
LOW_STOCK_THRESHOLD = Decimal("3")


class FabricQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=Fabric.STATUS_ACTIVE)

    def out_of_stock(self):
        return self.filter(stock_quantity__lte=0)

    def low_stock(self):
        return self.filter(stock_quantity__gt=0, stock_quantity__lt=LOW_STOCK_THRESHOLD)

    def in_stock(self):
        return self.filter(stock_quantity__gte=LOW_STOCK_THRESHOLD)

    def needs_attention(self):
        """Vải đang sử dụng mà sắp hết hoặc hết hàng (ít tồn nhất lên trước)."""
        return self.active().filter(stock_quantity__lt=LOW_STOCK_THRESHOLD).order_by("stock_quantity", "code")


class Fabric(models.Model):
    STATUS_ACTIVE = "active"
    STATUS_DISCONTINUED = "discontinued"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Đang sử dụng"),
        (STATUS_DISCONTINUED, "Ngừng sử dụng"),
    ]

    LEVEL_OK = "ok"
    LEVEL_LOW = "low"
    LEVEL_OUT = "out"
    LEVEL_CHOICES = [
        (LEVEL_OK, "Còn hàng"),
        (LEVEL_LOW, "Sắp hết"),
        (LEVEL_OUT, "Hết hàng"),
    ]

    UNIT = "m"

    code = models.CharField(
        "Mã vải", max_length=30, unique=True,
        help_text="Ví dụ: VL-NAVY-01. Không trùng với vải khác.",
    )
    name = models.CharField("Tên vải", max_length=150)
    material = models.CharField(
        "Chất liệu", max_length=120,
        help_text="Ví dụ: Wool 100%, Linen, Wool pha lụa.",
    )
    color = models.CharField("Màu sắc", max_length=80)
    supplier = models.CharField("Nhà cung cấp", max_length=150, blank=True)
    image = models.ImageField("Hình ảnh", upload_to="fabrics/", blank=True)
    stock_quantity = models.DecimalField(
        "Tồn kho (m)", max_digits=10, decimal_places=2, default=Decimal("0"),
        validators=[MinValueValidator(Decimal("0"))],
        editable=False,  # chỉ thay đổi qua phiếu nhập / xuất / điều chỉnh
    )
    status = models.CharField(
        "Trạng thái", max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE,
    )
    notes = models.TextField("Ghi chú", blank=True)
    created_at = models.DateTimeField("Ngày tạo", auto_now_add=True)
    updated_at = models.DateTimeField("Cập nhật lần cuối", auto_now=True)

    objects = FabricQuerySet.as_manager()

    class Meta:
        ordering = ["code"]
        verbose_name = "Vải"
        verbose_name_plural = "Kho vải"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(stock_quantity__gte=0),
                name="fabric_stock_not_negative",
            ),
        ]

    def __str__(self):
        return f"{self.code} · {self.name}"

    @property
    def is_active(self):
        return self.status == self.STATUS_ACTIVE

    @property
    def stock_level(self):
        if self.stock_quantity <= 0:
            return self.LEVEL_OUT
        if self.stock_quantity < LOW_STOCK_THRESHOLD:
            return self.LEVEL_LOW
        return self.LEVEL_OK

    @property
    def stock_level_label(self):
        return dict(self.LEVEL_CHOICES)[self.stock_level]

    @property
    def needs_attention(self):
        return self.stock_level != self.LEVEL_OK

    @property
    def can_hard_delete(self):
        """Chỉ xóa hẳn được vải chưa có giao dịch và chưa gắn vào đơn may nào."""
        if not self.pk:
            return False
        return not self.movements.exists() and not self.order_items.exists()


class StockMovement(models.Model):
    TYPE_IN = "in"
    TYPE_OUT = "out"
    TYPE_ADJUST = "adjust"
    TYPE_CHOICES = [
        (TYPE_IN, "Nhập kho"),
        (TYPE_OUT, "Xuất kho"),
        (TYPE_ADJUST, "Điều chỉnh tồn"),
    ]

    fabric = models.ForeignKey(
        Fabric, on_delete=models.PROTECT, related_name="movements", verbose_name="Vải",
    )
    movement_type = models.CharField("Loại giao dịch", max_length=10, choices=TYPE_CHOICES)
    # Số mét thay đổi: dương khi tăng tồn, âm khi giảm tồn.
    change = models.DecimalField("Thay đổi (m)", max_digits=10, decimal_places=2)
    balance_before = models.DecimalField("Tồn trước (m)", max_digits=10, decimal_places=2)
    balance_after = models.DecimalField(
        "Tồn sau (m)", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    reason = models.CharField("Lý do", max_length=255)
    order = models.ForeignKey(
        "orders.TailoringOrder", on_delete=models.PROTECT, null=True, blank=True,
        related_name="fabric_movements", verbose_name="Đơn may liên quan",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="fabric_movements", verbose_name="Nhân viên thực hiện",
    )
    # Lưu tên tại thời điểm giao dịch để lịch sử không mất khi tài khoản bị xóa.
    created_by_name = models.CharField("Tên nhân viên", max_length=150, blank=True)
    created_at = models.DateTimeField("Thời gian", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "Giao dịch kho vải"
        verbose_name_plural = "Lịch sử kho vải"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(balance_after__gte=0),
                name="movement_balance_not_negative",
            ),
        ]

    def __str__(self):
        return f"{self.code} · {self.get_movement_type_display()} {self.change} m"

    @property
    def code(self):
        return f"PK{self.pk:05d}" if self.pk else "Chưa có mã"

    @property
    def quantity(self):
        """Số mét (luôn dương) để hiển thị."""
        return abs(self.change)
