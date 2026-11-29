
from django import forms
from django.utils import timezone

from .models import ServiceRequest


class PublicServiceRequestForm(forms.Form):
    full_name = forms.CharField(
        label="Họ và tên",
        max_length=150,
        widget=forms.TextInput(attrs={
            "placeholder": "Nhập họ và tên",
            "autocomplete": "name",
        }),
    )

    phone = forms.CharField(
        label="Số điện thoại",
        max_length=20,
        widget=forms.TextInput(attrs={
            "placeholder": "Số điện thoại liên hệ",
            "autocomplete": "tel",
        }),
    )

    email = forms.EmailField(
        label="Email",
        required=False,
        widget=forms.EmailInput(attrs={
            "placeholder": "Email (không bắt buộc)",
            "autocomplete": "email",
        }),
    )

    address = forms.CharField(
        label="Địa chỉ",
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "Địa chỉ liên hệ (nếu có)",
        }),
    )

    service_type = forms.ChoiceField(
        label="Loại dịch vụ",
        choices=[("", "-- Chọn dịch vụ --")]
                + list(ServiceRequest.SERVICE_CHOICES),
    )

    product_name = forms.CharField(
        label="Mẫu trang phục quan tâm",
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "Ví dụ: Navy Double-Breasted Suit",
        }),
    )

    preferred_date = forms.DateField(
        label="Ngày mong muốn",
        required=False,
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={"type": "date"},
        ),
    )

    preferred_time = forms.TimeField(
        label="Giờ mong muốn",
        required=False,
        input_formats=["%H:%M", "%H:%M:%S"],
        widget=forms.TimeInput(
            format="%H:%M",
            attrs={"type": "time"},
        ),
    )

    description = forms.CharField(
        label="Mô tả yêu cầu",
        required=False,
        max_length=3000,
        widget=forms.Textarea(attrs={
            "rows": 5,
            "placeholder": (
                "Mô tả kiểu dáng, màu sắc, chất liệu, "
                "mục đích sử dụng hoặc yêu cầu riêng..."
            ),
        }),
    )

    # Số đo tham khảo cho may đo (cm).
    shoulder = forms.DecimalField(
        label="Rộng vai (cm)",
        required=False,
        min_value=1,
        max_value=300,
        max_digits=5,
        decimal_places=1,
    )

    chest = forms.DecimalField(
        label="Vòng ngực (cm)",
        required=False,
        min_value=1,
        max_value=300,
        max_digits=5,
        decimal_places=1,
    )

    waist = forms.DecimalField(
        label="Vòng eo (cm)",
        required=False,
        min_value=1,
        max_value=300,
        max_digits=5,
        decimal_places=1,
    )

    sleeve_length = forms.DecimalField(
        label="Dài tay (cm)",
        required=False,
        min_value=1,
        max_value=300,
        max_digits=5,
        decimal_places=1,
    )

    shirt_length = forms.DecimalField(
        label="Dài áo (cm)",
        required=False,
        min_value=1,
        max_value=300,
        max_digits=5,
        decimal_places=1,
    )

    # Thông số tham khảo khi thuê trang phục.
    height = forms.DecimalField(
        label="Chiều cao (cm)",
        required=False,
        min_value=1,
        max_value=300,
        max_digits=5,
        decimal_places=1,
    )

    weight = forms.DecimalField(
        label="Cân nặng (kg)",
        required=False,
        min_value=1,
        max_value=500,
        max_digits=5,
        decimal_places=1,
    )

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()

        digits = "".join(
            character for character in phone
            if character.isdigit()
        )

        if len(digits) < 9 or len(digits) > 15:
            raise forms.ValidationError(
                "Vui lòng nhập số điện thoại hợp lệ."
            )

        if not all(
            character.isdigit() or character in "+-(). "
            for character in phone
        ):
            raise forms.ValidationError(
                "Số điện thoại chứa ký tự không hợp lệ."
            )

        return phone

    def clean_preferred_date(self):
        selected_date = self.cleaned_data.get(
            "preferred_date"
        )

        if selected_date and selected_date < timezone.localdate():
            raise forms.ValidationError(
                "Vui lòng chọn ngày hiện tại hoặc ngày tương lai."
            )

        return selected_date

    def clean(self):
        cleaned_data = super().clean()
        service_type = cleaned_data.get("service_type")

        # Chỉ ghi nhận các số đo phù hợp với dịch vụ.
        # Không yêu cầu khách phải biết số đo trước khi gửi.
        if service_type in ("bespoke", "personal", "corporate"):
            allowed = [
                "shoulder",
                "chest",
                "waist",
                "sleeve_length",
                "shirt_length",
            ]
        elif service_type == "rental":
            allowed = ["height", "weight"]
        else:
            allowed = []

        self.measurement_data = {}

        for name in allowed:
            value = cleaned_data.get(name)

            if value is not None:
                self.measurement_data[name] = str(value)

        return cleaned_data
