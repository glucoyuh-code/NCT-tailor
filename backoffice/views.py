
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.utils import timezone
from django.db.models import Q
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from .forms import (
    CustomerForm,
    ServiceRequestForm,
    ServiceRequestStatusForm,
)
from .customer_matching import is_empty_intake, same_phone_customers
from .models import Customer, ServiceRequest
from pages.models import Booking


# =========================================
# TRANG 1 - DASHBOARD
# =========================================

@staff_member_required(login_url="/admin/login/")
def dashboard(request):
    today = timezone.localdate()
    active = Booking.objects.exclude(status="cancelled")
    context = {
        "total_customers": Customer.objects.count(),
        "total_requests": ServiceRequest.objects.count(),
        "pending_requests": ServiceRequest.objects.filter(
            status="pending"
        ).count(),
        "today_appointments": active.filter(date=today).count(),
        "upcoming_appointments": active.filter(date__gte=today)
        .select_related("service_request")[:6],
        "latest_requests": ServiceRequest.objects.select_related("customer")[:6],
    }

    return render(
        request,
        "backoffice/dashboard.html",
        context,
    )


# =========================================
# TRANG 2 - KHÁCH HÀNG
# =========================================

@staff_member_required(login_url="/admin/login/")
def customer_list(request):
    keyword = request.GET.get("q", "").strip()
    customers = Customer.objects.all()

    if keyword:
        filters = (
            Q(full_name__icontains=keyword)
            | Q(phone__icontains=keyword)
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


@staff_member_required(login_url="/admin/login/")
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


@staff_member_required(login_url="/admin/login/")
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    return render(
        request,
        "backoffice/customer_detail.html",
        {
            "customer": customer,
            "service_requests": customer.service_requests.all(),
            "appointments": customer.appointments.select_related("service_request")
            .order_by("-date", "-time"),
        },
    )


@staff_member_required(login_url="/admin/login/")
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

@staff_member_required(login_url="/admin/login/")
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
            | Q(customer__phone__icontains=keyword)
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


@staff_member_required(login_url="/admin/login/")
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


@staff_member_required(login_url="/admin/login/")
def service_request_detail(request, pk):
    service_request = get_object_or_404(
        ServiceRequest.objects.select_related("customer"),
        pk=pk,
    )

    if request.method == "POST" and request.POST.get("action") == "move_customer":
        return _move_request_customer(request, service_request)

    if request.method == "POST":
        form = ServiceRequestStatusForm(
            request.POST,
            instance=service_request,
        )

        if form.is_valid():
            form.save()

            return redirect(
                "backoffice:service_request_detail",
                pk=service_request.pk,
            )
    else:
        form = ServiceRequestStatusForm(
            instance=service_request
        )

    return render(
        request,
        "backoffice/service_request_detail.html",
        {
            "service_request": service_request,
            "form": form,
            "appointments": service_request.appointments.order_by("date", "time"),
            "duplicate_customers": same_phone_customers(
                service_request.customer.phone,
                exclude=service_request.customer,
            ),
        },
    )


def _move_request_customer(request, service_request):
    """
    Nhân viên xác nhận yêu cầu này thuộc một hồ sơ khách đã có (cùng SĐT).
    Chuyển yêu cầu (và lịch hẹn của nó) sang hồ sơ đó; hồ sơ tạm chỉ bị xóa
    khi đã trống hoàn toàn. Không bao giờ tự chạy — chỉ khi nhân viên bấm.
    """
    target_id = request.POST.get("customer_id", "")
    candidates = {
        c.pk: c for c in same_phone_customers(
            service_request.customer.phone, exclude=service_request.customer,
        )
    }
    target = candidates.get(int(target_id)) if target_id.isdigit() else None
    if target is None:
        messages.error(request, "Không tìm thấy hồ sơ phù hợp để chuyển.")
        return redirect("backoffice:service_request_detail", pk=service_request.pk)

    old = service_request.customer
    with transaction.atomic():
        service_request.customer = target
        service_request.save(update_fields=["customer", "updated_at"])
        service_request.appointments.filter(customer=old).update(customer=target)
        removed = is_empty_intake(old)
        old_code = old.customer_code
        if removed:
            old.delete()

    note = f" Đã xóa hồ sơ tạm {old_code} vì không còn dữ liệu." if removed else ""
    messages.success(request, f"Đã chuyển {service_request.request_code} sang hồ sơ {target.customer_code}.{note}")
    return redirect("backoffice:service_request_detail", pk=service_request.pk)
