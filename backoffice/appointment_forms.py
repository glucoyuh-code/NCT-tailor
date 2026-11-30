"""Form của trang Quản lý lịch hẹn (Admin). Kiểm tra khung giờ dùng pages/booking.py."""

from django import forms

from pages import content
from pages.models import Booking


SERVICE_TO_BOOKING = {
    "bespoke": "bespoke",
    "rental": "rental",
    "alteration": "alteration",
    "personal": "consult",
    "corporate": "bespoke",
    "other": "consult",
}


class AppointmentCreateForm(forms.Form):
    """Nhân viên tạo lịch hẹn (có thể từ một yêu cầu dịch vụ)."""

    date = forms.DateField(
        label="Ngày", input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
    )
    time = forms.ChoiceField(
        label="Khung giờ",
        choices=[("", "Chọn giờ")] + [(t, t) for t in content.BOOKING_SLOTS],
    )
    service = forms.ChoiceField(
        label="Nội dung buổi hẹn",
        choices=[("", "Chọn dịch vụ")] + list(content.BOOKING_SERVICES),
    )
    people = forms.IntegerField(
        label="Số người", min_value=1, max_value=content.BOOKING_MAX_PEOPLE, initial=1,
    )
    name = forms.CharField(label="Họ tên", max_length=120)
    phone = forms.CharField(label="Số điện thoại", max_length=32)
    email = forms.EmailField(label="Email", required=False)
    note = forms.CharField(
        label="Ghi chú cho buổi hẹn", required=False, max_length=1000,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    status = forms.ChoiceField(
        label="Trạng thái", choices=Booking.STATUS_CHOICES[:2], initial="confirmed",
        help_text="Chọn “Đã xác nhận” nếu đã thống nhất giờ với khách.",
    )
    staff_notes = forms.CharField(
        label="Ghi chú nội bộ", required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def booking_data(self):
        """Dữ liệu theo định dạng của pages.booking.validate_request / validate_contact."""
        d = self.cleaned_data
        return {
            "date": d["date"].isoformat(), "time": d["time"], "service": d["service"],
            "people": d["people"], "name": d["name"], "phone": d["phone"],
            "email": d.get("email") or "", "note": d.get("note") or "",
        }


class AppointmentUpdateForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["status", "staff_notes"]
        widgets = {"staff_notes": forms.Textarea(attrs={"rows": 4})}


class AppointmentRescheduleForm(forms.Form):
    date = forms.DateField(
        label="Ngày mới", input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
    )
    time = forms.ChoiceField(
        label="Khung giờ mới",
        choices=[("", "Chọn giờ")] + [(t, t) for t in content.BOOKING_SLOTS],
    )
