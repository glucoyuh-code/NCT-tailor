"""Admin: liên kết tài khoản website với hồ sơ khách (có xác minh), đặt lại mật khẩu, khóa tài khoản."""

import re

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomerAccount
from orders.models import TailoringOrder

from .models import Customer

User = get_user_model()


class AccountAdminTests(TestCase):
    def setUp(self):
        cache.clear()
        self.staff = User.objects.create_user("ch", password="x", is_staff=True)
        self.staff.groups.add(Group.objects.get(name="Nhân viên cửa hàng"))
        user = User.objects.create_user("kh0905000111", password="May-do#2026", first_name="An")
        self.account = CustomerAccount.objects.create(user=user, phone="0905000111")
        self.customer = Customer.objects.create(full_name="An", phone="+84 905 000 111", chest=99)
        self.order = TailoringOrder.objects.create(customer=self.customer)
        self.client.force_login(self.staff)
        self.url = reverse("backoffice:customer_account_action", args=[self.customer.pk])

    def act(self, **data):
        return self.client.post(self.url, data, follow=True)

    def customer_sees_order(self):
        c = self.client_class()
        c.force_login(self.account.user, backend="accounts.backends.PhoneBackend")
        return self.order.order_code in c.get(reverse("account_orders")).content.decode()

    def test_suggestion_and_link_requires_verification(self):
        page = self.client.get(reverse("backoffice:customer_detail", args=[self.customer.pk]))
        self.assertEqual(list(page.context["account_suggestions"]), [self.account])   # +84 ↔ 0 khớp
        self.assertFalse(self.customer_sees_order())
        r = self.act(action="link", account_id=self.account.pk)
        self.assertContains(r, "Hãy gọi xác minh")
        self.customer.refresh_from_db()
        self.assertIsNone(self.customer.account)
        self.act(action="link", account_id=self.account.pk, verified="on")
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.account, self.account)
        self.assertTrue(self.customer_sees_order())

    def test_unlink_hides_data_again(self):
        self.act(action="link", account_id=self.account.pk, verified="on")
        self.act(action="unlink")
        self.customer.refresh_from_db()
        self.assertIsNone(self.customer.account)
        self.assertFalse(self.customer_sees_order())

    def test_cannot_steal_profile_linked_to_another_account(self):
        other_user = User.objects.create_user("kh0905999888", password="x")
        other = CustomerAccount.objects.create(user=other_user, phone="0905999888")
        self.act(action="link", account_id=self.account.pk, verified="on")
        r = self.act(action="link", account_id=other.pk, verified="on")
        self.assertContains(r, "Bỏ liên kết trước")
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.account, self.account)

    def test_search_other_phone(self):
        other_user = User.objects.create_user("kh0911222333", password="x")
        other = CustomerAccount.objects.create(user=other_user, phone="0911222333")
        page = self.client.get(reverse("backoffice:customer_detail", args=[self.customer.pk]) + "?account_phone=0911 222 333")
        self.assertIn(other, list(page.context["account_suggestions"]))

    def test_reset_password_forces_change(self):
        self.act(action="link", account_id=self.account.pk, verified="on")
        r = self.act(action="reset_password")
        temp = re.search(r"NCT-[0-9A-F]{6}-[0-9a-f]{4}", r.content.decode()).group(0)
        self.account.refresh_from_db()
        self.assertTrue(self.account.must_change_password)
        self.assertTrue(self.account.user.check_password(temp))
        # chỉ hiện một lần
        self.assertNotContains(self.client.get(reverse("backoffice:customer_detail", args=[self.customer.pk])), temp)
        c = self.client_class()
        r = c.post(reverse("account_login"), {"identifier": "0905000111", "password": temp})
        self.assertRedirects(r, reverse("account_password"))
        self.assertRedirects(c.get(reverse("account_orders")), reverse("account_password"))

    def test_lock_account_logs_customer_out(self):
        self.act(action="link", account_id=self.account.pk, verified="on")
        c = self.client_class()
        c.force_login(self.account.user, backend="accounts.backends.PhoneBackend")
        self.assertEqual(c.get(reverse("account")).status_code, 200)
        self.act(action="toggle_active")
        self.assertEqual(c.get(reverse("account")).status_code, 302)
        self.assertContains(c.post(reverse("account_login"), {"identifier": "0905000111", "password": "May-do#2026"}), "không đúng")
        self.act(action="toggle_active")
        self.account.user.refresh_from_db()
        self.assertTrue(self.account.user.is_active)

    def test_invalid_actions(self):
        self.assertContains(self.act(action="reset_password"), "chưa liên kết")
        self.assertContains(self.act(action="unlink"), "chưa liên kết")
        self.assertContains(self.act(action="link", account_id="999", verified="on"), "Không tìm thấy tài khoản.")
        self.assertContains(self.act(action="hack"), "Thao tác không hợp lệ.")
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_permissions(self):
        kho = User.objects.create_user("kho", password="x", is_staff=True)
        kho.groups.add(Group.objects.get(name="Nhân viên kho"))
        self.client.force_login(kho)
        self.assertEqual(self.client.post(self.url, {"action": "reset_password"}).status_code, 403)
        self.assertEqual(self.client.get(reverse("backoffice:account_list")).status_code, 403)
        self.client.force_login(self.account.user, backend="accounts.backends.PhoneBackend")   # khách không vào Admin
        self.assertEqual(self.client.post(self.url, {"action": "unlink"}).status_code, 403)
        self.customer.refresh_from_db()
        self.assertIsNone(self.customer.account)

    def test_account_list(self):
        r = self.client.get(reverse("backoffice:account_list"))
        row = r.context["rows"][0]
        self.assertEqual((row["account"], row["suggest"]), (self.account, [self.customer]))
        r = self.client.get(reverse("backoffice:account_list") + "?q=+84 905 000 111")
        self.assertEqual(len(r.context["rows"]), 1)
        self.act(action="link", account_id=self.account.pk, verified="on")
        self.assertEqual(len(self.client.get(reverse("backoffice:account_list") + "?unlinked=1").context["rows"]), 0)
