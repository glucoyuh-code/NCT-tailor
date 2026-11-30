from django.contrib import admin

from .models import Category, Product, ProductColor, ProductImage


class ColorInline(admin.TabularInline):
    model = ProductColor
    extra = 0


class ImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order", "is_visible")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_visible", "sell_online")
    list_filter = ("category", "is_visible", "sell_online")
    search_fields = ("name", "slug")
    inlines = [ColorInline, ImageInline]
