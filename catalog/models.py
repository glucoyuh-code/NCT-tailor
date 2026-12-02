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
        if self.slug == "suits":
            return reverse("suits")
        return reverse("product_category", args=[self.slug])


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
    tryon_before = models.CharField("Ảnh thử đồ ảo — trước", max_length=255, blank=True,
                                    help_text="Đường dẫn trong static/, ví dụ images/tryon/x-truoc.webp")
    tryon_after = models.CharField("Ảnh thử đồ ảo — sau", max_length=255, blank=True)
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
        if (self.tryon_before and not self.tryon_after) or (self.tryon_after and not self.tryon_before):
            raise ValidationError({"tryon_after": "Cần cả ảnh trước và ảnh sau cho thử đồ ảo."})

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

    @property
    def has_tryon(self):
        return bool(self.tryon_before and self.tryon_after)

    def get_absolute_url(self):
        if self.category.slug == "suits":
            return reverse("suit_detail", args=[self.slug])
        return reverse("product_detail", args=[self.category.slug, self.slug])

    def get_tryon_url(self):
        if self.category.slug == "suits":
            return reverse("suit_tryon", args=[self.slug])
        return reverse("product_tryon", args=[self.category.slug, self.slug])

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
