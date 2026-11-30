"""Phân quyền Admin Panel: Quản lý / Nhân viên cửa hàng / Nhân viên kho / tài khoản cũ."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from inventory.models import Fabric, StockMovement
from inventory.services import record_movement

from .permissions import ROLE_GROUPS, can, user_roles

User = get_user_model()


def account(username, role=None, **extra):
    user = User.objects.create_user(username, password="Matkhau#2026", is_staff=True, **extra)
    if role:
        user.groups.add(Group.objects.get(name=ROLE_GROUPS[role]))
    return user


class RoleMatrixTests(TestCase):
    def setUp(self):
        self.fabric = Fabric.objects.create(code="F1", name="Wool", material="Wool", color="Navy")
        record_movement(fabric=self.fabric, movement_type="in", quantity="10", reason="Tồn đầu", user=None)
        self.manager = account("ql", "manager")
        self.store = account("ch", "store")
        self.warehouse = account("kho", "warehouse")
        self.legacy = account("cu")                      # tài khoản cũ chưa gán vai trò
        self.boss = User.objects.create_superuser("boss", password="x")

    def status(self, user, url, method="get", data=None):
        self.client.force_login(user)
        return getattr(self.client, method)(url, data or {}).status_code

    def test_groups_created_by_migration(self):
        self.assertEqual(set(Group.objects.values_list("name", flat=True)) >= set(ROLE_GROUPS.values()), True)

    def test_role_detection(self):
        self.assertEqual(user_roles(self.boss), {"manager"})
        self.assertEqual(user_roles(self.legacy), {"legacy"})
        self.assertTrue(can(self.legacy, "store"))
        self.assertFalse(can(self.legacy, "inventory_stock"))
        self.assertFalse(can(User(username="x", is_staff=False), "dashboard"))
        inactive = account("nghi", "manager", is_active=False)
        self.assertFalse(can(inactive, "dashboard"))

    def test_only_manager_and_warehouse_can_move_stock(self):
        url = reverse("backoffice:fabric_movement_create")
        data = {"fabric": self.fabric.pk, "movement_type": "out", "quantity": "1", "reason": "Cắt"}
        for user, expected in ((self.store, 403), (self.legacy, 403)):
            with self.subTest(user.username):
                self.assertEqual(self.status(user, url), expected)
                self.assertEqual(self.status(user, url, "post", data), expected)
        self.assertEqual(StockMovement.objects.count(), 1)
        for user in (self.warehouse, self.manager, self.boss):
            with self.subTest(user.username):
                self.assertEqual(self.status(user, url, "post", data), 302)
        self.fabric.refresh_from_db()
        self.assertEqual(self.fabric.stock_quantity, Decimal("7"))

    def test_store_staff_can_view_inventory_but_not_manage(self):
        self.assertEqual(self.status(self.store, reverse("backoffice:fabric_list")), 200)
        page = self.client.get(reverse("backoffice:fabric_detail", args=[self.fabric.pk]))
        self.assertNotContains(page, "Ghi phiếu kho")
        self.assertNotContains(page, "Sửa thông tin")
        self.assertContains(page, "Chỉ Quản lý và Nhân viên kho")
        for name, args, method in (("fabric_create", [], "get"), ("fabric_edit", [self.fabric.pk], "get"),
                                   ("fabric_toggle_status", [self.fabric.pk], "post"),
                                   ("fabric_delete", [self.fabric.pk], "post")):
            with self.subTest(name):
                self.assertEqual(self.status(self.store, reverse(f"backoffice:{name}", args=args), method), 403)
        self.fabric.refresh_from_db()
        self.assertTrue(self.fabric.is_active)

    def test_warehouse_is_limited_to_inventory(self):
        allowed = ["dashboard", "fabric_list", "fabric_movement_list", "fabric_create"]
        denied = ["customer_list", "service_request_list", "appointment_list", "tailoring_order_list",
                  "aftercare_list", "product_list", "online_order_list", "support_list", "staff_list"]
        for name in allowed:
            with self.subTest(name):
                self.assertEqual(self.status(self.warehouse, reverse(f"backoffice:{name}")), 200)
        for name in denied:
            with self.subTest(name):
                self.assertEqual(self.status(self.warehouse, reverse(f"backoffice:{name}")), 403)
        html = self.client.get(reverse("backoffice:dashboard")).content.decode()
        self.assertNotIn("Tổng khách hàng", html)
        self.assertNotIn(reverse("backoffice:customer_list"), html)
        self.assertIn(reverse("backoffice:fabric_list"), html)

    def test_sidebar_follows_role(self):
        self.client.force_login(self.store)
        html = self.client.get(reverse("backoffice:dashboard")).content.decode()
        self.assertIn(reverse("backoffice:customer_list"), html)
        self.assertNotIn(reverse("backoffice:staff_list"), html)
        self.assertIn("Nhân viên cửa hàng", html)
        self.client.force_login(self.manager)
        self.assertIn(reverse("backoffice:staff_list"), self.client.get(reverse("backoffice:dashboard")).content.decode())

    def test_staff_pages_manager_only(self):
        for user in (self.store, self.warehouse, self.legacy):
            with self.subTest(user.username):
                self.assertEqual(self.status(user, reverse("backoffice:staff_list")), 403)
                self.assertEqual(self.status(user, reverse("backoffice:staff_create"), "post",
                                             {"username": "hack", "role": "manager", "password1": "Matkhau#2026",
                                              "password2": "Matkhau#2026", "is_active": "on"}), 403)
        self.assertFalse(User.objects.filter(username="hack").exists())
        self.client.logout()
        self.assertEqual(self.client.get(reverse("backoffice:staff_list")).status_code, 302)


class StaffManagementTests(TestCase):
    def setUp(self):
        self.manager = account("ql", "manager")
        self.client.force_login(self.manager)

    def form(self, **extra):
        data = {"username": "lan.kho", "first_name": "Lan", "email": "", "role": "warehouse",
                "is_active": "on", "password1": "Matkhau#2026", "password2": "Matkhau#2026"}
        data.update(extra)
        return data

    def test_create_and_change_role(self):
        r = self.client.post(reverse("backoffice:staff_create"), self.form())
        self.assertRedirects(r, reverse("backoffice:staff_list"))
        user = User.objects.get(username="lan.kho")
        self.assertTrue(user.is_staff and user.check_password("Matkhau#2026"))
        self.assertEqual(user_roles(user), {"warehouse"})
        self.client.post(reverse("backoffice:staff_edit", args=[user.pk]),
                         self.form(role="store", password1="", password2=""))
        user = User.objects.get(pk=user.pk)
        self.assertEqual(user_roles(user), {"store"})
        self.assertTrue(user.check_password("Matkhau#2026"))
        self.client.post(reverse("backoffice:staff_edit", args=[user.pk]), self.form(role="store", is_active="", password1="", password2=""))
        self.assertFalse(User.objects.get(pk=user.pk).is_active)

    def test_invalid_data(self):
        account("trung")
        cases = {
            "duplicate": ({"username": "TRUNG"}, "Tên đăng nhập đã tồn tại."),
            "bad username": ({"username": "có dấu"}, "Chỉ dùng chữ không dấu"),
            "mismatch": ({"password2": "khac#2026X"}, "Hai mật khẩu không khớp."),
            "weak": ({"password1": "123", "password2": "123"}, "This password is too short"),
            "no role": ({"role": ""}, "Vui lòng chọn vai trò."),
            "bad role": ({"role": "admin"}, "Select a valid choice"),
            "no password": ({"password1": "", "password2": ""}, "This field is required"),
        }
        for label, (extra, msg) in cases.items():
            with self.subTest(label):
                self.assertContains(self.client.post(reverse("backoffice:staff_create"), self.form(**extra)), msg)
        self.assertFalse(User.objects.filter(username="lan.kho").exists())

    def test_cannot_lock_or_demote_self(self):
        r = self.client.post(reverse("backoffice:staff_edit", args=[self.manager.pk]),
                             self.form(username="ql", role="store", password1="", password2=""))
        self.assertContains(r, "không thể tự khóa hoặc đổi vai trò")
        self.assertEqual(user_roles(User.objects.get(pk=self.manager.pk)), {"manager"})

    def test_keep_at_least_one_manager(self):
        other = account("ql2", "manager")
        self.client.post(reverse("backoffice:staff_edit", args=[other.pk]),
                         self.form(username="ql2", role="store", password1="", password2=""))
        self.assertEqual(user_roles(User.objects.get(pk=other.pk)), {"store"})
        # còn lại đúng 1 quản lý (chính mình) — đã được chặn ở test trên
        self.assertEqual(sum(1 for u in User.objects.all() if "manager" in user_roles(u)), 1)

    def test_superuser_protected(self):
        boss = User.objects.create_superuser("boss", password="x")
        self.assertEqual(self.client.get(reverse("backoffice:staff_edit", args=[boss.pk])).status_code, 403)
        self.client.force_login(boss)
        r = self.client.post(reverse("backoffice:staff_edit", args=[boss.pk]),
                             self.form(username="boss", role="store", password1="", password2=""))
        self.assertContains(r, "không thể tự khóa hoặc đổi vai trò")

    def test_non_staff_user_not_editable(self):
        customer_user = User.objects.create_user("khach", password="x")
        self.assertEqual(self.client.get(reverse("backoffice:staff_edit", args=[customer_user.pk])).status_code, 404)
