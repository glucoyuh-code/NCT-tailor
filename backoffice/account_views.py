"""
Admin Panel — tài khoản website của khách.

/management/accounts/                     danh sách tài khoản khách
/management/customers/<pk>/account/       (POST) liên kết / bỏ liên kết hồ sơ khách với tài khoản,
                                          đặt lại mật khẩu, khóa / mở khóa tài khoản

Liên kết hồ sơ cũ chỉ làm sau khi nhân viên đã gọi xác minh đúng chủ số điện thoại
(hệ thống chưa có SMS). Mật khẩu tạm chỉ hiện một lần; khách phải đổi khi đăng nhập.
"""

import secrets

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import CustomerAccount, canonical_phone

from .models import Customer
from .permissions import role_required
from config.crypto import phone_index, phone_query as phone_q


def account_suggestions(customer, phone_query=""):
    """Tài khoản có thể là của khách này: cùng số điện thoại, hoặc theo số nhân viên tìm."""
    phones = {canonical_phone(customer.phone)}
    if phone_query:
        phones.add(canonical_phone(phone_query))
    return CustomerAccount.objects.filter(phone_index__in=[phone_index(p) for p in phones if p]).select_related("user")


def _temp_password():
    return f"NCT-{secrets.token_hex(3).upper()}-{secrets.token_hex(2)}"


@role_required("store")
@require_POST
def customer_account_action(request, pk):
    customer = get_object_or_404(Customer.objects.select_related("account__user"), pk=pk)
    action = request.POST.get("action", "")
    back = redirect("backoffice:customer_detail", pk=pk)

    if action == "link":
        account_id = request.POST.get("account_id", "")
        account = CustomerAccount.objects.filter(pk=int(account_id)).first() if account_id.isdigit() else None
        if account is None:
            messages.error(request, "Không tìm thấy tài khoản.")
        elif request.POST.get("verified") != "on":
            messages.error(request, "Hãy gọi xác minh khách là chủ số điện thoại, rồi tích ô xác nhận trước khi liên kết.")
        elif customer.account_id and customer.account_id != account.pk:
            messages.error(request, "Hồ sơ đang liên kết với tài khoản khác. Bỏ liên kết trước.")
        else:
            customer.account = account
            customer.save(update_fields=["account"])
            note = "" if canonical_phone(customer.phone) == account.phone else " (số điện thoại hồ sơ khác số tài khoản)"
            messages.success(request, f"Đã liên kết hồ sơ {customer.customer_code} với tài khoản {account.phone}{note}. "
                                      "Khách sẽ thấy đơn hàng, lịch hẹn và số đo của hồ sơ này.")
    elif action == "unlink":
        if customer.account_id is None:
            messages.error(request, "Hồ sơ chưa liên kết tài khoản.")
        else:
            phone = customer.account.phone
            customer.account = None
            customer.save(update_fields=["account"])
            messages.success(request, f"Đã bỏ liên kết với tài khoản {phone}.")
    elif action in ("reset_password", "toggle_active"):
        account = customer.account
        if account is None:
            messages.error(request, "Hồ sơ chưa liên kết tài khoản.")
        elif action == "reset_password":
            password = _temp_password()
            account.user.set_password(password)
            account.user.save(update_fields=["password"])
            account.must_change_password = True
            account.save(update_fields=["must_change_password"])
            messages.success(request, f"Mật khẩu tạm cho {account.phone}: {password} — chỉ hiện một lần, hãy đọc cho khách. "
                                      "Khách phải đổi mật khẩu khi đăng nhập.")
        else:
            account.user.is_active = not account.user.is_active
            account.user.save(update_fields=["is_active"])
            messages.success(request, f"Tài khoản {account.phone} {'đã được mở lại' if account.user.is_active else 'đã bị khóa'}.")
    else:
        messages.error(request, "Thao tác không hợp lệ.")
    return back


@role_required("store")
def account_list(request):
    keyword = request.GET.get("q", "").strip()
    accounts = CustomerAccount.objects.select_related("user").annotate(n_customers=Count("customers"))
    if keyword:
        cond = Q(user__first_name__icontains=keyword)
        by_phone = phone_q(keyword)   # SĐT đã mã hóa: khớp khi gõ đủ số
        accounts = accounts.filter(cond | by_phone if by_phone else cond)
    if request.GET.get("unlinked") == "1":
        accounts = accounts.filter(n_customers=0)
    page_obj = Paginator(accounts, 30).get_page(request.GET.get("page"))
    # Hồ sơ chưa liên kết, nhóm theo số điện thoại chuẩn hóa (tính một lần cho cả trang).
    wanted = {a.phone for a in page_obj.object_list}
    by_phone = {}
    for c in Customer.objects.filter(account__isnull=True).only("pk", "full_name", "phone"):
        phone = canonical_phone(c.phone)
        if phone in wanted:
            by_phone.setdefault(phone, []).append(c)
    rows = [{"account": a, "customers": list(a.customers.all()[:5]), "suggest": by_phone.get(a.phone, [])[:5]}
            for a in page_obj.object_list]
    return render(request, "backoffice/accounts.html", {
        "rows": rows, "page_obj": page_obj, "keyword": keyword, "unlinked": request.GET.get("unlinked") == "1",
        "total": CustomerAccount.objects.count(),
    })
