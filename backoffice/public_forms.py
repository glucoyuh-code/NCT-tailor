"""
Form Đặt dịch vụ Online (khách không cần đăng nhập).

ServiceBookingForm chỉ tạo những trường mà dịch vụ cần — cấu hình nằm ở
backoffice/service_catalog.py. Vì vậy form Bespoke, Thuê, Sửa đồ,
Personal và Group có trường nhập khác nhau cả trên giao diện lẫn khi kiểm tra.
"""

from django import forms
from django.utils import timezone

from pages import content


# ---------------------------------------------------------------- lựa chọn

GARMENT_CHOICES = [
    ("suit2", "Suit 2 mảnh"),
    ("suit3", "Suit 3 mảnh"),
    ("blazer", "Áo vest lẻ"),
    ("trousers", "Quần âu"),
    ("shirt", "Áo sơ mi"),
    ("vest", "Áo gile"),
]

OCCASION_CHOICES = [
    ("", "Chọn dịp sử dụng"),
    ("office", "Công sở hằng ngày"),
    ("wedding", "Cưới hỏi"),
    ("gala", "Dạ tiệc / sự kiện"),
    ("travel", "Du lịch / thường ngày"),
    ("other", "Khác"),
]

FABRIC_CHOICES = [
    ("", "Chọn chất liệu"),
    ("wool", "Len (wool) bốn mùa"),
    ("linen", "Linen mát cho mùa nóng"),
    ("wool_silk", "Len pha lụa"),
    ("cotton", "Cotton"),
    ("advise", "Chưa chắc — cần tư vấn"),
]

BUDGET_CHOICES = [
    ("", "Chọn mức ngân sách"),
    ("lt5", "Dưới 5 triệu"),
    ("5-10", "5 – 10 triệu"),
    ("10-20", "10 – 20 triệu"),
    ("gt20", "Trên 20 triệu"),
    ("advise", "Cần tư vấn"),
]

RENTAL_EVENT_CHOICES = [
    ("", "Chọn dịp"),
    ("wedding", "Tiệc cưới / phù rể"),
    ("gala", "Dạ tiệc / gala"),
    ("graduation", "Lễ tốt nghiệp"),
    ("photo", "Chụp hình"),
    ("business", "Sự kiện công việc"),
    ("other", "Khác"),
]

SIZE_CHOICES = [
    ("", "Chưa rõ"),
    ("S", "S"),
    ("M", "M"),
    ("L", "L"),
    ("XL", "XL"),
    ("XXL", "XXL"),
]

ALTERATION_ITEM_CHOICES = [
    ("jacket", "Áo vest"),
    ("trousers", "Quần âu"),
    ("shirt", "Áo sơ mi"),
    ("vest", "Áo gile"),
    ("other", "Trang phục khác"),
]

ALTERATION_WORK_CHOICES = [
    ("hem", "Lên / xuống lai quần"),
    ("sleeve", "Chỉnh dài tay áo"),
    ("waist", "Bóp / nới eo"),
    ("shoulder", "Chỉnh vai"),
    ("length", "Chỉnh dài áo"),
    ("lining", "Thay lót / khuy"),
    ("repair", "Vá, sửa đường may"),
    ("other", "Khác"),
]

YES_NO_CHOICES = [
    ("yes", "Có"),
    ("no", "Không"),
]

CONSULT_FOCUS_CHOICES = [
    ("style", "Tư vấn phong cách"),
    ("wardrobe", "Xây dựng tủ đồ"),
    ("fabric", "Chọn vải & chất liệu"),
    ("occasion", "Trang phục cho dịp đặc biệt"),
]

CONSULT_FORMAT_CHOICES = [
    ("store", "Tại cửa hàng"),
    ("home", "Tại nhà / văn phòng"),
    ("video", "Gọi video"),
]

STYLE_CHOICES = [
    ("", "Chọn phong cách"),
    ("classic", "Cổ điển, lịch lãm"),
    ("modern", "Hiện đại, tối giản"),
    ("business", "Công sở chỉn chu"),
    ("smart", "Smart casual"),
    ("unsure", "Chưa rõ — cần gợi ý"),
]

GROUP_TYPE_CHOICES = [
    ("", "Chọn loại nhóm"),
    ("wedding", "Chú rể & phù rể"),
    ("corporate", "Đồng phục doanh nghiệp"),
    ("event", "Sự kiện / biểu diễn"),
    ("family", "Gia đình"),
    ("other", "Khác"),
]

GROUP_MODE_CHOICES = [
    ("tailor", "May đo"),
    ("rent", "Thuê"),
    ("mix", "Kết hợp may & thuê"),
]

CONTACT_CHANNEL_CHOICES = [
    ("phone", "Gọi điện"),
    ("zalo", "Zalo"),
    ("email", "Email"),
]

MEASUREMENT_MODE_CHOICES = [
    ("no", "Chưa có — nhờ NCT đo giúp"),
    ("yes", "Tôi đã có số đo"),
]


def rental_product_choices():
    names = [p["name"] for p in content.PRODUCTS.get("suits", [])]
    return (
        [("", "Chọn mẫu suit"), ("Cần tư vấn chọn mẫu", "Chưa chọn — cần tư vấn")]
        + [(n, n) for n in names]
    )


# ---------------------------------------------------------------- hướng dẫn số đo

# key: (nhãn, đơn vị, min, max, hướng dẫn đo)
MEASUREMENTS = {
    "height": ("Chiều cao", "cm", 100, 230, "Đứng thẳng, không mang giày, đo từ gót chân đến đỉnh đầu."),
    "weight": ("Cân nặng", "kg", 30, 250, "Cân nặng hiện tại, làm tròn đến kg."),
    "neck": ("Vòng cổ", "cm", 25, 60, "Quấn thước quanh chân cổ, chừa một ngón tay để thoải mái."),
    "shoulder": ("Rộng vai", "cm", 30, 70, "Đo từ đầu xương vai trái sang đầu xương vai phải, vòng qua sau gáy."),
    "chest": ("Vòng ngực", "cm", 60, 180, "Quấn thước qua chỗ rộng nhất của ngực, dưới nách, giữ thước song song mặt đất."),
    "waist": ("Vòng eo", "cm", 50, 180, "Đo quanh vị trí bạn thường cài quần, thả lỏng bụng."),
    "hip": ("Vòng mông", "cm", 60, 180, "Đo quanh chỗ nở nhất của mông, chân khép."),
    "sleeve_length": ("Dài tay", "cm", 40, 80, "Từ đầu vai, thả tay tự nhiên, đo đến cổ tay (khớp xương cổ tay)."),
    "shirt_length": ("Dài áo", "cm", 55, 100, "Từ chân cổ sau gáy đo thẳng xuống vị trí muốn áo kết thúc."),
    "trouser_length": ("Dài quần", "cm", 70, 130, "Từ cạp quần ở eo dọc theo đường sườn ngoài xuống mắt cá chân."),
}

TAILOR_MEASUREMENTS = [
    "height", "weight", "neck", "shoulder", "chest",
    "waist", "hip", "sleeve_length", "shirt_length", "trouser_length",
]
RENTAL_MEASUREMENTS = ["height", "weight"]

# Trường riêng của dịch vụ được lưu vào ServiceRequest.service_details.
DETAIL_FIELDS = [
    "garments", "occasion", "fabric", "budget",
    "rental_event", "quantity", "return_date", "usual_size",
    "alteration_items", "item_count", "bought_at_nct", "alteration_works",
    "consult_focus", "consult_format", "style_pref",
    "organization", "group_type", "headcount", "group_mode", "onsite_measure",
    "contact_channel",
]


def _date_widget():
    return forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})


# Số trên sơ đồ đo (templates/services/_measure_figure.html).
GUIDE_NUMBERS = {
    "neck": 1, "shoulder": 2, "chest": 3, "waist": 4,
    "hip": 5, "sleeve_length": 6, "shirt_length": 7, "trouser_length": 8,
}


def _measure_field(key, required=False):
    label, unit, low, high, guide = MEASUREMENTS[key]
    field = forms.DecimalField(
        label=f"{label} ({unit})",
        required=required,
        min_value=low,
        max_value=high,
        max_digits=5,
        decimal_places=1,
        help_text=guide,
        widget=forms.NumberInput(attrs={
            "inputmode": "decimal",
            "step": "0.1",
            "placeholder": unit,
            "min": low,
            "max": high,
        }),
        error_messages={
            "min_value": f"{label} thường từ {low} {unit} trở lên — vui lòng kiểm tra lại.",
            "max_value": f"{label} không quá {high} {unit} — vui lòng kiểm tra lại.",
            "invalid": "Vui lòng nhập số, ví dụ 42 hoặc 42.5.",
        },
    )
    field.guide_no = GUIDE_NUMBERS.get(key)
    return field


def _build_field(name, config):
    """Tạo một trường theo tên. config là phần 'form' trong service_catalog."""
    if name == "garments":
        return forms.MultipleChoiceField(
            label="Loại trang phục",
            choices=GARMENT_CHOICES,
            widget=forms.CheckboxSelectMultiple,
            error_messages={"required": "Vui lòng chọn ít nhất một loại trang phục."},
        )
    if name == "occasion":
        return forms.ChoiceField(label="Dịp sử dụng", choices=OCCASION_CHOICES, required=False)
    if name == "fabric":
        return forms.ChoiceField(label="Chất liệu mong muốn", choices=FABRIC_CHOICES, required=False)
    if name == "budget":
        return forms.ChoiceField(label="Ngân sách dự kiến", choices=BUDGET_CHOICES, required=False)
    if name == "product_name":
        if config.get("measurements") == "rental":
            return forms.ChoiceField(
                label="Mẫu muốn thuê",
                choices=rental_product_choices(),
                error_messages={"required": "Vui lòng chọn mẫu hoặc “Chưa chọn — cần tư vấn”."},
            )
        return forms.CharField(
            label=config.get("product_label", "Mẫu tham khảo"),
            max_length=200,
            required=False,
            widget=forms.TextInput(attrs={"placeholder": config.get("product_placeholder", "")}),
        )
    if name == "rental_event":
        return forms.ChoiceField(label="Dịp sử dụng", choices=RENTAL_EVENT_CHOICES, required=False)
    if name == "quantity":
        return forms.IntegerField(
            label="Số bộ cần thuê", min_value=1, max_value=30, initial=1,
            widget=forms.NumberInput(attrs={"inputmode": "numeric"}),
        )
    if name == "return_date":
        return forms.DateField(
            label="Ngày hoàn trả dự kiến", required=False,
            input_formats=["%Y-%m-%d"], widget=_date_widget(),
        )
    if name == "usual_size":
        return forms.ChoiceField(
            label="Size áo thường mặc", choices=SIZE_CHOICES, required=False,
            help_text="Không bắt buộc — giúp chúng tôi chuẩn bị thêm size dự phòng.",
        )
    if name == "alteration_items":
        return forms.MultipleChoiceField(
            label="Món đồ cần sửa",
            choices=ALTERATION_ITEM_CHOICES,
            widget=forms.CheckboxSelectMultiple,
            error_messages={"required": "Vui lòng chọn ít nhất một món đồ."},
        )
    if name == "item_count":
        return forms.IntegerField(
            label="Tổng số món", min_value=1, max_value=50, initial=1,
            widget=forms.NumberInput(attrs={"inputmode": "numeric"}),
        )
    if name == "bought_at_nct":
        return forms.ChoiceField(
            label="Đồ được may tại NCT Tailor?",
            choices=YES_NO_CHOICES,
            widget=forms.RadioSelect,
            initial="yes",
        )
    if name == "alteration_works":
        return forms.MultipleChoiceField(
            label="Phần cần chỉnh",
            choices=ALTERATION_WORK_CHOICES,
            widget=forms.CheckboxSelectMultiple,
            error_messages={"required": "Vui lòng chọn ít nhất một hạng mục cần sửa."},
        )
    if name == "consult_focus":
        return forms.MultipleChoiceField(
            label="Bạn cần tư vấn về",
            choices=CONSULT_FOCUS_CHOICES,
            widget=forms.CheckboxSelectMultiple,
            error_messages={"required": "Vui lòng chọn ít nhất một nội dung tư vấn."},
        )
    if name == "consult_format":
        return forms.ChoiceField(
            label="Hình thức tư vấn",
            choices=CONSULT_FORMAT_CHOICES,
            widget=forms.RadioSelect(attrs={"data-reveal": "home"}),
            initial="store",
        )
    if name == "style_pref":
        return forms.ChoiceField(label="Phong cách bạn hướng tới", choices=STYLE_CHOICES, required=False)
    if name == "organization":
        return forms.CharField(
            label="Tên nhóm / đơn vị", max_length=150, required=False,
            widget=forms.TextInput(attrs={"placeholder": "Ví dụ: Đám cưới Minh & An, Công ty ABC"}),
        )
    if name == "group_type":
        return forms.ChoiceField(label="Loại nhóm", choices=GROUP_TYPE_CHOICES, required=False)
    if name == "headcount":
        return forms.IntegerField(
            label="Số người", min_value=2, max_value=500,
            widget=forms.NumberInput(attrs={"inputmode": "numeric", "placeholder": "Tối thiểu 2"}),
        )
    if name == "group_mode":
        return forms.ChoiceField(
            label="Hình thức", choices=GROUP_MODE_CHOICES,
            widget=forms.RadioSelect, initial="tailor",
        )
    if name == "onsite_measure":
        return forms.BooleanField(
            label="Mời thợ đến đo tại địa điểm của chúng tôi",
            required=False,
            widget=forms.CheckboxInput(attrs={"data-reveal": "on"}),
        )
    if name == "address":
        return forms.CharField(
            label=config.get("address_label", "Địa chỉ"),
            max_length=255,
            required=False,
            help_text=config.get("address_help", ""),
            widget=forms.TextInput(attrs={"autocomplete": "street-address", "placeholder": "Số nhà, đường, quận"}),
        )
    if name == "preferred_date":
        return forms.DateField(
            label=config.get("date_label", "Ngày mong muốn"),
            required=config.get("date_required", False),
            help_text=config.get("date_help", ""),
            input_formats=["%Y-%m-%d"],
            widget=_date_widget(),
            error_messages={"required": "Vui lòng chọn ngày."},
        )
    if name == "preferred_time":
        return forms.TimeField(
            label=config.get("time_label", "Giờ mong muốn"),
            required=False,
            input_formats=["%H:%M", "%H:%M:%S"],
            widget=forms.TimeInput(format="%H:%M", attrs={"type": "time", "min": "08:00", "max": "21:00"}),
        )
    raise KeyError(name)


class ServiceBookingForm(forms.Form):
    """Form đặt dịch vụ, trường nhập thay đổi theo dịch vụ."""

    # Thông tin liên hệ — dùng chung cho mọi dịch vụ.
    full_name = forms.CharField(
        label="Họ và tên",
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Nguyễn Văn A"}),
        error_messages={"required": "Vui lòng nhập họ và tên."},
    )
    phone = forms.CharField(
        label="Số điện thoại",
        max_length=20,
        widget=forms.TextInput(attrs={
            "autocomplete": "tel", "inputmode": "tel", "placeholder": "09xx xxx xxx",
        }),
        error_messages={"required": "Vui lòng nhập số điện thoại."},
    )
    email = forms.EmailField(
        label="Email",
        required=False,
        widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "ban@email.com"}),
        error_messages={"invalid": "Email chưa đúng định dạng."},
    )
    contact_channel = forms.ChoiceField(
        label="Liên hệ với tôi qua",
        choices=CONTACT_CHANNEL_CHOICES,
        widget=forms.RadioSelect,
        initial="phone",
    )
    description = forms.CharField(
        label="Ghi chú",
        required=False,
        max_length=3000,
        widget=forms.Textarea(attrs={"rows": 4}),
    )
    consent = forms.BooleanField(
        label="Tôi đồng ý để NCT Tailor dùng thông tin trên để liên hệ tư vấn yêu cầu này.",
        error_messages={"required": "Vui lòng xác nhận để chúng tôi có thể liên hệ với bạn."},
    )
    # Bẫy spam: người dùng thật không thấy ô này.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={
        "tabindex": "-1", "autocomplete": "off",
    }))

    def __init__(self, *args, service, **kwargs):
        super().__init__(*args, **kwargs)
        self.service = service
        self.config = service["form"]
        self.measurement_mode = self.config.get("measurements", "none")
        self.measurement_data = {}

        # Trường riêng của dịch vụ: nhóm chính (hiện sẵn) và nhóm mở rộng
        # (gói trong "Thêm chi tiết", không bắt buộc).
        self.main_names = list(self.config.get("fields", []))
        self.extra_names = list(self.config.get("extra", []))
        for name in self.main_names + self.extra_names:
            self.fields[name] = self._make_field(name)
        for name in self.extra_names:  # mục "Thêm chi tiết" luôn không bắt buộc
            self.fields[name].required = False

        # Số đo đầy đủ: chỉ với dịch vụ may đo, và chỉ khi khách chọn "đã có số đo".
        if self.measurement_mode == "optional":
            self.fields["has_measurements"] = forms.ChoiceField(
                label="Số đo",
                choices=MEASUREMENT_MODE_CHOICES,
                widget=forms.RadioSelect(attrs={"data-reveal": "yes"}),
                initial="no",
                required=False,  # không chọn = "chưa có số đo"
            )
            for key in TAILOR_MEASUREMENTS:
                self.fields[key] = _measure_field(key)

        self.fields["description"].label = "Ghi chú"
        self.fields["description"].widget.attrs["placeholder"] = self.config.get("description_placeholder", "")

        # Giữ ngày tối thiểu là hôm nay trên lịch chọn ngày.
        today = timezone.localdate().isoformat()
        for name in ("preferred_date", "return_date"):
            if name in self.fields:
                self.fields[name].widget.attrs["min"] = today

    def _make_field(self, name):
        if name in RENTAL_MEASUREMENTS and self.measurement_mode == "rental":
            field = _measure_field(name, required=True)
            field.error_messages["required"] = "Cần thông tin này để chọn size."
            return field
        return _build_field(name, self.config)

    # ------------------------------------------------------------ cho template

    def main_fields(self):
        return [self[n] for n in self.main_names]

    def extra_fields(self):
        return [self[n] for n in self.extra_names]

    def extra_has_errors(self):
        return any(n in self.errors for n in self.extra_names)

    def contact_fields(self):
        return [self["full_name"], self["phone"], self["email"], self["contact_channel"]]

    def measurement_fields(self):
        if self.measurement_mode == "optional":
            return [self[k] for k in TAILOR_MEASUREMENTS]
        return []

    # ------------------------------------------------------------ kiểm tra

    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        if len(name) < 2:
            raise forms.ValidationError("Vui lòng nhập họ và tên.")
        return name

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not all(ch.isdigit() or ch in "+-(). " for ch in phone):
            raise forms.ValidationError("Số điện thoại chứa ký tự không hợp lệ.")
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 9 or len(digits) > 15:
            raise forms.ValidationError("Vui lòng nhập số điện thoại hợp lệ (9–15 chữ số).")
        return phone

    def clean_preferred_date(self):
        value = self.cleaned_data.get("preferred_date")
        if value and value < timezone.localdate():
            raise forms.ValidationError("Vui lòng chọn ngày hôm nay hoặc một ngày sắp tới.")
        return value

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Không gửi được yêu cầu.")
        return ""

    def clean(self):
        data = super().clean()

        # Ngày hoàn trả không trước ngày nhận.
        start, end = data.get("preferred_date"), data.get("return_date")
        if start and end and end < start:
            self.add_error("return_date", "Ngày hoàn trả phải sau hoặc trùng ngày nhận đồ.")

        # Địa chỉ chỉ bắt buộc khi khách chọn gặp tại nhà / đo tại đơn vị.
        needs_address = (
            data.get("consult_format") == "home"
            or data.get("onsite_measure") is True
        )
        if "address" in self.fields:
            if needs_address and not (data.get("address") or "").strip():
                self.add_error("address", "Vui lòng nhập địa chỉ để thợ đến đúng nơi.")
            if not needs_address:
                data["address"] = ""

        # Số đo: chỉ ghi nhận khi dịch vụ cần, và khi khách chọn "đã có số đo".
        keys = []
        if self.measurement_mode == "rental":
            keys = RENTAL_MEASUREMENTS
        elif self.measurement_mode == "optional" and data.get("has_measurements") == "yes":
            keys = TAILOR_MEASUREMENTS
            if not any(data.get(k) is not None for k in keys) and not any(
                k in self.errors for k in keys
            ):
                self.add_error(
                    "has_measurements",
                    "Hãy nhập ít nhất một số đo, hoặc chọn “Chưa có — nhờ NCT đo giúp”.",
                )
        elif self.measurement_mode == "optional":
            # Khách chọn "chưa có": bỏ qua lỗi của các ô số đo đang ẩn.
            for k in TAILOR_MEASUREMENTS:
                self.errors.pop(k, None)

        self.measurement_data = {
            k: str(data[k]) for k in keys if data.get(k) is not None
        }
        return data

    # ------------------------------------------------------------ lưu

    def service_details(self):
        """Các lựa chọn riêng của dịch vụ, dạng dễ đọc cho Admin Panel."""
        details = []
        for name in DETAIL_FIELDS:
            if name not in self.fields:
                continue
            value = self.cleaned_data.get(name)
            if value in (None, "", [], False):
                continue
            field = self.fields[name]
            if isinstance(field, forms.MultipleChoiceField):
                labels = dict(field.choices)
                text = ", ".join(str(labels.get(v, v)) for v in value)
            elif isinstance(field, forms.ChoiceField):
                text = str(dict(field.choices).get(value, value))
            elif isinstance(field, forms.BooleanField):
                text = "Có"
            elif hasattr(value, "strftime"):
                text = value.strftime("%d/%m/%Y")
            else:
                text = str(value)
            details.append({"key": name, "label": str(field.label), "value": text})
        return details


# ---------------------------------------------------------------- form nhanh (trang tổng Dịch vụ)

QUICK_FORM_CONFIG = {
    "fields": [],
    "extra": [],
    "measurements": "none",
    "date_label": "Ngày mong muốn",
    "date_help": "Không bắt buộc — nhân viên sẽ gọi xác nhận.",
    "date_required": False,
    "description_placeholder": "Không bắt buộc",
}


class QuickServiceForm(ServiceBookingForm):
    """
    Form ngắn ở trang tổng /service-request/: khách chọn 1 trong 5 dịch vụ
    và để lại liên hệ. Chi tiết (số đo, lựa chọn riêng) nằm ở form của
    từng trang dịch vụ.
    """

    def __init__(self, *args, services, **kwargs):
        super().__init__(*args, service={"form": QUICK_FORM_CONFIG}, **kwargs)
        self.service_map = {s["slug"]: s for s in services}
        self.fields["service_slug"] = forms.ChoiceField(
            label="Dịch vụ bạn quan tâm",
            choices=[(s["slug"], s["name_en"]) for s in services],
            widget=forms.RadioSelect,
            error_messages={"required": "Vui lòng chọn một dịch vụ."},
        )
        # Form ngắn: bỏ các ô không cần cho lần liên hệ đầu.
        for name in ("email", "contact_channel"):
            del self.fields[name]
        self.fields["service_slug"].label = "Dịch vụ"
        self.fields["consent"].label = "Đồng ý để NCT Tailor liên hệ với tôi."
        self.order_fields(["service_slug"])

    @property
    def chosen_service(self):
        return self.service_map.get(self.cleaned_data.get("service_slug"))

    def service_details(self):
        details = super().service_details()
        details.insert(0, {
            "key": "source_form",
            "label": "Gửi từ",
            "value": "Form đặt nhanh — trang Dịch vụ",
        })
        return details
