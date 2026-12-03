"""
Đơn mua online: khách đặt từ giỏ hàng trên website (chỉ sản phẩm có giá và
được bật "Cho phép mua online"). Nhân viên xác nhận, giao / hẹn nhận, cập nhật
thanh toán. Giá, tên sản phẩm được chụp lại tại thời điểm đặt.
"""

from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from config.fields import EncryptedCharField, PhoneIndexField


class OnlineOrder(models.Model):
    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_SHIPPING = "shipping"
    STATUS_READY = "ready"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Chờ xác nhận"),
        (STATUS_CONFIRMED, "Đã xác nhận"),
        (STATUS_SHIPPING, "Đang giao hàng"),
        (STATUS_READY, "Sẵn sàng nhận tại cửa hàng"),
        (STATUS_COMPLETED, "Hoàn tất"),
        (STATUS_CANCELLED, "Đã hủy"),
    ]
    # Trạng thái được phép chuyển tới (không quay ngược, không sửa đơn đã đóng).
    TRANSITIONS = {
        STATUS_PENDING: {STATUS_CONFIRMED, STATUS_CANCELLED},
        STATUS_CONFIRMED: {STATUS_SHIPPING, STATUS_READY, STATUS_CANCELLED},
        STATUS_SHIPPING: {STATUS_COMPLETED, STATUS_CANCELLED},
        STATUS_READY: {STATUS_COMPLETED, STATUS_CANCELLED},
        STATUS_COMPLETED: set(),
        STATUS_CANCELLED: set(),
    }

    DELIVERY_SHIP = "ship"
    DELIVERY_PICKUP = "pickup"
    DELIVERY_CHOICES = [
        (DELIVERY_SHIP, "Giao hàng tận nơi"),
        (DELIVERY_PICKUP, "Nhận tại cửa hàng"),
    ]

    PAYMENT_COD = "cod"
    PAYMENT_TRANSFER = "transfer"
    PAYMENT_METHOD_CHOICES = [
        (PAYMENT_COD, "Thanh toán khi nhận hàng"),
        (PAYMENT_TRANSFER, "Chuyển khoản (nhân viên gửi thông tin sau khi xác nhận)"),
    ]
    PAYMENT_UNPAID = "unpaid"
    PAYMENT_PAID = "paid"
    PAYMENT_REFUNDED = "refunded"
    PAYMENT_STATUS_CHOICES = [
        (PAYMENT_UNPAID, "Chưa thanh toán"),
        (PAYMENT_PAID, "Đã thanh toán"),
        (PAYMENT_REFUNDED, "Đã hoàn tiền"),
    ]

    customer = models.ForeignKey("backoffice.Customer", on_delete=models.PROTECT,
                                 related_name="online_orders", verbose_name="Khách hàng")
    full_name = models.CharField("Họ tên người nhận", max_length=150)
    phone = EncryptedCharField("Số điện thoại", max_length=20)
    phone_index = PhoneIndexField()
    email = models.EmailField("Email", blank=True)
    delivery_method = models.CharField("Hình thức nhận", max_length=10, choices=DELIVERY_CHOICES)
    address = models.CharField("Địa chỉ giao hàng", max_length=255, blank=True)
    note = models.TextField("Ghi chú của khách", blank=True)
    payment_method = models.CharField("Phương thức thanh toán", max_length=10, choices=PAYMENT_METHOD_CHOICES)
    payment_status = models.CharField("Thanh toán", max_length=10, choices=PAYMENT_STATUS_CHOICES,
                                      default=PAYMENT_UNPAID)
    status = models.CharField("Trạng thái", max_length=12, choices=STATUS_CHOICES, default=STATUS_PENDING)
    subtotal = models.DecimalField("Tiền hàng (VNĐ)", max_digits=13, decimal_places=0)
    shipping_fee = models.DecimalField("Phí giao hàng (VNĐ)", max_digits=13, decimal_places=0, default=0,
                                       validators=[MinValueValidator(0)])
    staff_notes = models.TextField("Ghi chú nội bộ", blank=True)
    cancel_reason = models.CharField("Lý do hủy", max_length=255, blank=True)
    created_at = models.DateTimeField("Ngày đặt", auto_now_add=True)
    updated_at = models.DateTimeField("Cập nhật lần cuối", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "Đơn mua online"
        verbose_name_plural = "Đơn mua online"
        constraints = [
            models.CheckConstraint(condition=models.Q(subtotal__gte=0), name="online_order_subtotal_ok"),
            models.CheckConstraint(condition=models.Q(shipping_fee__gte=0), name="online_order_fee_ok"),
        ]

    def __str__(self):
        return f"{self.code} - {self.full_name}"

    @property
    def code(self):
        return f"OD{self.pk:05d}" if self.pk else "Chưa có mã"

    @property
    def total(self):
        return (self.subtotal or Decimal("0")) + (self.shipping_fee or Decimal("0"))

    @property
    def is_open(self):
        return bool(self.TRANSITIONS.get(self.status))

    def next_statuses(self):
        labels = dict(self.STATUS_CHOICES)
        allowed = self.TRANSITIONS.get(self.status, set())
        if self.delivery_method == self.DELIVERY_PICKUP:
            allowed = allowed - {self.STATUS_SHIPPING}
        else:
            allowed = allowed - {self.STATUS_READY}
        order = [s for s, _ in self.STATUS_CHOICES]
        return [(s, labels[s]) for s in order if s in allowed]


class OnlineOrderItem(models.Model):
    order = models.ForeignKey(OnlineOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="online_order_items",
                                verbose_name="Sản phẩm")
    product_name = models.CharField("Tên sản phẩm lúc đặt", max_length=200)
    color_name = models.CharField("Màu", max_length=60, blank=True)
    size = models.CharField("Kích cỡ", max_length=10, blank=True)
    unit_price = models.DecimalField("Đơn giá lúc đặt", max_digits=12, decimal_places=0,
                                     validators=[MinValueValidator(1)])
    quantity = models.PositiveIntegerField("Số lượng", validators=[MinValueValidator(1), MaxValueValidator(20)])

    class Meta:
        verbose_name = "Sản phẩm trong đơn online"
        verbose_name_plural = "Sản phẩm trong đơn online"

    @property
    def line_total(self):
        return self.unit_price * self.quantity


class OnlineOrderEvent(models.Model):
    """Nhật ký thay đổi của đơn (trạng thái, thanh toán, phí) — ai, lúc nào."""

    order = models.ForeignKey(OnlineOrder, on_delete=models.CASCADE, related_name="events")
    message = models.CharField(max_length=255)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_by_name = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
