from django import forms
from django.contrib.auth import get_user_model, password_validation

from .permissions import ROLE_CHOICES

User = get_user_model()


class StaffForm(forms.Form):
    username = forms.RegexField(
        label="Tên đăng nhập", max_length=150, regex=r"^[\w.@+-]+$",
        error_messages={"invalid": "Chỉ dùng chữ không dấu, số và . @ + - _", "required": "Vui lòng nhập tên đăng nhập."},
    )
    first_name = forms.CharField(label="Họ tên hiển thị", max_length=150, required=False)
    email = forms.EmailField(label="Email", required=False, error_messages={"invalid": "Email chưa đúng định dạng."})
    role = forms.ChoiceField(label="Vai trò", choices=ROLE_CHOICES, widget=forms.RadioSelect,
                             error_messages={"required": "Vui lòng chọn vai trò."})
    is_active = forms.BooleanField(label="Đang làm việc (cho phép đăng nhập)", required=False, initial=True)
    password1 = forms.CharField(label="Mật khẩu", required=False, strip=False, widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))
    password2 = forms.CharField(label="Nhập lại mật khẩu", required=False, strip=False, widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))

    def __init__(self, *args, instance=None, **kwargs):
        self.instance = instance
        super().__init__(*args, **kwargs)
        if instance is not None:
            self.fields["username"].disabled = True
            self.fields["password1"].help_text = "Để trống nếu không đổi mật khẩu."
        else:
            self.fields["password1"].required = True
            self.fields["password2"].required = True

    def clean_username(self):
        username = self.cleaned_data["username"]
        if self.instance is None and User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Tên đăng nhập đã tồn tại.")
        return username

    def clean(self):
        data = super().clean()
        p1, p2 = data.get("password1"), data.get("password2")
        if p1 or p2:
            if p1 != p2:
                self.add_error("password2", "Hai mật khẩu không khớp.")
            else:
                try:
                    password_validation.validate_password(p1, self.instance or User(username=data.get("username", "")))
                except forms.ValidationError as exc:
                    self.add_error("password1", exc)
        return data
