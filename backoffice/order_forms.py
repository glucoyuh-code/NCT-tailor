
from django import forms
from django.forms import inlineformset_factory

from orders.models import TailoringOrder, TailoringOrderItem


class TailoringOrderForm(forms.ModelForm):
    class Meta:
        model = TailoringOrder
        fields = [
            "customer",
            "service_request",
            "design_notes",
            "expected_delivery_date",
            "discount",
            "staff_notes",
        ]
        widgets = {
            "expected_delivery_date": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),
            "design_notes": forms.Textarea(attrs={"rows": 3}),
            "staff_notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["expected_delivery_date"].input_formats = [
            "%Y-%m-%d"
        ]
        self.fields["service_request"].required = False

    def clean(self):
        cleaned = super().clean()
        customer = cleaned.get("customer")
        service_request = cleaned.get("service_request")

        if (
            customer
            and service_request
            and service_request.customer_id != customer.pk
        ):
            self.add_error(
                "service_request",
                "Yêu cầu phải thuộc khách hàng đã chọn.",
            )

        return cleaned


class TailoringItemForm(forms.ModelForm):
    class Meta:
        model = TailoringOrderItem
        fields = [
            "product_type",
            "description",
            "fabric_name",
            "quantity",
            "unit_price",
            "notes",
        ]
        widgets = {
            "notes": forms.TextInput(),
        }


TailoringItemFormSet = inlineformset_factory(
    TailoringOrder,
    TailoringOrderItem,
    form=TailoringItemForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
)


class TailoringProgressForm(forms.ModelForm):
    class Meta:
        model = TailoringOrder
        fields = [
            "stage",
            "status",
            "actual_delivery_date",
            "staff_notes",
        ]
        labels = {
            "actual_delivery_date": "Ngày đã bàn giao",
        }
        widgets = {
            "actual_delivery_date": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),
            "staff_notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["actual_delivery_date"].input_formats = [
            "%Y-%m-%d"
        ]

        self.fields["actual_delivery_date"].help_text = (
            "Chỉ nhập khi trạng thái đơn là Đã bàn giao."
        )

    def clean(self):
        cleaned = super().clean()

        status = cleaned.get("status")
        actual_date = cleaned.get("actual_delivery_date")

        if status == "delivered":
            if not actual_date:
                self.add_error(
                    "actual_delivery_date",
                    "Vui lòng chọn ngày bàn giao thực tế.",
                )

        elif status in ("active", "cancelled"):
            if actual_date:
                self.add_error(
                    "actual_delivery_date",
                    "Chỉ được nhập ngày này khi đơn đã bàn giao.",
                )

        return cleaned
