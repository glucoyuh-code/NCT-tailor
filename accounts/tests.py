"""Tài khoản khách hàng: đăng ký, đăng nhập, bảo mật, hồ sơ, đổi mật khẩu."""

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from backoffice.models import Customer

from .models import CustomerAccount, canonical_phone

User = get_user_model()
PASSWORD = "May-do#2026"
REGISTER = {"full_name": "Nguyễn Văn An", "phone": "0905 123 456", "email": "an@example.com",
            "password1": PASSWORD, "password2": PASSWORD, "consent": "on"}


def make_account(phone="0905123456", password=PASSWORD, name="An"):
    user = User.objects.create_user(f"kh{phone}", password=password, first_name=name)
    return CustomerAccount.objects.create(user=user, phone=phone)


class PhoneTests(TestCase):
    def test_canonical(self):
        for raw in ("0905 123 456", "+84 905 123 456", "84905123456", "0905.123.456", "(+84) 905-123-456"):
            with self.subTest(raw):
                self.assertEqual(canonical_phone(raw), "0905123456")


class RegisterTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_register_logs_in_and_is_not_staff(self):
        r = self.client.post(reverse("account_register"), REGISTER)
        self.assertRedirects(r, reverse("account"))
        account = CustomerAccount.objects.get()
        self.assertEqual((account.phone, account.user.first_name, account.user.email), ("0905123456", "Nguyễn Văn An", "an@example.com"))
        self.assertFalse(account.user.is_staff or account.user.is_superuser)
        self.assertContains(self.client.get(reverse("account")), "Xin chào, Nguyễn Văn An")
        # tài khoản khách không vào được Admin
        self.assertEqual(self.client.get(reverse("backoffice:dashboard")).status_code, 403)
        self.assertEqual(self.client.get("/admin/").status_code, 302)

    def test_invalid_register(self):
        make_account()
        cases = {
            "duplicate phone (other format)": ({"phone": "+84 905 123 456"}, "đã có tài khoản"),
            "bad phone": ({"phone": "abc"}, "ký tự không hợp lệ"),
            "mismatch": ({"password2": "Khac#2026xx"}, "Hai mật khẩu không khớp."),
            "short": ({"password1": "a1", "password2": "a1"}, "This password is too short"),
            "numeric": ({"password1": "90512345678", "password2": "90512345678"}, "entirely numeric"),
            "no consent": ({"consent": ""}, "Vui lòng xác nhận"),
            "no name": ({"full_name": " "}, "Vui lòng nhập họ và tên."),
            "bad email": ({"email": "x@"}, "Email chưa đúng định dạng."),
        }
        for label, (extra, msg) in cases.items():
            with self.subTest(label):
                self.assertContains(self.client.post(reverse("account_register"), {**REGISTER, **extra}), msg)
        self.client.post(reverse("account_register"), {**REGISTER, "phone": "0911000111", "website": "spam"})
        self.assertEqual(CustomerAccount.objects.count(), 1)

    def test_open_redirect_blocked(self):
        r = self.client.post(reverse("account_register") + "?next=https://evil.example", {**REGISTER, "next": "https://evil.example"})
        self.assertRedirects(r, reverse("account"))


class LoginTests(TestCase):
    def setUp(self):
        cache.clear()
        self.account = make_account()

    def login(self, phone="0905123456", password=PASSWORD, **extra):
        return self.client.post(reverse("account_login"), {"identifier": phone, "password": password, **extra})

    def test_login_with_any_phone_format_and_next(self):
        r = self.login(phone="+84 905-123-456", next=reverse("account_profile"))
        self.assertRedirects(r, reverse("account_profile"))

    def test_wrong_password_and_unknown_phone_same_message(self):
        self.assertContains(self.login(password="sai"), "Thông tin đăng nhập hoặc mật khẩu không đúng.")
        self.assertContains(self.login(phone="0999999999"), "Thông tin đăng nhập hoặc mật khẩu không đúng.")

    def test_lockout_after_five_failures(self):
        for _ in range(5):
            self.login(password="sai")
        r = self.login()                                 # đúng mật khẩu nhưng đang bị khóa
        self.assertContains(r, "sai quá nhiều lần")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_inactive_customer_and_staff_using_phone_cannot_login(self):
        self.account.user.is_active = False
        self.account.user.save()
        self.assertContains(self.login(), "không đúng")
        staff = User.objects.create_user("nv", password=PASSWORD, is_staff=True)
        CustomerAccount.objects.create(user=staff, phone="0911222333")
        self.assertContains(self.login(phone="0911222333"), "không đúng")

    def test_staff_session_is_not_a_customer(self):
        staff = User.objects.create_user("nv2", password="x", is_staff=True)
        self.client.force_login(staff)
        self.assertRedirects(self.client.get(reverse("account")), reverse("backoffice:dashboard"))
        self.assertRedirects(self.client.get(reverse("account_login")), reverse("backoffice:dashboard"))

    def test_staff_name_routes_to_management_and_rejects_external_next(self):
        staff = User.objects.create_user("nv-noi-bo", password=PASSWORD, is_staff=True)
        response = self.login(phone=staff.username, next="https://evil.example")
        self.assertRedirects(response, reverse("backoffice:dashboard"))

    def test_management_redirects_to_shared_login_and_keeps_requested_page(self):
        staff = User.objects.create_superuser("quan-ly", password=PASSWORD)
        target = reverse("backoffice:staff_list")
        self.assertRedirects(self.client.get(target), f"{reverse('account_login')}?next={target}")
        self.assertRedirects(self.login(phone=staff.username, next=target), target)

    def test_customer_cannot_enter_management(self):
        self.assertRedirects(self.login(), reverse("account"))
        self.assertEqual(self.client.get(reverse("backoffice:dashboard")).status_code, 403)

    def test_pages_require_login(self):
        for name in ("account", "account_profile", "account_password"):
            with self.subTest(name):
                r = self.client.get(reverse(name))
                self.assertRedirects(r, f"{reverse('account_login')}?next={reverse(name)}")

    def test_logout_post_only(self):
        self.login()
        self.assertEqual(self.client.get(reverse("account_logout")).status_code, 405)
        self.client.post(reverse("account_logout"))
        self.assertNotIn("_auth_user_id", self.client.session)


class ProfileTests(TestCase):
    def setUp(self):
        cache.clear()
        self.account = make_account()
        self.client.force_login(self.account.user, backend="accounts.backends.PhoneBackend")

    def test_update_profile(self):
        self.client.post(reverse("account_profile"), {"full_name": "Trần An", "email": "", "address": "12 Bạch Đằng"})
        self.account.refresh_from_db()
        self.account.user.refresh_from_db()
        self.assertEqual((self.account.user.first_name, self.account.address), ("Trần An", "12 Bạch Đằng"))
        self.assertContains(self.client.post(reverse("account_profile"), {"full_name": "", "email": "bad"}), "Vui lòng nhập họ và tên.")

    def test_measurements_only_from_linked_profile(self):
        other = Customer.objects.create(full_name="Người khác", phone="0905123456", chest=100)
        self.assertNotContains(self.client.get(reverse("account_profile")), "Vòng ngực")
        other.account = self.account
        other.save()
        self.assertContains(self.client.get(reverse("account_profile")), "Vòng ngực")

    def test_change_password(self):
        r = self.client.post(reverse("account_password"), {"old_password": "sai", "new_password1": "Moi#2026abc", "new_password2": "Moi#2026abc"})
        self.assertContains(r, "Mật khẩu hiện tại không đúng.")
        r = self.client.post(reverse("account_password"), {"old_password": PASSWORD, "new_password1": "Moi#2026abc", "new_password2": "Khac#2026abc"})
        self.assertContains(r, "Hai mật khẩu mới không khớp.")
        self.client.post(reverse("account_password"), {"old_password": PASSWORD, "new_password1": "Moi#2026abc", "new_password2": "Moi#2026abc"})
        self.account.user.refresh_from_db()
        self.assertTrue(self.account.user.check_password("Moi#2026abc"))
        self.assertEqual(self.client.get(reverse("account")).status_code, 200)   # vẫn đăng nhập

    def test_forced_password_change(self):
        self.account.must_change_password = True
        self.account.save()
        self.assertRedirects(self.client.get(reverse("account_profile")), reverse("account_password"))
        self.client.post(reverse("account_password"), {"old_password": PASSWORD, "new_password1": "Moi#2026abc", "new_password2": "Moi#2026abc"})
        self.account.refresh_from_db()
        self.assertFalse(self.account.must_change_password)
        self.assertEqual(self.client.get(reverse("account_profile")).status_code, 200)
