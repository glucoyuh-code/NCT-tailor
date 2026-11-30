from django import forms

from aftercare.models import AlterationTicket
from backoffice.models import Customer, ServiceRequest
from orders.models import TailoringOrder


class AlterationTicketForm(forms.ModelForm):
    class Meta:
        model = AlterationTicket
        fields = ["customer", "tailoring_order", "service_request", "garment", "work", "item_count",
                  "received_date", "due_date", "staff_notes"]
        widgets = {
            "work": forms.Textarea(attrs={"rows": 3}),
            "staff_notes": forms.Textarea(attrs={"rows": 2}),
            "received_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "due_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("received_date", "due_date"):
            self.fields[name].input_formats = ["%Y-%m-%d"]
        self.fields["customer"].queryset = Customer.objects.order_by("full_name", "pk")
        self.fields["customer"].label_from_instance = lambda c: f"{c.customer_code} · {c.full_name} · {c.phone}"
        self.fields["customer"].empty_label = "— Chọn khách hàng —"
        self.fields["tailoring_order"].queryset = TailoringOrder.objects.select_related("customer").order_by("-created_at")
        self.fields["tailoring_order"].label_from_instance = lambda o: f"{o.order_code} · {o.customer.full_name}"
        self.fields["tailoring_order"].empty_label = "— Không có (đồ ngoài / đơn cũ) —"
        self.fields["service_request"].queryset = ServiceRequest.objects.select_related("customer").order_by("-created_at")
        self.fields["service_request"].label_from_instance = (
            lambda r: f"{r.request_code} · {r.customer.full_name} · {r.get_service_type_display()}")
        self.fields["service_request"].empty_label = "— Không có —"
        if self.instance.pk and not self.instance.is_open:
            for field in self.fields.values():
                field.disabled = True
