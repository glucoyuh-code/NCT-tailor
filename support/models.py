"""
Yêu cầu hỗ trợ khách hàng (mã HT…): khách gửi từ trang /support/, từ chatbot
(kèm đoạn chat) hoặc nhân viên ghi nhận. Nhân viên phân công, đổi trạng thái,
ghi lại các lần liên hệ / ghi chú nội bộ.
"""

from django.conf import settings
from django.db import models

from config.fields import EncryptedCharField, PhoneIndexField


class SupportTicket(models.Model):
    TOPIC_CHOICES = [
        ("online_order", "Đơn mua online"),
        ("tailoring", "May đo / đơn may"),
        ("appointment", "Lịch hẹn"),
        ("alteration", "Chỉnh sửa & hậu mãi"),
        ("product", "Sản phẩm & giá"),
        ("other", "Khác"),
    ]
    SOURCE_CHOICES = [
        ("form", "Form hỗ trợ trên website"),
        ("chatbot", "Chatbot"),
        ("staff", "Nhân viên ghi nhận"),
    ]
    STATUS_NEW = "new"
    STATUS_CHOICES = [
        ("new", "Mới"),
        ("in_progress", "Đang xử lý"),
        ("waiting", "Chờ khách phản hồi"),
        ("resolved", "Đã giải quyết"),
        ("closed", "Đã đóng"),
    ]
    OPEN_STATUSES = ("new", "in_progress", "waiting")

    customer = models.ForeignKey("backoffice.Customer", on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name="support_tickets", verbose_name="Hồ sơ khách (nếu đã ghép)")
    full_name = models.CharField("Họ tên", max_length=150)
    phone = EncryptedCharField("Số điện thoại", max_length=20)
    phone_index = PhoneIndexField()
    email = models.EmailField("Email", blank=True)
    topic = models.CharField("Chủ đề", max_length=20, choices=TOPIC_CHOICES, default="other")
    reference = models.CharField("Mã đơn liên quan", max_length=20, blank=True,
                                 help_text="OD…, DH…, CS… nếu có")
    message = models.TextField("Nội dung")
    transcript = models.JSONField("Đoạn chat với chatbot", default=list, blank=True)
    source = models.CharField("Nguồn", max_length=10, choices=SOURCE_CHOICES, default="form")
    status = models.CharField("Trạng thái", max_length=15, choices=STATUS_CHOICES, default=STATUS_NEW)
    account = models.ForeignKey("accounts.CustomerAccount", on_delete=models.SET_NULL, null=True, blank=True,
                                related_name="support_tickets", verbose_name="Tài khoản website")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name="support_tickets", verbose_name="Nhân viên phụ trách")
    created_at = models.DateTimeField("Ngày gửi", auto_now_add=True)
    updated_at = models.DateTimeField("Cập nhật lần cuối", auto_now=True)
    resolved_at = models.DateTimeField("Thời điểm giải quyết", null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "Yêu cầu hỗ trợ"
        verbose_name_plural = "Yêu cầu hỗ trợ"

    def __str__(self):
        return f"{self.code} - {self.full_name}"

    @property
    def code(self):
        return f"HT{self.pk:05d}" if self.pk else "Chưa có mã"

    @property
    def is_open(self):
        return self.status in self.OPEN_STATUSES


class SupportNote(models.Model):
    KIND_CHOICES = [
        ("contact", "Đã liên hệ khách"),
        ("internal", "Ghi chú nội bộ"),
        ("system", "Hệ thống"),
    ]
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="notes")
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default="internal")
    channel = models.CharField("Kênh liên hệ", max_length=20, blank=True)
    text = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_by_name = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]
