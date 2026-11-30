"""Form của Kho vải trong Admin Panel. Nghiệp vụ tồn kho nằm ở inventory/services.py."""

from decimal import Decimal

from django import forms

from inventory.models import Fabric, StockMovement
from orders.models import TailoringOrder

MAX_IMAGE_BYTES = 5 * 1024 * 1024


class FabricForm(forms.ModelForm):
    """Thêm / sửa thông tin vải. Tồn kho không sửa trực tiếp ở đây."""

    initial_stock = forms.DecimalField(
        label="Tồn đầu kỳ (m)", required=False, min_value=Decimal("0"),
        max_digits=10, decimal_places=2,
        help_text="Không bắt buộc. Được ghi thành một phiếu nhập kho “Tồn đầu kỳ”.",
        widget=forms.NumberInput(attrs={"step": "0.01", "min": "0", "inputmode": "decimal", "placeholder": "0"}),
    )

    class Meta:
        model = Fabric
        fields = ["code", "name", "material", "color", "supplier", "image", "notes"]
        widgets = {
            "code": forms.TextInput(attrs={"placeholder": "VD: VL-NAVY-01", "autocapitalize": "characters"}),
            "name": forms.TextInput(attrs={"placeholder": "VD: Wool navy kẻ chìm"}),
            "material": forms.TextInput(attrs={"placeholder": "VD: Wool 100%", "list": "material-options"}),
            "color": forms.TextInput(attrs={"placeholder": "VD: Xanh navy"}),
            "supplier": forms.TextInput(attrs={"placeholder": "VD: Vải Hòa Phát"}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Khổ vải, trọng lượng, vị trí để trong kho…"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:  # sửa vải: tồn kho chỉ đổi qua phiếu kho
            del self.fields["initial_stock"]

    def clean_code(self):
        code = " ".join(self.cleaned_data["code"].split()).upper()
        clash = Fabric.objects.filter(code__iexact=code).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("Mã vải đã tồn tại.")
        return code

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and getattr(image, "size", 0) > MAX_IMAGE_BYTES:
            raise forms.ValidationError("Ảnh tối đa 5 MB.")
        return image

    def clean_initial_stock(self):
        value = self.cleaned_data.get("initial_stock")
        return value or Decimal("0")


class MovementForm(forms.Form):
    """Phiếu nhập / xuất / điều chỉnh. Kiểm tra cuối cùng do services.record_movement."""

    fabric = forms.ModelChoiceField(
        label="Vải", queryset=Fabric.objects.all(),
        error_messages={"required": "Vui lòng chọn vải."},
    )
    movement_type = forms.ChoiceField(
        label="Loại giao dịch", choices=StockMovement.TYPE_CHOICES,
        widget=forms.RadioSelect, initial=StockMovement.TYPE_IN,
    )
    quantity = forms.DecimalField(
        label="Số mét", min_value=Decimal("0"), max_digits=10, decimal_places=2,
        help_text="Nhập / xuất: số mét thay đổi. Điều chỉnh: số tồn thực tế sau kiểm kê.",
        widget=forms.NumberInput(attrs={"step": "0.01", "min": "0", "inputmode": "decimal", "placeholder": "VD: 2.5"}),
        error_messages={"required": "Vui lòng nhập số mét."},
    )
    reason = forms.CharField(
        label="Lý do", max_length=255,
        widget=forms.TextInput(attrs={"placeholder": "VD: Nhập lô mới từ nhà cung cấp / Cắt suit cho khách"}),
        error_messages={"required": "Vui lòng nhập lý do."},
    )
    order = forms.ModelChoiceField(
        label="Đơn may liên quan", required=False,
        queryset=TailoringOrder.objects.select_related("customer").order_by("-created_at"),
        help_text="Nên chọn khi xuất vải để cắt may cho một đơn.",
    )
    confirm_duplicate = forms.BooleanField(
        label="Tôi xác nhận cần xuất thêm vải này cho đơn", required=False,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["order"].empty_label = "— Không gắn đơn may —"
        self.fields["fabric"].empty_label = "— Chọn vải —"
        self.fields["order"].label_from_instance = (
            lambda o: f"{o.order_code} · {o.customer.full_name} · {o.get_status_display()}"
        )
        self.fields["fabric"].label_from_instance = (
            lambda f: f"{f.code} · {f.name} — tồn {f.stock_quantity} m"
            + ("" if f.is_active else " (ngừng sử dụng)")
        )
        self.duplicate_meters = None

    def clean(self):
        data = super().clean()
        fabric, order = data.get("fabric"), data.get("order")
        if (
            fabric and order
            and data.get("movement_type") == StockMovement.TYPE_OUT
            and not data.get("confirm_duplicate")
        ):
            from inventory.services import exported_for_order

            already = exported_for_order(fabric, order)
            if already > 0:
                self.duplicate_meters = already
                self.add_error(
                    "confirm_duplicate",
                    f"Vải {fabric.code} đã được xuất {already} m cho đơn {order.order_code}. "
                    "Kiểm tra để tránh trừ kho hai lần; đánh dấu xác nhận nếu thật sự cần xuất thêm.",
                )
        return data
