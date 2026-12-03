from django.contrib.auth import authenticate
from django.core.management import call_command
from django.test import TestCase

from backoffice.models import Customer
from orders.models import TailoringOrder


class SeedDemoTests(TestCase):
    def test_seed_creates_demo_data_and_is_idempotent(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", verbosity=0)  # lần hai bỏ qua, không lỗi trùng
        self.assertEqual(Customer.objects.count(), 6)
        self.assertTrue(TailoringOrder.objects.filter(status="active").exists())
        self.assertIsNotNone(authenticate(username="quanly", password="demo12345"))
        self.assertIsNotNone(authenticate(phone="0905000001", password="demo12345"))
