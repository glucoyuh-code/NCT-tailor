"""Đặt lịch tư vấn tại cửa hàng (/appointment/ + API) — hành vi phía khách phải giữ nguyên."""

import datetime as dt

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking


def day(n=3):
    return (timezone.localdate() + dt.timedelta(days=n)).isoformat()


SLOT = {"date": day(), "time": "10:00", "service": "bespoke", "people": "1"}
CONTACT = {"name": "Trần Bình", "phone": "0905 111 222", "email": "", "note": "Muốn xem vải"}


class PublicBookingApiTests(TestCase):
    def test_check_then_create(self):
        r = self.client.post(reverse("booking_check"), SLOT).json()
        self.assertTrue(r["ok"] and r["available"])
        r = self.client.post(reverse("booking_create"), {**SLOT, **CONTACT})
        self.assertEqual(r.status_code, 201)
        data = r.json()
        self.assertTrue(data["booked"])
        b = Booking.objects.get()
        self.assertEqual((b.status, b.source, b.customer, b.service_request), ("booked", "website", None, None))
        self.assertEqual(b.note, "Muốn xem vải")

    def test_taken_slot_suggests_alternatives(self):
        self.client.post(reverse("booking_create"), {**SLOT, **CONTACT})
        r = self.client.post(reverse("booking_check"), SLOT).json()
        self.assertFalse(r["available"])
        self.assertTrue(r["suggestions"])
        r = self.client.post(reverse("booking_create"), {**SLOT, **CONTACT, "name": "Khác"}).json()
        self.assertFalse(r["booked"])
        self.assertEqual(Booking.objects.count(), 1)

    def test_cancelled_booking_frees_the_slot(self):
        self.client.post(reverse("booking_create"), {**SLOT, **CONTACT})
        Booking.objects.update(status="cancelled")
        r = self.client.post(reverse("booking_check"), SLOT).json()
        self.assertTrue(r["available"])
        r = self.client.post(reverse("booking_create"), {**SLOT, **CONTACT, "name": "Khách mới"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Booking.objects.exclude(status="cancelled").count(), 1)

    def test_validation_errors_unchanged(self):
        r = self.client.post(reverse("booking_create"), {**SLOT, "name": "", "phone": "12"}).json()
        self.assertFalse(r["ok"])
        self.assertIn("name", r["errors"])
        self.assertIn("phone", r["errors"])

    def test_public_booking_does_not_create_customer_or_request(self):
        from backoffice.models import Customer, ServiceRequest

        self.client.post(reverse("booking_create"), {**SLOT, **CONTACT})
        self.assertEqual(Customer.objects.count(), 0)
        self.assertEqual(ServiceRequest.objects.count(), 0)

    def test_appointment_page(self):
        r = self.client.get(reverse("appointment"))
        self.assertContains(r, "data-check-url")
        self.assertContains(r, reverse("services"))
