"""Tài khoản khách hàng: đăng ký, đăng nhập, đăng xuất, hồ sơ, đổi mật khẩu."""

from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from . import throttle
from .forms import LoginForm, ProfileForm, RegisterForm
from .models import CustomerAccount, canonical_phone
from .utils import current_account, customer_required, safe_next

User = get_user_model()


def _ip(request):
    return request.META.get("REMOTE_ADDR", "")


def _staff_notice(request):
    return request.user.is_authenticated and request.user.is_staff


@never_cache
def register(request):
    if current_account(request):
        return redirect("account")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and not _staff_notice(request) and form.is_valid():
        data = form.cleaned_data
        with transaction.atomic():
            user = User.objects.create_user(
                username=f"kh{data['phone']}", password=data["password1"],
                first_name=data["full_name"], email=data.get("email") or "",
            )
            CustomerAccount.objects.create(user=user, phone=data["phone"])
        login(request, user, backend="accounts.backends.PhoneBackend")
        messages.success(request, "Đã tạo tài khoản. Các đơn hàng, lịch hẹn bạn đặt từ bây giờ sẽ hiện trong tài khoản.")
        return redirect(safe_next(request, "/account/"))
    return render(request, "account/register.html", {"form": form, "staff_notice": _staff_notice(request),
                                                     "next": request.GET.get("next", "")})


@never_cache
def login_view(request):
    if current_account(request):
        return redirect("account")
    form = LoginForm(request.POST or None)
    error = ""
    if request.method == "POST" and form.is_valid():
        phone = canonical_phone(form.cleaned_data["phone"])
        if throttle.is_locked(phone, _ip(request)):
            error = "Bạn đã nhập sai quá nhiều lần. Vui lòng thử lại sau 15 phút."
        else:
            user = authenticate(request, phone=phone, password=form.cleaned_data["password"])
            if user is None:
                throttle.fail(phone, _ip(request))
                error = "Số điện thoại hoặc mật khẩu không đúng."
            else:
                throttle.reset(phone, _ip(request))
                login(request, user)
                if user.customer_account.must_change_password:
                    messages.info(request, "Mật khẩu do nhân viên đặt lại — vui lòng đổi mật khẩu mới.")
                    return redirect("account_password")
                return redirect(safe_next(request, "/account/"))
    return render(request, "account/login.html", {"form": form, "error": error, "staff_notice": _staff_notice(request),
                                                  "next": request.GET.get("next") or request.POST.get("next", "")})


@require_POST
def logout_view(request):
    if current_account(request):
        logout(request)
        messages.info(request, "Bạn đã đăng xuất.")
    return redirect("home")


@customer_required
def profile(request):
    account = request.account
    user = account.user
    form = ProfileForm(request.POST or None, initial={"full_name": user.first_name, "email": user.email,
                                                      "address": account.address})
    if request.method == "POST" and form.is_valid():
        user.first_name = form.cleaned_data["full_name"]
        user.email = form.cleaned_data["email"]
        user.save(update_fields=["first_name", "email"])
        account.address = form.cleaned_data["address"]
        account.save(update_fields=["address"])
        messages.success(request, "Đã lưu hồ sơ.")
        return redirect("account_profile")
    return render(request, "account/profile.html", {"form": form, "account": account,
                                                    "measurements": _measurements(account)})


def _measurements(account):
    """Số đo đã được thợ ghi trong hồ sơ khách (mới nhất), chỉ xem."""
    fields = [("shoulder", "Rộng vai"), ("chest", "Vòng ngực"), ("waist", "Vòng eo"),
              ("sleeve_length", "Dài tay"), ("shirt_length", "Dài áo")]
    for customer in account.customers.order_by("-created_at"):
        values = [(label, getattr(customer, key)) for key, label in fields if getattr(customer, key) is not None]
        if values:
            return values
    return []


@customer_required
def change_password(request):
    form = PasswordChangeForm(request.account.user, request.POST or None)
    labels = {"old_password": "Mật khẩu hiện tại", "new_password1": "Mật khẩu mới", "new_password2": "Nhập lại mật khẩu mới"}
    for name, label in labels.items():
        form.fields[name].label = label
    form.error_messages = {**form.error_messages,
                           "password_incorrect": "Mật khẩu hiện tại không đúng.",
                           "password_mismatch": "Hai mật khẩu mới không khớp."}
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        if request.account.must_change_password:
            request.account.must_change_password = False
            request.account.save(update_fields=["must_change_password"])
        messages.success(request, "Đã đổi mật khẩu.")
        return redirect("account")
    return render(request, "account/password.html", {"form": form, "account": request.account})


@customer_required
def overview(request):
    return render(request, "account/overview.html", {"account": request.account})
