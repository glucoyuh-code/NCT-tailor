from django import forms

from .models import OnlineOrder


def normalize_phone(value):
    return "".join(ch for ch in str(value) if ch.isdigit())


def clean_phone_value(value):
    phone = (value or "").strip()
    if not all(ch.isdigit() or ch in "+-(). " for ch in phone):
        raise forms.ValidationError("Số điện thoại chứa ký tự không hợp lệ.")
    if not 9 <= len(normalize_phone(phone)) <= 15:
        raise forms.ValidationError("Vui lòng nhập số điện thoại hợp lệ (9–15 chữ số).")
    return phone


class CheckoutForm(forms.Form):
    full_name = forms.CharField(label="Họ và tên", max_length=150,
                                error_messages={"required": "Vui lòng nhập họ và tên."},
                                widget=forms.TextInput(attrs={"autocomplete": "name"}))
    phone = forms.CharField(label="Số điện thoại", max_length=20,
                            error_messages={"required": "Vui lòng nhập số điện thoại."},
                            widget=forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}))
    email = forms.EmailField(label="Email (không bắt buộc)", required=False,
                             error_messages={"invalid": "Email chưa đúng định dạng."},
                             widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    delivery_method = forms.ChoiceField(label="Hình thức nhận hàng", choices=OnlineOrder.DELIVERY_CHOICES,
                                       widget=forms.RadioSelect, initial=OnlineOrder.DELIVERY_SHIP)
    address = forms.CharField(label="Địa chỉ giao hàng", max_length=255, required=False,
                              widget=forms.TextInput(attrs={"autocomplete": "street-address"}))
    payment_method = forms.ChoiceField(label="Thanh toán", choices=OnlineOrder.PAYMENT_METHOD_CHOICES,
                                       widget=forms.RadioSelect, initial=OnlineOrder.PAYMENT_COD)
    note = forms.CharField(label="Ghi chú", required=False, max_length=1000,
                           widget=forms.Textarea(attrs={"rows": 3}))
    consent = forms.BooleanField(
        label="Tôi đồng ý để NCT Tailor dùng thông tin trên để xác nhận và giao đơn hàng.",
        error_messages={"required": "Vui lòng xác nhận để chúng tôi xử lý đơn."},
    )
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        if len(name) < 2:
            raise forms.ValidationError("Vui lòng nhập họ và tên.")
        return name

    def clean_phone(self):
        return clean_phone_value(self.cleaned_data["phone"])

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Không gửi được đơn.")
        return ""

    def clean(self):
        data = super().clean()
        if data.get("delivery_method") == OnlineOrder.DELIVERY_SHIP:
            if len((data.get("address") or "").strip()) < 8:
                self.add_error("address", "Vui lòng nhập địa chỉ giao hàng đầy đủ.")
        else:
            data["address"] = ""
        return data


class TrackOrderForm(forms.Form):
    """Một ô tra cứu: mã đơn (OD… / DH…) hoặc số điện thoại đã dùng khi đặt."""

    query = forms.CharField(label="Mã đơn hoặc số điện thoại", max_length=20,
                            error_messages={"required": "Vui lòng nhập mã đơn hoặc số điện thoại."},
                            widget=forms.TextInput(attrs={"placeholder": "VD: DH00012, OD00012 hoặc 0905 123 456"}))

    def clean_query(self):
        value = self.cleaned_data["query"].strip()
        code = value.replace(" ", "").upper()
        if code[:2] in ("OD", "DH") and code[2:].isdigit():
            return ("code", code)
        try:
            return ("phone", clean_phone_value(value))
        except forms.ValidationError:
            raise forms.ValidationError("Nhập mã đơn (VD: DH00012, OD00012) hoặc số điện thoại đặt hàng (9–15 chữ số).")
