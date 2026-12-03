"""Bảo mật dữ liệu: AES-256 cho SĐT và số đo, chỉ mục mù để tra SĐT, bcrypt cho mật khẩu, khóa khung giờ."""

import datetime as dt
from decimal import Decimal

from cryptography.exceptions import InvalidTag
from django.contrib.auth import get_user_model
from django.core.exceptions import FieldError
from django.db import IntegrityError, connection, transaction
from django.test import TestCase

from accounts.models import CustomerAccount
from backoffice.models import Customer, ServiceRequest
from config import crypto
from pages.models import Booking


def raw(table, column, pk):
    with connection.cursor() as cur:
        cur.execute(f"SELECT {column} FROM {table} WHERE id = %s", [pk])
        return cur.fetchone()[0]


class EncryptionTests(TestCase):
    def test_phone_and_measurements_are_encrypted_at_rest(self):
        c = Customer.objects.create(full_name="Khách A", phone="0905 111 222", chest=Decimal("96.5"), waist=Decimal("80"))
        for column in ("phone", "chest", "waist"):
            stored = raw("backoffice_customer", column, c.pk)
            self.assertTrue(stored.startswith("aes256gcm$"), column)
            self.assertNotIn("0905", stored)
        c.refresh_from_db()
        self.assertEqual((c.phone, c.chest, c.waist), ("0905 111 222", Decimal("96.5"), Decimal("80.0")))

    def test_same_value_gives_different_ciphertext(self):
        self.assertNotEqual(crypto.encrypt("0905111222"), crypto.encrypt("0905111222"))

    def test_json_measurements_encrypted(self):
        c = Customer.objects.create(full_name="A", phone="0905111222")
        sr = ServiceRequest.objects.create(customer=c, service_type="personal", submitted_measurements={"chest": "96"})
        self.assertTrue(raw("backoffice_servicerequest", "submitted_measurements", sr.pk).startswith("aes256gcm$"))
        sr.refresh_from_db()
        self.assertEqual(sr.submitted_measurements, {"chest": "96"})

    def test_tampered_ciphertext_is_rejected(self):
        token = crypto.encrypt("0905111222")
        broken = token[:-6] + ("A" if token[-6] != "A" else "B") + token[-5:]
        with self.assertRaises(InvalidTag):
            crypto.decrypt(broken)

    def test_lookup_by_phone_uses_blind_index(self):
        c = Customer.objects.create(full_name="A", phone="0905111222")
        for typed in ("0905111222", "+84 905 111 222", "0905.111.222"):
            self.assertEqual(list(Customer.objects.filter(crypto.phone_match(typed))), [c], typed)
        self.assertFalse(Customer.objects.filter(crypto.phone_match("0905")).exists())   # không đủ số
        with self.assertRaises(FieldError):
            Customer.objects.filter(phone__icontains="0905")                             # cấm lọc trên bản mã

    def test_account_phone_unique_and_login(self):
        User = get_user_model()
        u = User.objects.create_user("k1", password="matkhau123")
        CustomerAccount.objects.create(user=u, phone="0905111222")
        with self.assertRaises(IntegrityError), transaction.atomic():
            CustomerAccount.objects.create(user=User.objects.create_user("k2", password="x"), phone="+84905111222")
        self.assertTrue(self.client.login(phone="0905 111 222", password="matkhau123"))


class PasswordTests(TestCase):
    def test_passwords_hashed_with_bcrypt(self):
        user = get_user_model().objects.create_user("nv", password="matkhau123")
        self.assertTrue(user.password.startswith("bcrypt_sha256$$2b$"))
        self.assertTrue(user.check_password("matkhau123"))


class SlotLockTests(TestCase):
    def setUp(self):
        self.day = dt.date.today() + dt.timedelta(days=3)

    def make(self, **kw):
        return Booking.objects.create(date=self.day, time="09:00", service="bespoke", name="A", phone="0905111222", **kw)

    def test_second_booking_same_slot_rejected_by_database(self):
        self.make()
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make()

    def test_cancelled_booking_releases_slot(self):
        b = self.make()
        b.status = "cancelled"
        b.save(update_fields=["status"])
        self.make()                                         # khung giờ đã trống lại
        # mở lại lịch đã hủy khi khung đã có người khác → CSDL từ chối (kể cả cập nhật hàng loạt)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Booking.objects.filter(pk=b.pk).update(status="booked")
