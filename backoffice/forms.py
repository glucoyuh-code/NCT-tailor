
from django import forms

from .models import Customer, ServiceRequest


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            "full_name",
            "phone",
            "email",
            "address",
            "shoulder",
            "chest",
            "waist",
            "sleeve_length",
            "shirt_length",
            "notes",
        ]
        widgets = {
            "full_name": forms.TextInput(
                attrs={"placeholder": "Nhập họ và tên"}
            ),
            "phone": forms.TextInput(
                attrs={"placeholder": "Nhập số điện thoại"}
            ),
            "email": forms.EmailInput(
                attrs={"placeholder": "Nhập email"}
            ),
            "notes": forms.Textarea(
                attrs={"rows": 4}
            ),
        }


class ServiceRequestForm(forms.ModelForm):
    class Meta:
        model = ServiceRequest
        fields = [
            "customer",
            "service_type",
            "product_name",
            "preferred_date",
            "preferred_time",
            "description",
        ]
        widgets = {
            "product_name": forms.TextInput(
                attrs={
                    "placeholder": "Ví dụ: Navy Double-Breasted Suit"
                }
            ),
            "preferred_date": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),
            "preferred_time": forms.TimeInput(
                attrs={"type": "time"},
                format="%H:%M",
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Mô tả yêu cầu của khách hàng..."
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["customer"].queryset = (
            Customer.objects.order_by("full_name", "pk")
        )

        # Nhân viên chỉ tạo yêu cầu cho 3 dịch vụ hiện có (không còn cho thuê).
        self.fields["service_type"].choices = [("", "---------")] + list(
            ServiceRequest.ACTIVE_SERVICE_CHOICES
        )

        self.fields["customer"].empty_label = (
            "-- Chọn khách hàng --"
        )

        self.fields["customer"].label_from_instance = (
            lambda customer:
            f"{customer.customer_code} - "
            f"{customer.full_name} - {customer.phone}"
        )

        self.fields["preferred_date"].input_formats = [
            "%Y-%m-%d",
        ]
        self.fields["preferred_time"].input_formats = [
            "%H:%M",
            "%H:%M:%S",
        ]


class ServiceRequestStatusForm(forms.ModelForm):
    class Meta:
        model = ServiceRequest
        fields = [
            "status",
            "staff_notes",
            "measurements_verified",
        ]
        widgets = {
            "staff_notes": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Ghi chú xử lý nội bộ..."
                }
            ),
        }
