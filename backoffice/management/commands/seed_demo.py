"""
Tạo dữ liệu mẫu (giả lập) để chạy thử và chấm bài:

    py manage.py seed_demo

Tất cả tên, số điện thoại, địa chỉ đều là dữ liệu giả. Chạy lại lần hai sẽ bỏ qua
(trừ khi dùng --force trên database trống phần nghiệp vụ). Mật khẩu mọi tài khoản: demo12345.
"""

import datetime as dt
from decimal import Decimal as D

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import CustomerAccount
from aftercare.models import AlterationTicket
from backoffice.models import Customer, ServiceRequest
from backoffice.permissions import ROLE_GROUPS, ROLE_MANAGER, ROLE_STORE, ROLE_WAREHOUSE
from catalog.models import Product
from inventory.models import Fabric, StockMovement
from orders.models import TailoringOrder, TailoringOrderItem
from pages.models import Booking
from shop.models import OnlineOrder, OnlineOrderItem
from support.models import SupportTicket

PASSWORD = "demo12345"

STAFF = [
    ("quanly", "Trần Minh", "Quản lý", ROLE_MANAGER, True),
    ("nhanvien", "Lê Thu", "Hà", ROLE_STORE, False),
    ("kho", "Phạm Văn", "Kiên", ROLE_WAREHOUSE, False),
]

CUSTOMERS = [
    # họ tên, SĐT, email, địa chỉ, (vai, ngực, eo, tay, dài áo)
    ("Nguyễn Văn An", "0905000001", "an.demo@example.com", "12 Bạch Đằng, Hải Châu, Đà Nẵng", (46, 98, 84, 62, 74)),
    ("Trần Quốc Bảo", "0905000002", "bao.demo@example.com", "45 Nguyễn Văn Linh, Thanh Khê, Đà Nẵng", (45, 96, 82, 61, 73)),
    ("Lê Hoàng Cường", "0905000003", "", "8 Lê Duẩn, Hải Châu, Đà Nẵng", (48, 104, 92, 63, 76)),
    ("Phạm Đức Duy", "0905000004", "duy.demo@example.com", "102 Hùng Vương, Hải Châu, Đà Nẵng", (44, 92, 78, 60, 71)),
    ("Võ Minh Em", "0905000005", "", "27 Trần Phú, Hải Châu, Đà Nẵng", (47, 100, 88, 62, 75)),
    ("Đặng Gia Huy", "0905000006", "huy.demo@example.com", "60 Ngô Quyền, Sơn Trà, Đà Nẵng", (46, 97, 83, 61, 74)),
]

FABRICS = [
    # mã, tên, chất liệu, màu, nhà cung cấp, tồn (m)
    ("VL-NAVY-120", "Wool Navy 120s", "Len Merino 120s", "Xanh than", "Vải Ý Biella (demo)", D("28.50")),
    ("VL-CHAR-150", "Wool Charcoal 150s", "Len Merino 150s", "Xám chì", "Vải Ý Biella (demo)", D("15.00")),
    ("LN-GREY-01", "Linen Ghi Xám", "Linen", "Ghi xám", "Linen Việt (demo)", D("2.40")),
    ("CT-WHITE-01", "Cotton Poplin Trắng", "Cotton 100%", "Trắng", "Dệt Phong Phú (demo)", D("40.00")),
    ("TW-BEIGE-01", "Tweed Be Kẻ ô", "Len Tweed", "Be", "Vải Anh (demo)", D("0.00")),
]


class Command(BaseCommand):
    help = "Tạo dữ liệu mẫu (tài khoản test, khách, đơn may, lịch hẹn, kho vải...)."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Vẫn tạo dù đã có dữ liệu mẫu.")

    @transaction.atomic
    def handle(self, *args, force=False, **opts):
        User = get_user_model()
        if User.objects.filter(username="quanly").exists() and not force:
            self.stdout.write("Đã có dữ liệu mẫu (tài khoản 'quanly'), bỏ qua.")
            return

        today = timezone.localdate()
        now = timezone.now()

        def at(days_ago, hour=10):
            day = today - dt.timedelta(days=days_ago)
            return timezone.make_aware(dt.datetime.combine(day, dt.time(hour)))

        # ---- Nhân sự
        staff = {}
        for username, first, last, role, superuser in STAFF:
            user = User.objects.create_user(username, password=PASSWORD, first_name=first, last_name=last,
                                            is_staff=True, is_superuser=superuser)
            user.groups.add(Group.objects.get_or_create(name=ROLE_GROUPS[role])[0])
            staff[role] = user
        store_user = staff[ROLE_STORE]

        # ---- Khách hàng (+ 1 tài khoản website)
        customers = []
        for name, phone, email, address, m in CUSTOMERS:
            shoulder, chest, waist, sleeve, length = (D(x) for x in m)
            customers.append(Customer.objects.create(
                full_name=name, phone=phone, email=email, address=address,
                shoulder=shoulder, chest=chest, waist=waist, sleeve_length=sleeve, shirt_length=length,
            ))
        web_user = User.objects.create_user("kh0905000001", password=PASSWORD,
                                            first_name="Văn An", last_name="Nguyễn", email="an.demo@example.com")
        account = CustomerAccount.objects.create(user=web_user, phone="0905000001",
                                                 address=CUSTOMERS[0][3])
        customers[0].account = account
        customers[0].save(update_fields=["account"])

        # ---- Kho vải + lịch sử nhập
        fabrics = {}
        for code, name, material, color, supplier, qty in FABRICS:
            f = Fabric.objects.create(code=code, name=name, material=material, color=color,
                                      supplier=supplier, stock_quantity=qty)
            fabrics[code] = f
            if qty:
                StockMovement.objects.create(
                    fabric=f, movement_type=StockMovement.TYPE_IN, change=qty, balance_before=0,
                    balance_after=qty, reason="Nhập kho đầu kỳ (dữ liệu mẫu)",
                    created_by=staff[ROLE_WAREHOUSE], created_by_name=staff[ROLE_WAREHOUSE].get_full_name(),
                )

        # ---- Yêu cầu dịch vụ
        def measures(c):
            return {"shoulder": str(c.shoulder), "chest": str(c.chest), "waist": str(c.waist),
                    "sleeve_length": str(c.sleeve_length), "shirt_length": str(c.shirt_length)}

        reqs = [
            ServiceRequest.objects.create(customer=customers[0], service_type="personal",
                                          product_name="Vest Nam Xanh Than Cổ Điển", source="website",
                                          description="Muốn may vest đi làm, vải len xanh than.",
                                          submitted_measurements=measures(customers[0]), status="completed"),
            ServiceRequest.objects.create(customer=customers[1], service_type="personal",
                                          product_name="Suit cưới xám chì", source="website",
                                          description="Cưới tháng sau, cần tư vấn vải.", status="processing"),
            ServiceRequest.objects.create(customer=customers[4], service_type="corporate",
                                          product_name="Đồng phục 12 bộ vest cho công ty", source="website",
                                          description="12 nhân viên, cần báo giá.", status="pending"),
            ServiceRequest.objects.create(customer=customers[5], service_type="alteration",
                                          product_name="Sửa quần âu", source="staff",
                                          description="Lên lai 2 cm.", status="pending"),
        ]

        # ---- Đơn may ở nhiều giai đoạn
        def order(customer, req, stage, status, due_in, items, delivered_ago=None, discount=0):
            o = TailoringOrder.objects.create(
                customer=customer, service_request=req, stage=stage, status=status,
                measurement_snapshot=measures(customer), discount=D(discount),
                expected_delivery_date=today + dt.timedelta(days=due_in),
                actual_delivery_date=(today - dt.timedelta(days=delivered_ago)) if delivered_ago is not None else None,
            )
            for ptype, desc, fabric, price in items:
                TailoringOrderItem.objects.create(order=o, product_type=ptype, description=desc,
                                                  fabric=fabric, fabric_name=fabric.name if fabric else "",
                                                  quantity=1, unit_price=D(price))
            return o

        navy, char, linen, cotton = (fabrics[k] for k in ("VL-NAVY-120", "VL-CHAR-150", "LN-GREY-01", "CT-WHITE-01"))
        o1 = order(customers[0], reqs[0], "completed", "delivered", -5,
                   [("suit", "Vest Nam Xanh Than Cổ Điển", navy, 8500000), ("shirt", "Sơ mi trắng", cotton, 1200000)],
                   delivered_ago=3, discount=200000)
        order(customers[1], reqs[1], "fitting", "active", 6, [("suit", "Suit cưới xám chì", char, 12000000)])
        order(customers[2], None, "cutting", "active", 12, [("jacket", "Blazer linen ghi xám", linen, 6500000)])
        order(customers[3], None, "adjustment", "active", -2, [("trousers", "Quần âu xanh than", navy, 2200000)])  # trễ hẹn
        order(customers[3], None, "received", "active", 20, [("shirt", "Sơ mi trắng tay French cuff", cotton, 1500000)])
        order(customers[2], None, "completed", "delivered", -20,
              [("suit", "Suit xám chì 2 mảnh", char, 11000000)], delivered_ago=18)

        # Xuất vải cho đơn đã giao
        for fabric, used in ((navy, D("3.20")), (cotton, D("1.80"))):
            before = fabric.stock_quantity
            fabric.stock_quantity = before - used
            fabric.save(update_fields=["stock_quantity"])
            StockMovement.objects.create(
                fabric=fabric, movement_type=StockMovement.TYPE_OUT, change=-used, balance_before=before,
                balance_after=fabric.stock_quantity, reason=f"Xuất vải cho đơn {o1.order_code}", order=o1,
                created_by=staff[ROLE_WAREHOUSE], created_by_name=staff[ROLE_WAREHOUSE].get_full_name(),
            )

        # ---- Lịch hẹn (hôm nay, sắp tới, đã qua)
        bookings = [
            (0, "09:00", "bespoke", customers[1], "confirmed", "Thử đồ lần 1"),
            (0, "14:30", "consult", customers[4], "booked", "Tư vấn vải đồng phục"),
            (2, "10:00", "wedding", customers[5], "booked", ""),
            (5, "15:30", "shirt", customers[3], "confirmed", ""),
            (-3, "11:00", "bespoke", customers[0], "visited", "Nhận đồ"),
            (-1, "16:30", "alteration", customers[2], "no_show", ""),
        ]
        for days, time, service, c, status, note in bookings:
            Booking.objects.create(date=today + dt.timedelta(days=days), time=time, service=service,
                                   name=c.full_name, phone=c.phone, email=c.email, note=note,
                                   status=status, customer=c, source="website",
                                   account=c.account if c.account_id else None)

        # ---- Đơn mua online
        products = list(Product.objects.filter(price__isnull=False).order_by("pk")[:4])
        online = [
            (customers[0], OnlineOrder.STATUS_COMPLETED, OnlineOrder.PAYMENT_PAID, 2, OnlineOrder.DELIVERY_PICKUP),
            (customers[5], OnlineOrder.STATUS_COMPLETED, OnlineOrder.PAYMENT_PAID, 9, OnlineOrder.DELIVERY_SHIP),
            (customers[1], OnlineOrder.STATUS_CONFIRMED, OnlineOrder.PAYMENT_UNPAID, 1, OnlineOrder.DELIVERY_SHIP),
            (customers[4], OnlineOrder.STATUS_PENDING, OnlineOrder.PAYMENT_UNPAID, 0, OnlineOrder.DELIVERY_SHIP),
        ]
        for i, (c, status, paid, days_ago, delivery) in enumerate(online):
            if not products:
                break
            p = products[i % len(products)]
            fee = D(30000) if delivery == OnlineOrder.DELIVERY_SHIP else D(0)
            o = OnlineOrder.objects.create(
                customer=c, full_name=c.full_name, phone=c.phone, email=c.email, delivery_method=delivery,
                address=c.address if delivery == OnlineOrder.DELIVERY_SHIP else "",
                payment_method=OnlineOrder.PAYMENT_COD, payment_status=paid, status=status,
                subtotal=p.price, shipping_fee=fee,
            )
            OnlineOrderItem.objects.create(order=o, product=p, product_name=p.name, size="M",
                                           unit_price=p.price, quantity=1)
            OnlineOrder.objects.filter(pk=o.pk).update(created_at=at(days_ago, 9 + i))

        # ---- Chỉnh sửa & hậu mãi
        AlterationTicket.objects.create(customer=customers[0], tailoring_order=o1, garment="Quần âu xanh than",
                                        work="Lên lai 1.5 cm", status=AlterationTicket.STATUS_DELIVERED,
                                        fee_type=AlterationTicket.FEE_FREE, due_date=today - dt.timedelta(days=1),
                                        delivered_at=at(1, 15), created_by_name=store_user.get_full_name())
        AlterationTicket.objects.create(customer=customers[5], garment="Áo vest xám", work="Bóp eo 1.5 cm",
                                        status=AlterationTicket.STATUS_DELIVERED, fee_type=AlterationTicket.FEE_PAID,
                                        fee_amount=D(250000), due_date=today - dt.timedelta(days=4),
                                        delivered_at=at(4, 16), created_by_name=store_user.get_full_name())
        AlterationTicket.objects.create(customer=customers[2], garment="Sơ mi trắng", work="Thu tay áo 1 cm",
                                        status=AlterationTicket.STATUS_IN_PROGRESS, due_date=today - dt.timedelta(days=1),
                                        created_by_name=store_user.get_full_name())

        # ---- Hỗ trợ khách hàng
        SupportTicket.objects.create(customer=customers[1], full_name=customers[1].full_name, phone=customers[1].phone,
                                     topic="tailoring", message="Cho mình hỏi khi nào thử đồ lần 2?")
        SupportTicket.objects.create(full_name="Khách vãng lai (demo)", phone="0905000099", topic="product",
                                     message="Shop còn vest size 50 không?", source="chatbot",
                                     status="resolved", resolved_at=now, assigned_to=store_user)

        self.stdout.write(self.style.SUCCESS(
            f"Đã tạo dữ liệu mẫu: {len(STAFF)} nhân sự, {len(customers)} khách, "
            f"{TailoringOrder.objects.count()} đơn may, {Booking.objects.count()} lịch hẹn, "
            f"{OnlineOrder.objects.count()} đơn online, {Fabric.objects.count()} loại vải. "
            f"Mật khẩu mọi tài khoản: {PASSWORD}"
        ))
