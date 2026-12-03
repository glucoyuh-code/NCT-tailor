from django import forms
from django.contrib.auth import get_user_model, password_validation

from shop.forms import clean_phone_value

from .models import CustomerAccount, canonical_phone
from config.crypto import phone_index

User = get_user_model()


class RegisterForm(forms.Form):
    full_name = forms.CharField(label="Họ và tên", max_length=150,
                                error_messages={"required": "Vui lòng nhập họ và tên."},
                                widget=forms.TextInput(attrs={"autocomplete": "name"}))
    phone = forms.CharField(label="Số điện thoại", max_length=20,
                            error_messages={"required": "Vui lòng nhập số điện thoại."},
                            widget=forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}))
    email = forms.EmailField(label="Email (không bắt buộc)", required=False,
                             error_messages={"invalid": "Email chưa đúng định dạng."},
                             widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    password1 = forms.CharField(label="Mật khẩu", strip=False,
                                error_messages={"required": "Vui lòng nhập mật khẩu."},
                                widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
                                help_text="Ít nhất 8 ký tự, không quá đơn giản và không toàn số.")
    password2 = forms.CharField(label="Nhập lại mật khẩu", strip=False,
                                error_messages={"required": "Vui lòng nhập lại mật khẩu."},
                                widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))
    consent = forms.BooleanField(label="Tôi đồng ý để NCT Tailor lưu thông tin để quản lý đơn hàng và lịch hẹn của tôi.",
                                 error_messages={"required": "Vui lòng xác nhận để tạo tài khoản."})
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        if len(name) < 2:
            raise forms.ValidationError("Vui lòng nhập họ và tên.")
        return name

    def clean_phone(self):
        phone = canonical_phone(clean_phone_value(self.cleaned_data["phone"]))
        if CustomerAccount.objects.filter(phone_index=phone_index(phone)).exists():
            raise forms.ValidationError("Số điện thoại này đã có tài khoản. Vui lòng đăng nhập.")
        return phone

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Không tạo được tài khoản.")
        return ""

    def clean(self):
        data = super().clean()
        p1, p2 = data.get("password1"), data.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "Hai mật khẩu không khớp.")
        elif p1:
            user = User(username=f"kh{data.get('phone', '')}", first_name=data.get("full_name", ""))
            try:
                password_validation.validate_password(p1, user)
            except forms.ValidationError as exc:
                self.add_error("password1", exc)
        return data


class LoginForm(forms.Form):
    identifier = forms.CharField(
        label="Số điện thoại hoặc tên đăng nhập", max_length=150,
        error_messages={"required": "Vui lòng nhập số điện thoại hoặc tên đăng nhập."},
        widget=forms.TextInput(attrs={"autocomplete": "username", "autocapitalize": "none"}),
    )
    password = forms.CharField(label="Mật khẩu", strip=False,
                               error_messages={"required": "Vui lòng nhập mật khẩu."},
                               widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))


class ProfileForm(forms.Form):
    full_name = forms.CharField(label="Họ và tên", max_length=150,
                                error_messages={"required": "Vui lòng nhập họ và tên."})
    email = forms.EmailField(label="Email", required=False, error_messages={"invalid": "Email chưa đúng định dạng."})
    address = forms.CharField(label="Địa chỉ nhận hàng", max_length=255, required=False)

    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        if len(name) < 2:
            raise forms.ValidationError("Vui lòng nhập họ và tên.")
        return name
