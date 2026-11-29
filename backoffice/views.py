
from django.contrib.admin.views.decorators import staff_member_required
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
from .models import Customer, ServiceRequest


# =========================================
# TRANG 1 - DASHBOARD
# =========================================

@staff_member_required(login_url="/admin/login/")
def dashboard(request):
    context = {
        "total_customers": Customer.objects.count(),
        "total_requests": ServiceRequest.objects.count(),
        "pending_requests": ServiceRequest.objects.filter(
            status="pending"
        ).count(),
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
        },
    )
