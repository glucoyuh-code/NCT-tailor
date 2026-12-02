"""Form Sản phẩm & CMS trong Admin Panel."""

from django import forms
from django.forms import inlineformset_factory

from catalog.models import HEX_RE, Category, Product, ProductColor, ProductImage, vn_slugify

MAX_IMAGE_BYTES = 5 * 1024 * 1024


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "slug", "description", "sort_order", "is_visible"]
        widgets = {"description": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slug"].required = False
        if self.instance.pk and self.instance.slug == "suits":
            # /suits/ là đường dẫn cố định trên menu website.
            self.fields["slug"].disabled = True

    def clean_slug(self):
        slug = self.cleaned_data.get("slug") or vn_slugify(self.cleaned_data.get("name", ""))
        if not slug:
            raise forms.ValidationError("Vui lòng nhập đường dẫn (chữ thường không dấu).")
        if Category.objects.filter(slug=slug).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Đường dẫn đã được dùng cho danh mục khác.")
        return slug


# Kiểu kích cỡ mặc định theo danh mục có sẵn
CATEGORY_SIZE_TYPE = {"shirts": "shirt", "trousers": "trousers", "accessories": "one_size"}


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "category", "slug", "code", "price", "size_type", "stock", "care_guide",
                  "description", "is_visible", "sell_online", "sort_order"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 10}),
            "stock": forms.TextInput(attrs={"placeholder": "48:1, 50:2"}),
            "price": forms.NumberInput(attrs={"min": "0", "step": "1000", "placeholder": "Để trống = liên hệ"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slug"].required = False
        self.fields["category"].empty_label = "— Chọn danh mục —"
        self.fields["size_type"].required = False
        self.fields["size_type"].help_text = "Để trống = theo danh mục (sơ mi, quần âu, phụ kiện, còn lại là suit)."
        self.fields["description"].help_text = (
            "Hiện ở trang chi tiết. Dòng bắt đầu bằng “* ” là gạch đầu dòng; dòng kết thúc bằng “:” là tiêu đề; "
            "“Chất liệu: 100% len” là dòng có nhãn in đậm. Ba dòng đầu hiện sẵn, phần còn lại mở bằng “Xem thêm”."
        )

    def clean_slug(self):
        slug = (self.cleaned_data.get("slug") or "").strip()
        if slug and Product.objects.filter(slug=slug).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Đường dẫn đã được dùng cho sản phẩm khác.")
        return slug

    def clean(self):
        data = super().clean()
        if not data.get("size_type"):
            category = data.get("category")
            data["size_type"] = CATEGORY_SIZE_TYPE.get(category.slug if category else "", "suit")
            self.instance.size_type = data["size_type"]
        return data

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price <= 0:
            raise forms.ValidationError("Giá phải lớn hơn 0, hoặc để trống nếu “liên hệ”.")
        return price


class ColorForm(forms.ModelForm):
    class Meta:
        model = ProductColor
        fields = ["name", "hex", "group", "sort_order"]
        widgets = {"hex": forms.TextInput(attrs={"type": "color"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["group"].choices = [("", "— Chọn nhóm —")] + list(self.fields["group"].choices)[1:]

    def clean_hex(self):
        value = (self.cleaned_data.get("hex") or "").strip()
        if not HEX_RE.match(value):
            raise forms.ValidationError("Mã màu dạng #RRGGBB.")
        return value.lower()


class ImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ["image", "alt", "color", "sort_order"]
        widgets = {"image": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"})}

    def __init__(self, *args, product=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["color"].queryset = product.colors.all() if product and product.pk else ProductColor.objects.none()
        self.fields["color"].empty_label = "— Màu đầu tiên —"
        self.fields["color"].label_from_instance = lambda c: c.name
        self.fields["color"].required = False

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and getattr(image, "size", 0) > MAX_IMAGE_BYTES:
            raise forms.ValidationError("Ảnh tối đa 5 MB.")
        return image

    def clean(self):
        data = super().clean()
        if self.cleaned_data.get("DELETE"):
            return data
        has_file = bool(data.get("image")) or bool(self.instance.static_path)
        if self.has_changed() and not has_file:
            self.add_error("image", "Cần chọn ảnh.")
        return data


class BaseImageFormSet(forms.BaseInlineFormSet):
    def get_form_kwargs(self, index):
        kwargs = super().get_form_kwargs(index)
        kwargs["product"] = self.instance
        return kwargs

    @property
    def empty_form(self):
        form = self.form(auto_id=self.auto_id, prefix=self.add_prefix("__prefix__"),
                         empty_permitted=True, use_required_attribute=False, product=self.instance)
        self.add_fields(form, None)
        return form


ColorFormSet = inlineformset_factory(Product, ProductColor, form=ColorForm, extra=1, can_delete=True)
ImageFormSet = inlineformset_factory(Product, ProductImage, form=ImageForm, formset=BaseImageFormSet,
                                     extra=2, can_delete=True)
