
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import (
    require_GET,
    require_http_methods,
)

from .models import Customer, ServiceRequest
from .public_forms import PublicServiceRequestForm


@require_http_methods(["GET", "POST"])
def public_service_request(request):
    """
    Trang công khai để khách gửi yêu cầu dịch vụ.

    Không yêu cầu đăng nhập.
    Không thay đổi hệ thống đặt lịch tư vấn hiện tại.
    """

    if request.method == "POST":
        form = PublicServiceRequestForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data

            with transaction.atomic():
                # Tạo hồ sơ tiếp nhận mới.
                # Chưa tự ghép theo số điện thoại vì
                # chưa xác minh danh tính khách hàng.
                customer = Customer.objects.create(
                    full_name=data["full_name"],
                    phone=data["phone"],
                    email=data.get("email") or "",
                    address=data.get("address") or "",
                )

                service_request = ServiceRequest.objects.create(
                    customer=customer,
                    service_type=data["service_type"],
                    product_name=(
                        data.get("product_name") or ""
                    ),
                    preferred_date=data.get("preferred_date"),
                    preferred_time=data.get("preferred_time"),
                    description=data.get("description") or "",
                    submitted_measurements=(
                        form.measurement_data
                    ),
                    measurements_verified=False,
                    source="website",
                    status="pending",
                )

            # Chỉ lưu mã xác nhận trong phiên hiện tại.
            # Không công khai hồ sơ khách hàng bằng ID URL.
            request.session["service_request_receipt"] = {
                "code": service_request.request_code,
            }

            return redirect("public_service_success")

    else:
        form = PublicServiceRequestForm()

    return render(
        request,
        "backoffice/public_service_request.html",
        {
            "form": form,
        },
    )


@require_GET
@never_cache
def public_service_success(request):
    receipt = request.session.pop(
        "service_request_receipt",
        None,
    )

    if not receipt:
        return redirect("public_service_request")

    return render(
        request,
        "backoffice/public_service_success.html",
        {
            "request_code": receipt["code"],
        },
    )
