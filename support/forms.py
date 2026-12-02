from django import forms

from shop.forms import clean_phone_value

from .models import SupportTicket


class SupportForm(forms.Form):
    full_name = forms.CharField(label="Họ và tên", max_length=150,
                                error_messages={"required": "Vui lòng nhập họ và tên."})
    phone = forms.CharField(label="Số điện thoại", max_length=20,
                            error_messages={"required": "Vui lòng nhập số điện thoại."},
                            widget=forms.TextInput(attrs={"inputmode": "tel", "autocomplete": "tel"}))
    email = forms.EmailField(label="Email (không bắt buộc)", required=False,
                             error_messages={"invalid": "Email chưa đúng định dạng."})
    topic = forms.ChoiceField(label="Chủ đề", choices=SupportTicket.TOPIC_CHOICES, initial="other")
    reference = forms.CharField(label="Mã đơn liên quan (nếu có)", max_length=20, required=False,
                                widget=forms.TextInput(attrs={"placeholder": "OD…, DH…, CS…"}))
    message = forms.CharField(label="Nội dung", max_length=2000,
                              error_messages={"required": "Vui lòng nhập nội dung cần hỗ trợ."},
                              widget=forms.Textarea(attrs={"rows": 5}))
    consent = forms.BooleanField(label="Tôi đồng ý để NCT Tailor dùng thông tin trên để liên hệ hỗ trợ.",
                                 error_messages={"required": "Vui lòng xác nhận để chúng tôi liên hệ với bạn."})
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        if len(name) < 2:
            raise forms.ValidationError("Vui lòng nhập họ và tên.")
        return name

    def clean_phone(self):
        return clean_phone_value(self.cleaned_data["phone"])

    def clean_reference(self):
        ref = self.cleaned_data.get("reference", "").strip().upper().replace(" ", "")
        if ref and not (ref[:2] in ("OD", "DH", "CS", "YC", "LH") and ref[2:].isdigit()):
            raise forms.ValidationError("Mã đơn có dạng OD…, DH… hoặc CS… kèm số.")
        return ref

    def clean_message(self):
        text = self.cleaned_data["message"].strip()
        if len(text) < 5:
            raise forms.ValidationError("Nội dung quá ngắn, vui lòng mô tả rõ hơn.")
        return text

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Không gửi được yêu cầu.")
        return ""


class HandoffForm(SupportForm):
    """Form ngắn trong chatbot: không cần chủ đề / mã đơn / email."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("topic", "reference", "email"):
            self.fields[name].required = False
        self.fields["message"].required = False

    def clean_message(self):
        return (self.cleaned_data.get("message") or "").strip()

    def clean_topic(self):
        return self.cleaned_data.get("topic") or "other"
