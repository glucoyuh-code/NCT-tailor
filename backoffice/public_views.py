"""
Đặt dịch vụ Online — trang công khai, khách không cần đăng nhập.

- Mỗi trang dịch vụ (/personal-tailoring/, /group-tailoring/, /alterations/)
  có form đặt dịch vụ riêng. /bespoke/ và /rental/ cũ chuyển về May đo cá nhân.
- /service-request/ là trang tổng để khách chọn dịch vụ.
- Dữ liệu lưu vào Customer + ServiceRequest, xem ở /management/.

Không liên quan tới Đặt lịch tư vấn tại cửa hàng (/appointment/).
"""

from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods

from accounts.utils import current_account

from .models import Customer, ServiceRequest
from .public_forms import QuickServiceForm, ServiceBookingForm
from .service_catalog import LEGACY_SLUGS, SERVICES, get_service, service_nav


FORM_ANCHOR = "dat-dich-vu"


def _save_request(form, service, account=None):
    data = form.cleaned_data
    with transaction.atomic():
        # Tạo hồ sơ tiếp nhận mới; không tự ghép theo số điện thoại
        # vì chưa xác minh danh tính khách.
        customer = Customer.objects.create(
            full_name=data["full_name"],
            phone=data["phone"],
            email=data.get("email") or "",
            address=data.get("address") or "",
            account=account,
        )
        return ServiceRequest.objects.create(
            customer=customer,
            service_type=service["service_type"],
            product_name=data.get("product_name") or "",
            preferred_date=data.get("preferred_date"),
            preferred_time=data.get("preferred_time"),
            description=data.get("description") or "",
            submitted_measurements=form.measurement_data,
            service_details=form.service_details(),
            measurements_verified=False,
            source="website",
            status="pending",
        )


def _contact_initial(request):
    """Khách đã đăng nhập: điền sẵn họ tên, số điện thoại, email."""
    account = current_account(request)
    if account is None:
        return {}
    return {"full_name": account.user.first_name, "phone": account.phone, "email": account.user.email}


@require_http_methods(["GET", "POST"])
def service_page(request, slug):
    """Trang giới thiệu dịch vụ + form đặt dịch vụ online ngay trên trang."""
    service = get_service(slug)
    if service is None:
        raise Http404("Không tìm thấy dịch vụ")

    if request.method == "POST":
        form = ServiceBookingForm(request.POST, service=service)
        if form.is_valid():
            service_request = _save_request(form, service, current_account(request))
            # Chỉ lưu mã trong phiên; không công khai hồ sơ bằng ID trên URL.
            request.session["service_request_receipt"] = {
                "code": service_request.request_code,
                "service": service["title"],
                "slug": service["slug"],
            }
            return redirect("public_service_success")
    else:
        initial = _contact_initial(request)
        product = request.GET.get("product", "").strip()
        if product:
            initial["product_name"] = product[:200]
        form = ServiceBookingForm(service=service, initial=initial)

    return render(
        request,
        "services/service_page.html",
        {
            "service": service,
            "form": form,
            "services": service_nav(),
            "form_anchor": FORM_ANCHOR,
        },
    )


HUB_FORM_ANCHOR = "dat-nhanh"


@require_http_methods(["GET", "POST"])
def public_service_request(request):
    """
    Trang tổng Dịch vụ NCT Tailor: giới thiệu, form đặt nhanh,
    danh sách 3 dịch vụ (cuộn để xem từng dịch vụ).
    """
    services = service_nav()

    if request.method == "POST":
        form = QuickServiceForm(request.POST, services=services)
        if form.is_valid():
            chosen = SERVICES[form.cleaned_data["service_slug"]]
            service_request = _save_request(form, chosen, current_account(request))
            request.session["service_request_receipt"] = {
                "code": service_request.request_code,
                "service": chosen["title"],
                "slug": chosen["slug"],
            }
            return redirect("public_service_success")
    else:
        # Đường dẫn cũ /service-request/?service=alteration → trang dịch vụ tương ứng.
        wanted = request.GET.get("service", "")
        legacy = {
            **LEGACY_SLUGS,
            "alteration": "alterations",
            "personal": "personal-tailoring", "corporate": "group-tailoring",
        }
        slug = legacy.get(wanted) or (wanted if wanted in SERVICES else None)
        if slug:
            url = reverse(SERVICES[slug]["url_name"])
            return redirect(f"{url}#{FORM_ANCHOR}")
        # Địa chỉ cũ /service-request/ → địa chỉ chính /services/.
        if request.resolver_match.url_name == "public_service_request":
            return redirect("services", permanent=True)
        form = QuickServiceForm(services=services, initial=_contact_initial(request))

    return render(
        request,
        "services/hub.html",
        {
            "services": services,
            "form": form,
            "form_anchor": HUB_FORM_ANCHOR,
        },
    )


@require_GET
@never_cache
def public_service_success(request):
    receipt = request.session.pop("service_request_receipt", None)
    if not receipt:
        return redirect("services")

    service = get_service(receipt.get("slug", ""))
    return render(
        request,
        "services/success.html",
        {
            "request_code": receipt["code"],
            "service_title": receipt.get("service", ""),
            "service": service,
        },
    )
