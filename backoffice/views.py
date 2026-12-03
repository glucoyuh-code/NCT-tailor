
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.db.models import Q
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from .account_views import account_suggestions
from .permissions import role_required
from .forms import (
    CustomerForm,
    ServiceRequestForm,
    ServiceRequestStatusForm,
)
from .customer_matching import is_empty_intake, same_phone_customers
from .models import Customer, ServiceRequest
from inventory.models import Fabric
from orders.models import TailoringOrder
from pages.models import Booking

from .inventory_views import inventory_summary
from config.crypto import phone_match


# =========================================
# TRANG 1 - DASHBOARD
# =========================================

@role_required("dashboard")
def dashboard(request):
    """Tổng quan theo vai trò: nhân viên kho chỉ thấy phần kho."""
    from aftercare.models import AlterationTicket
    from shop.models import OnlineOrder
    from support.models import SupportTicket

    from .permissions import can

    today = timezone.localdate()
    context = {
        **inventory_summary(),
        "fabric_alerts": Fabric.objects.needs_attention()[:8],
    }
    if can(request.user, "store"):
        active = Booking.objects.exclude(status="cancelled")
        open_after = AlterationTicket.objects.exclude(status__in=["delivered", "cancelled"])
        context.update({
            "total_customers": Customer.objects.count(),
            "pending_requests": ServiceRequest.objects.filter(status="pending").count(),
            "today_appointments": active.filter(date=today).count(),
            "upcoming_appointments": active.filter(date__gte=today).select_related("service_request")[:6],
            "latest_requests": ServiceRequest.objects.select_related("customer")[:6],
            "active_orders": TailoringOrder.objects.filter(status="active").count(),
            "overdue_orders": TailoringOrder.objects.filter(status="active", expected_delivery_date__lt=today).count(),
            "pending_online": OnlineOrder.objects.filter(status="pending").count(),
            "online_to_handle": OnlineOrder.objects.filter(status__in=["pending", "confirmed"]).order_by("created_at")[:6],
            "aftercare_open": open_after.count(),
            "aftercare_fee_pending": open_after.filter(fee_type="pending").count(),
            "aftercare_overdue": open_after.filter(due_date__lt=today).select_related("customer")[:6],
            "support_new": SupportTicket.objects.filter(status="new").count(),
        })
    if can(request.user, "reports"):
        from .report_views import revenue_overview
        context["revenue"] = revenue_overview(today)
    context["updated_at"] = timezone.localtime()
    # Tự cập nhật: trang gọi lại ?live=1 mỗi 30 giây và chỉ thay phần số liệu
    template = "backoffice/_dashboard_live.html" if request.GET.get("live") == "1" else "backoffice/dashboard.html"
    return render(request, template, context)


# =========================================
# TRANG 2 - KHÁCH HÀNG
# =========================================

@role_required("store")
def customer_list(request):
    keyword = request.GET.get("q", "").strip()
    customers = Customer.objects.all()

    if keyword:
        filters = (
            Q(full_name__icontains=keyword)
            | phone_match(keyword)
            | Q(email__icontains=keyword)
        )

        if keyword.upper().startswith("KH"):
            number = keyword[2:]

            if number.isdigit():
                filters |= Q(pk=int(number))

        customers = customers.filter(filters)

    return render(
        request,
        "backoffice/customers.html",
        {
            "customers": customers,
            "keyword": keyword,
        },
    )


@role_required("store")
def customer_create(request):
    if request.method == "POST":
        form = CustomerForm(request.POST)

        if form.is_valid():
            customer = form.save()

            return redirect(
                "backoffice:customer_detail",
                pk=customer.pk,
            )
    else:
        form = CustomerForm()

    return render(
        request,
        "backoffice/customer_form.html",
        {
            "form": form,
            "is_edit": False,
            "customer": None,
        },
    )


@role_required("store")
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    return render(
        request,
        "backoffice/customer_detail.html",
        {
            "customer": customer,
            "service_requests": customer.service_requests.all(),
            "appointments": customer.appointments.select_related(
                "service_request"
            ).order_by("-date", "-time"),
            "account_suggestions": [] if customer.account_id else account_suggestions(
                customer, request.GET.get("account_phone", "")
            ),
            "account_phone": request.GET.get("account_phone", ""),
        },
    )


@role_required("store")
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    if request.method == "POST":
        form = CustomerForm(
            request.POST,
            instance=customer,
        )

        if form.is_valid():
            form.save()

            return redirect(
                "backoffice:customer_detail",
                pk=customer.pk,
            )
    else:
        form = CustomerForm(instance=customer)

    return render(
        request,
        "backoffice/customer_form.html",
        {
            "form": form,
            "is_edit": True,
            "customer": customer,
        },
    )


# =========================================
# YÊU CẦU DỊCH VỤ
# =========================================

@role_required("store")
def service_request_list(request):
    keyword = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    requests = ServiceRequest.objects.select_related(
        "customer"
    ).all()

    valid_statuses = {
        choice[0]
        for choice in ServiceRequest.STATUS_CHOICES
    }

    if status in valid_statuses:
        requests = requests.filter(status=status)
    else:
        status = ""

    if keyword:
        filters = (
            Q(customer__full_name__icontains=keyword)
            | phone_match(keyword, "customer__phone_index")
            | Q(product_name__icontains=keyword)
        )

        if keyword.upper().startswith("YC"):
            number = keyword[2:]

            if number.isdigit():
                filters |= Q(pk=int(number))

        requests = requests.filter(filters)

    context = {
        "requests": requests,
        "keyword": keyword,
        "selected_status": status,
        "status_choices": ServiceRequest.STATUS_CHOICES,
        "total_requests": ServiceRequest.objects.count(),
        "pending_count": ServiceRequest.objects.filter(
            status="pending"
        ).count(),
        "processing_count": ServiceRequest.objects.filter(
            status="processing"
        ).count(),
    }

    return render(
        request,
        "backoffice/service_requests.html",
        context,
    )


@role_required("store")
def service_request_create(request):
    if request.method == "POST":
        form = ServiceRequestForm(request.POST)

        if form.is_valid():
            service_request = form.save(commit=False)

            service_request.source = "staff"
            service_request.status = "pending"

            service_request.save()

            return redirect(
                "backoffice:service_request_detail",
                pk=service_request.pk,
            )
    else:
        initial = {}

        customer_id = request.GET.get("customer")

        if customer_id and customer_id.isdigit():
            if Customer.objects.filter(pk=customer_id).exists():
                initial["customer"] = int(customer_id)

        form = ServiceRequestForm(initial=initial)

    return render(
        request,
        "backoffice/service_request_form.html",
        {
            "form": form,
        },
    )


@role_required("store")
def service_request_detail(request, pk):
    service_request = get_object_or_404(
        ServiceRequest.objects.select_related("customer"),
        pk=pk,
    )

    if (
        request.method == "POST"
        and request.POST.get("action") == "move_customer"
    ):
        return _move_request_customer(request, service_request)

    if request.method == "POST":
        form = ServiceRequestStatusForm(
            request.POST,
            instance=service_request,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                f"Đã cập nhật yêu cầu {service_request.request_code}.",
            )

            return redirect(
                "backoffice:service_request_detail",
                pk=service_request.pk,
            )
    else:
        form = ServiceRequestStatusForm(
            instance=service_request
        )

    # Lấy các đơn may được tạo từ yêu cầu này.
    # Một yêu cầu có thể liên kết với nhiều đơn may.
    tailoring_orders = (
        service_request.tailoring_orders
        .select_related("customer")
        .prefetch_related("items")
        .order_by("-created_at")
    )

    context = {
        "service_request": service_request,
        "form": form,
        "appointments": service_request.appointments.order_by(
            "date",
            "time",
        ),
        "duplicate_customers": same_phone_customers(
            service_request.customer.phone,
            exclude=service_request.customer,
        ),
        "tailoring_orders": tailoring_orders,
    }

    return render(
        request,
        "backoffice/service_request_detail.html",
        context,
    )


# =========================================
# CHUYỂN YÊU CẦU SANG HỒ SƠ KHÁCH HÀNG CŨ
# =========================================

def _move_request_customer(request, service_request):
    """
    Nhân viên xác nhận yêu cầu này thuộc một hồ sơ khách đã có.

    Chuyển:
    - Yêu cầu dịch vụ.
    - Lịch hẹn liên quan.
    - Các đơn may được tạo từ yêu cầu.

    Hồ sơ tạm chỉ bị xóa nếu không còn dữ liệu liên quan.
    """

    target_id = request.POST.get("customer_id", "")

    candidates = {
        c.pk: c
        for c in same_phone_customers(
            service_request.customer.phone,
            exclude=service_request.customer,
        )
    }

    target = (
        candidates.get(int(target_id))
        if target_id.isdigit()
        else None
    )

    if target is None:
        messages.error(
            request,
            "Không tìm thấy hồ sơ phù hợp để chuyển.",
        )

        return redirect(
            "backoffice:service_request_detail",
            pk=service_request.pk,
        )

    old = service_request.customer

    with transaction.atomic():

        # Chuyển yêu cầu sang khách hàng mới.
        service_request.customer = target
        service_request.save(
            update_fields=["customer", "updated_at"]
        )

        # Chuyển các đơn may liên kết với yêu cầu.
        service_request.tailoring_orders.update(
            customer=target
        )

        # Chuyển các lịch hẹn liên quan.
        service_request.appointments.filter(
            customer=old
        ).update(
            customer=target
        )

        # Không xóa hồ sơ nếu vẫn còn đơn may khác liên kết.
        has_other_orders = old.tailoring_orders.exists()

        removed = (
            is_empty_intake(old)
            and not has_other_orders
        )

        old_code = old.customer_code

        if removed:
            old.delete()

    note = (
        f" Đã xóa hồ sơ tạm {old_code} vì không còn dữ liệu."
        if removed
        else ""
    )

    messages.success(
        request,
        (
            f"Đã chuyển {service_request.request_code} "
            f"sang hồ sơ {target.customer_code}.{note}"
        ),
    )

    return redirect(
        "backoffice:service_request_detail",
        pk=service_request.pk,
    )
