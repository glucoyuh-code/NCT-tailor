from functools import wraps

from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme


def current_account(request):
    """CustomerAccount của người đang đăng nhập (None nếu chưa đăng nhập hoặc là nhân viên)."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated or user.is_staff:
        return None
    return getattr(user, "customer_account", None)


def customer_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        account = current_account(request)
        if account is None:
            if request.user.is_authenticated and request.user.is_staff:
                return redirect("backoffice:dashboard")
            return redirect(f"{reverse('account_login')}?next={request.get_full_path()}")
        if account.must_change_password and request.resolver_match.url_name not in ("account_password", "account_logout"):
            return redirect("account_password")
        request.account = account
        return view(request, *args, **kwargs)
    return wrapped


def safe_next(request, default):
    target = request.POST.get("next") or request.GET.get("next") or ""
    if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return target
    return default
