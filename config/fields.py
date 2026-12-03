"""
Kiểu trường tự mã hóa (AES-256-GCM, xem config/crypto.py).

Trong Python/Django vẫn dùng như trường thường (chuỗi, Decimal, dict); chỉ khi ghi xuống CSDL mới được
mã hóa, đọc lên tự giải mã. Cột trong CSDL là TEXT chứa bản mã.

Không lọc/tìm kiếm trực tiếp được trên trường mã hóa (bản mã luôn khác nhau) — chỉ cho phép `isnull`.
Tìm theo SĐT: dùng trường PhoneIndexField đi kèm (so khớp chỉ mục mù).
"""

import json
from decimal import Decimal, InvalidOperation

from django import forms
from django.core.exceptions import FieldError
from django.db import models

from . import crypto


class EncryptedMixin:
    allowed_lookups = ("isnull",)

    def get_internal_type(self):
        return "TextField"

    def serialize_plain(self, value):
        return str(value)

    def from_db_value(self, value, expression, connection):
        if value is None:
            return None
        return self.to_python(crypto.decrypt(value))

    def get_db_prep_value(self, value, connection, prepared=False):
        if value is None:
            return None
        value = self.to_python(value)
        if value is None:
            return None
        return crypto.encrypt(self.serialize_plain(value))

    def get_lookup(self, lookup_name):
        if lookup_name not in self.allowed_lookups:
            raise FieldError(
                f"Trường '{self.name}' được mã hóa AES-256 nên không lọc bằng '{lookup_name}' được. "
                "Tìm theo SĐT: dùng phone_index (config.crypto.phone_index)."
            )
        return super().get_lookup(lookup_name)

    def get_transform(self, lookup_name):
        return None


class EncryptedCharField(EncryptedMixin, models.CharField):
    """Chuỗi ngắn (SĐT…). max_length chỉ dùng để kiểm tra dữ liệu nhập, cột thật là TEXT."""


class EncryptedDecimalField(EncryptedMixin, models.DecimalField):
    """Số đo (cm). Giữ max_digits/decimal_places để kiểm tra dữ liệu nhập."""

    def to_python(self, value):
        if value is None or value == "":
            return None
        try:
            number = Decimal(str(value))
        except InvalidOperation:
            return super().to_python(value)
        if self.decimal_places is not None and number.is_finite():
            number = number.quantize(Decimal(1).scaleb(-self.decimal_places))
        return number

    def serialize_plain(self, value):
        return format(value, "f")


class EncryptedJSONField(EncryptedMixin, models.Field):
    """Dict/list (bộ số đo) lưu dạng JSON đã mã hóa."""

    empty_strings_allowed = False

    def to_python(self, value):
        if value is None or isinstance(value, (dict, list)):
            return value
        if isinstance(value, (bytes, str)):
            if value == "":
                return None
            return json.loads(value)
        return value

    def serialize_plain(self, value):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)

    def value_to_string(self, obj):
        return self.serialize_plain(self.value_from_object(obj))

    def formfield(self, **kwargs):
        return super().formfield(**{"form_class": forms.JSONField, **kwargs})


class PhoneIndexField(models.CharField):
    """
    Chỉ mục mù của một trường SĐT trong cùng bảng (HMAC-SHA256, 64 ký tự hex).
    Tự tính lại mỗi lần lưu từ trường nguồn `source`.
    """

    def __init__(self, *args, source="phone", **kwargs):
        self.source = source
        kwargs.setdefault("max_length", 64)
        kwargs.setdefault("editable", False)
        kwargs.setdefault("db_index", True)
        kwargs.setdefault("default", "")
        kwargs.setdefault("blank", True)
        super().__init__(*args, **kwargs)

    def deconstruct(self):
        name, path, args, kwargs = super().deconstruct()
        if self.source != "phone":
            kwargs["source"] = self.source
        for key, value in (("max_length", 64), ("editable", False), ("db_index", True), ("default", ""), ("blank", True)):
            if kwargs.get(key) == value:
                kwargs.pop(key)
        if not self.db_index:
            kwargs["db_index"] = False
        return name, path, args, kwargs

    def pre_save(self, model_instance, add):
        value = crypto.phone_index(getattr(model_instance, self.source))
        setattr(model_instance, self.attname, value)
        return value
