"""Đăng nhập khách hàng bằng số điện thoại + mật khẩu (chỉ tài khoản không phải nhân viên)."""

from django.contrib.auth.backends import ModelBackend

from .models import CustomerAccount, canonical_phone
from config.crypto import phone_index


class PhoneBackend(ModelBackend):
    def authenticate(self, request, phone=None, password=None, **kwargs):
        if not phone or not password:
            return None
        account = CustomerAccount.objects.select_related("user").filter(phone_index=phone_index(phone)).first()
        if account is None:
            # Vẫn băm mật khẩu để thời gian phản hồi không lộ số nào đã đăng ký.
            from django.contrib.auth.hashers import make_password
            make_password(password)
            return None
        user = account.user
        if user.is_staff or not user.check_password(password) or not self.user_can_authenticate(user):
            return None
        return user
