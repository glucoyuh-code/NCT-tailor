"""
Sản phẩm hiển thị trên website (trước đây viết cứng trong pages/content.py).

- Category: danh mục (Suit, Áo sơ mi…), có thể ẩn.
- Product: tên, giá (VNĐ, để trống = "liên hệ"), trạng thái hiển thị,
  cho phép mua online (chỉ khi có giá).
- ProductColor / ProductImage: các màu và bộ ảnh theo màu. Ảnh có thể là
  file tải lên (media/products/) hoặc ảnh có sẵn trong static/ (dữ liệu cũ).
"""

import re

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.templatetags.static import static
from django.urls import reverse
from django.utils.text import slugify

# Nhóm màu trong bộ lọc "Màu sắc" của trang danh sách.
COLOR_GROUPS = ["Đen", "Xanh dương", "Nâu", "Xám", "Tím", "Trắng", "Be", "Xanh lá", "Đỏ"]
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def vn_slugify(text):
    """slugify giữ được chữ đ/Đ (Django mặc định bỏ mất)."""
    return slugify(str(text).replace("đ", "d").replace("Đ", "D"))


def _pages():
    from pages.content import CATEGORIES

    return CATEGORIES


def category_url(slug):
    """Danh mục có sẵn dùng đường dẫn ngắn (/suits/, /shirts/…); danh mục mới: /products/<slug>/."""
    if slug in _pages():
        return reverse(slug)
    return reverse("product_category", args=[slug])


def product_url(category_slug, slug):
    info = _pages().get(category_slug)
    if info:
        return reverse(info["detail"], args=[slug])
    return reverse("product_detail", args=[category_slug, slug])


class Category(models.Model):
    name = models.CharField("Tên danh mục", max_length=100)
    slug = models.SlugField("Đường dẫn", max_length=80, unique=True,
                            help_text="Chữ thường không dấu, ví dụ: ao-so-mi.")
    description = models.TextField("Mô tả", blank=True)
    sort_order = models.PositiveIntegerField("Thứ tự", default=0)
    is_visible = models.BooleanField("Hiển thị trên website", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Danh mục sản phẩm"
        verbose_name_plural = "Danh mục sản phẩm"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return category_url(self.slug)


# Kiểu kích cỡ: quyết định danh sách size, bảng size và hướng dẫn đo trên trang chi tiết.
SIZE_TYPE_CHOICES = [
    ("suit", "Suit / áo khoác (size 44–58)"),
    ("shirt", "Áo sơ mi (vòng cổ 38–44)"),
    ("trousers", "Quần âu (size 44–58)"),
    ("one_size", "Một kích cỡ (phụ kiện)"),
]
# Hướng dẫn bảo quản hiển thị ở trang chi tiết (nội dung: pages/product_details.py).
CARE_CHOICES = [
    ("suit", "Suit / đồ len"),
    ("shirt", "Áo sơ mi cotton"),
    ("silk", "Đồ lụa"),
    ("tie", "Cà vạt lụa"),
    ("pocket", "Khăn cài túi"),
    ("leather", "Đồ da"),
    ("glasses", "Kính mát"),
]
DEFAULT_CARE = {"suit": "suit", "shirt": "shirt", "trousers": "suit", "one_size": "tie"}
SIZES = {
    "suit": ["44", "46", "48", "50", "52", "54", "56", "58"],
    "trousers": ["44", "46", "48", "50", "52", "54", "56", "58"],
    "shirt": ["38", "39", "40", "41", "42", "43", "44"],
    "one_size": [],
}


def parse_stock(text, size_type):
    """
    Tồn kho dạng chữ → dữ liệu.
    - Theo size: "48:1, 50:2" → {"48": 1, "50": 2}
    - Một kích cỡ: "4" → 4
    Để trống → None (trang hiện "liên hệ để kiểm tra"). Sai định dạng → ValueError.
    """
    text = (text or "").strip()
    if not text:
        return None
    if size_type == "one_size":
        if not text.isdigit():
            raise ValueError("Sản phẩm một kích cỡ: nhập một số, ví dụ 4.")
        return int(text)
    allowed = SIZES.get(size_type, [])
    result = {}
    for part in text.split(","):
        size, sep, qty = part.partition(":")
        size, qty = size.strip(), qty.strip()
        if not sep or not qty.isdigit():
            raise ValueError("Tồn kho theo size dạng 48:1, 50:2.")
        if size not in allowed:
            raise ValueError(f"Size {size} không có trong bảng size ({', '.join(allowed)}).")
        result[size] = int(qty)
    return result


class ProductQuerySet(models.QuerySet):
    def published(self):
        """Sản phẩm khách xem được: sản phẩm và danh mục đều đang hiển thị."""
        return self.filter(is_visible=True, category__is_visible=True)


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products",
                                 verbose_name="Danh mục")
    name = models.CharField("Tên sản phẩm", max_length=200)
    slug = models.SlugField("Đường dẫn", max_length=120, unique=True,
                            help_text="Để trống sẽ tự tạo từ tên.")
    description = models.TextField("Mô tả", blank=True)
    price = models.DecimalField("Giá (VNĐ)", max_digits=12, decimal_places=0, null=True, blank=True,
                                validators=[MinValueValidator(0)],
                                help_text="Để trống nếu giá “liên hệ tiệm”.")
    sell_online = models.BooleanField(
        "Cho phép mua online", default=False,
        help_text="Chỉ bật khi đã có giá. Khách thêm vào giỏ và đặt hàng; nhân viên xác nhận.",
    )
    is_visible = models.BooleanField("Hiển thị trên website", default=True)
    sort_order = models.PositiveIntegerField("Thứ tự", default=0)
    # --- Trang chi tiết
    code = models.CharField("Mã sản phẩm", max_length=60, blank=True)
    size_type = models.CharField("Kiểu kích cỡ", max_length=12, choices=SIZE_TYPE_CHOICES, default="suit")
    care_guide = models.CharField(
        "Hướng dẫn bảo quản", max_length=12, choices=CARE_CHOICES, blank=True,
        help_text="Để trống = theo kiểu kích cỡ.",
    )
    stock = models.CharField(
        "Tồn kho", max_length=255, blank=True,
        help_text="Theo size: 48:1, 50:2. Phụ kiện một kích cỡ: một số, ví dụ 4. "
                  "Để trống = khách được hướng dẫn liên hệ.",
    )
    created_at = models.DateTimeField("Ngày tạo", auto_now_add=True)
    updated_at = models.DateTimeField("Cập nhật lần cuối", auto_now=True)

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ["sort_order", "pk"]
        verbose_name = "Sản phẩm"
        verbose_name_plural = "Sản phẩm"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(sell_online=False) | models.Q(price__gt=0),
                name="product_online_needs_price",
            ),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.sell_online and not self.price:
            raise ValidationError({"sell_online": "Cần nhập giá trước khi cho phép mua online."})
        try:
            parse_stock(self.stock, self.size_type)
        except ValueError as exc:
            raise ValidationError({"stock": str(exc)})

    def save(self, *args, **kwargs):
        if not self.slug:
            base = vn_slugify(self.name)[:110] or "san-pham"
            slug, n = base, 2
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def is_published(self):
        return self.is_visible and self.category.is_visible

    @property
    def can_buy_online(self):
        return self.is_published and self.sell_online and bool(self.price)

    def get_absolute_url(self):
        return product_url(self.category.slug, self.slug)

    @property
    def sizes(self):
        return list(SIZES.get(self.size_type, []))

    @property
    def stock_data(self):
        try:
            return parse_stock(self.stock, self.size_type)
        except ValueError:
            return None

    @property
    def care_key(self):
        return self.care_guide or DEFAULT_CARE.get(self.size_type, "suit")

    @property
    def cover(self):
        image = self.images.order_by("sort_order", "pk").first()
        return image.url if image else ""


class ProductColor(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="colors")
    name = models.CharField("Tên màu", max_length=60)
    hex = models.CharField("Mã màu", max_length=7, default="#1a1c4e", help_text="Ví dụ #4a2c33")
    group = models.CharField("Nhóm màu (bộ lọc)", max_length=30,
                             choices=[(g, g) for g in COLOR_GROUPS])
    sort_order = models.PositiveIntegerField("Thứ tự", default=0)

    class Meta:
        ordering = ["sort_order", "pk"]
        verbose_name = "Màu sản phẩm"
        verbose_name_plural = "Màu sản phẩm"

    def __str__(self):
        return f"{self.product.name} — {self.name}"

    def clean(self):
        super().clean()
        if not HEX_RE.match(self.hex or ""):
            raise ValidationError({"hex": "Mã màu dạng #RRGGBB, ví dụ #4a2c33."})


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    color = models.ForeignKey(ProductColor, on_delete=models.CASCADE, related_name="images",
                              null=True, blank=True, verbose_name="Màu")
    image = models.ImageField("Ảnh tải lên", upload_to="products/", blank=True)
    static_path = models.CharField("Ảnh có sẵn (static)", max_length=255, blank=True)
    alt = models.CharField("Mô tả ảnh", max_length=200,
                           help_text="Mô tả ngắn cho người dùng trình đọc màn hình.")
    sort_order = models.PositiveIntegerField("Thứ tự", default=0)

    class Meta:
        ordering = ["sort_order", "pk"]
        verbose_name = "Ảnh sản phẩm"
        verbose_name_plural = "Ảnh sản phẩm"

    def __str__(self):
        return self.alt

    def clean(self):
        super().clean()
        if not self.image and not self.static_path:
            raise ValidationError("Cần tải ảnh lên.")

    @property
    def url(self):
        if self.image:
            return self.image.url
        return static(self.static_path) if self.static_path else ""
